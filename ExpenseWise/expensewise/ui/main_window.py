from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QFrame, QScrollArea, QProgressBar, QStackedWidget, QSizePolicy)
from PyQt6.QtCore import Qt, QSize, QPropertyAnimation, QEasingCurve, pyqtSignal
from .styles import COLORS, DARK_COLORS, FONTS, get_global_styles
from .widgets.cards import DashboardCard, TransactionItem
from .app_dialogs import AddTransactionDialog
from .widgets.history_page import HistoryPage
from .widgets.insights_page import InsightsPage
from .widgets.profile_page import ProfilePage
from ..database import DatabaseManager

class MainWindow(QMainWindow):
    logout_signal = pyqtSignal()
    
    def __init__(self, user_id, db_manager=None):
        super().__init__()
        self.setWindowTitle("ExpenseWise 2.0")
        self.setGeometry(100, 100, 1000, 700)
        
        self.user_id = user_id
        self.is_dark_mode = False
        self.apply_theme()
        
        if db_manager:
            self.db = db_manager
        else:
            self.db = DatabaseManager()
            self.db.connect()

        # Central Widget is now a Stack
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        
        # Page 1: Dashboard
        self.dashboard_page = QWidget()
        
        # Main layout for the dashboard page (holds the scroll area)
        dashboard_main_layout = QVBoxLayout(self.dashboard_page)
        dashboard_main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Scroll Area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Content Widget inside Scroll Area
        self.dashboard_content = QWidget()
        self.dashboard_content.setObjectName("DashboardContent")
        self.dashboard_layout = QVBoxLayout(self.dashboard_content)
        self.dashboard_layout.setContentsMargins(40, 20, 40, 20)
        self.dashboard_layout.setSpacing(20)
        
        self.setup_dashboard_ui()
        
        self.scroll_area.setWidget(self.dashboard_content)
        dashboard_main_layout.addWidget(self.scroll_area)
        
        self.stack.addWidget(self.dashboard_page)
        
        # Page 2: History
        self.history_page = HistoryPage(self.db, self)
        self.stack.addWidget(self.history_page)

        # Page 3: Insights
        self.insights_page = InsightsPage(self.db, self)
        self.stack.addWidget(self.insights_page)
        
        # Page 4: Profile
        self.profile_page = ProfilePage(self.db, self)
        self.profile_page.logout_requested.connect(self.emit_logout)
        self.stack.addWidget(self.profile_page)
        
        # Start at Dashboard
        self.show_dashboard()
        self.refresh_data()

    def emit_logout(self):
        self.logout_signal.emit()
        self.close()

    def apply_theme(self):
        self.setStyleSheet(get_global_styles(self.is_dark_mode))

    def toggle_theme(self):
        self.is_dark_mode = not self.is_dark_mode
        self.apply_theme()
        self.update_header_style()
        self.update_add_buttons_style() # Update buttons
        
        # Refresh Dashboard Cards
        self.card_income.refresh_style(self.is_dark_mode)
        self.card_expenses.refresh_style(self.is_dark_mode)
        self.card_today.refresh_style(self.is_dark_mode)
        
        # Refresh Recent Transactions on Dashboard
        for i in range(self.recent_items_layout.count()):
            widget = self.recent_items_layout.itemAt(i).widget()
            from .widgets.cards import TransactionItem
            if isinstance(widget, TransactionItem):
                widget.refresh_style(self.is_dark_mode)
                
        # Refresh Pages
        if hasattr(self, 'history_page'):
            self.history_page.refresh_style(self.is_dark_mode)
            
        if hasattr(self, 'insights_page'):
            self.insights_page.refresh_style(self.is_dark_mode)
        if hasattr(self, 'profile_page'):
            self.profile_page.refresh_style(self.is_dark_mode)

        self.refresh_data() # Refresh charts/colors if needed

    def update_header_style(self):
        # Update theme button icon/style
        is_dark = self.is_dark_mode
        icon = "🌙" if not is_dark else "☀️"
        bg = "#333" if is_dark else "white"
        color = "#FFD700" if is_dark else "#FBC02D"
        border = "#555" if is_dark else "#FFF176"
        
        self.btn_theme.setText(icon)
        self.btn_theme.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg};
                color: {color};
                border: 2px solid {border};
                border-radius: 20px;
                font-size: 20px;
            }}
            QPushButton:hover {{
                background-color: {'#444' if is_dark else '#FFF9C4'};
            }}
        """)
        
        # Update Profile Button style too to match theme
        p_bg = "#1E2A38" if is_dark else "#E3F2FD"
        p_col = "#90CAF9" if is_dark else "#1976D2"
        p_border = "#2C3E50" if is_dark else "#BBDEFB"
        
        self.btn_profile.setStyleSheet(f"""
            QPushButton {{
                background-color: {p_bg};
                color: {p_col};
                border: 2px solid {p_border};
                border-radius: 20px;
                font-size: 20px;
            }}
            QPushButton:hover {{
                background-color: {p_border};
            }}
        """)
        
        # Update Title Color
        t_color = DARK_COLORS['text'] if is_dark else COLORS['text']
        self.lbl_title.setStyleSheet(f"font-family: {FONTS['main']}; font-weight: bold; color: {t_color}")
        
        # Update Link Colors (Insights/History)
        link_color = "#BBDEFB" if is_dark else "#555" # Light Blue in dark mode, Dark Grey in light
        link_style = f"background: transparent; border: none; font-family: {FONTS['main']}; font-size: 14px; color: {link_color}; text-decoration: underline;"
        
        if hasattr(self, 'btn_insight'):
            self.btn_insight.setStyleSheet(link_style)
        if hasattr(self, 'btn_hist'):
            self.btn_hist.setStyleSheet(link_style)
            
        # Update Pages
        if hasattr(self, 'profile_page'):
            self.profile_page.refresh_style(is_dark)
        if hasattr(self, 'insights_page'):
            self.insights_page.refresh_style(is_dark)
        if hasattr(self, 'history_page'):
             self.history_page.refresh_style(is_dark)

    def setup_dashboard_ui(self):
        # 1. Header
        self.setup_header()
        
        # 2. Balance
        self.setup_balance()
        
        # 3. Summary Cards
        self.setup_cards()
        
        # 4. Main Content Area (Recent + Savings)
        lower_layout = QHBoxLayout()
        
        # Left: Recent Transactions
        recent_container = QWidget()
        recent_layout = QVBoxLayout(recent_container)
        recent_layout.setContentsMargins(0, 0, 20, 0) # Right margin for spacing
        
        title_row = QHBoxLayout()
        title = QLabel("RECENT SPENDS")
        title.setStyleSheet(f"font-family: {FONTS['main']}; font-size: 20px; font-weight: bold;")
        title_row.addWidget(title)
        title_row.addStretch()
        
        self.btn_insight = QPushButton("Insights 💡")
        self.btn_insight.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_insight.setStyleSheet(f"background: transparent; border: none; font-family: {FONTS['main']}; font-size: 14px; color: #555; text-decoration: underline;")
        self.btn_insight.clicked.connect(self.show_insights)
        title_row.addWidget(self.btn_insight)
        
        title_row.addSpacing(20)
        
        self.btn_hist = QPushButton("View History 📜")
        self.btn_hist.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_hist.setStyleSheet(f"background: transparent; border: none; font-family: {FONTS['main']}; font-size: 14px; color: #555; text-decoration: underline;")
        self.btn_hist.clicked.connect(self.show_history)
        title_row.addWidget(self.btn_hist)
        
        recent_layout.addLayout(title_row)
        
        # Horizontal list of recent items
        self.recent_items_layout = QHBoxLayout()
        recent_layout.addLayout(self.recent_items_layout)
        recent_layout.addStretch()
        
        lower_layout.addWidget(recent_container, stretch=2)
        
        # Right: Savings Card (Dynamic)
        self.savings_container = QFrame()
        # Initial style, usually updated by refresh
        self.savings_container.setStyleSheet(f"background-color: white; border: 2px solid {COLORS['text']}; border-radius: 10px;")
        self.savings_layout = QVBoxLayout(self.savings_container)
        
        lower_layout.addWidget(self.savings_container, stretch=1)
        
        self.dashboard_layout.addLayout(lower_layout)
        
        # 5. Bottom Actions (Add Buttons) - Restored to bottom left
        self.setup_add_button(self.dashboard_layout)
        
        # Add stretch to push everything to the top
        self.dashboard_layout.addStretch()

    def show_dashboard(self):
        self.stack.setCurrentIndex(0)
        self.refresh_data()

    def show_history(self):
        self.stack.setCurrentIndex(1)

    def setup_header(self):
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setContentsMargins(0,0,0,0)
        
        self.lbl_title = QLabel("<span style='font-size: 32px'>ExpenseWise 💸</span><br><span style='font-size: 22px'>Welcome back! 👋</span>")
        self.lbl_title.setStyleSheet(f"font-family: {FONTS['main']}; font-weight: bold; color: {COLORS['text']}")
        
        header_layout.addWidget(self.lbl_title)
        header_layout.addStretch()
        
        # Future Feature Placeholders (Profile & Theme)
        header_layout.addSpacing(15)
        
        # Theme Toggle
        self.btn_theme = QPushButton("🌙") # Default to light mode (So icon is Moon for 'Switch to Dark')
        self.btn_theme.setFixedSize(40, 40)
        self.btn_theme.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_theme.setToolTip("Toggle Dark Mode")
        self.btn_theme.clicked.connect(self.toggle_theme)
        
        # Profile
        self.btn_profile = QPushButton("👤")
        self.btn_profile.setFixedSize(40, 40)
        self.btn_profile.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_profile.setToolTip("Edit Profile")
        self.btn_profile.clicked.connect(self.show_profile)
        
        self.update_header_style() # Set initial styles
        
        header_layout.addWidget(self.btn_theme)
        header_layout.addWidget(self.btn_profile)
        
        self.dashboard_layout.addWidget(header_container)

    def setup_balance(self):
        bal_container = QWidget()
        bal_layout = QVBoxLayout(bal_container)
        bal_layout.setSpacing(5)
        
        lbl_sub = QLabel("Total Balance")
        lbl_sub.setStyleSheet(f"font-family: {FONTS['body']}; font-size: 14px; color: #777;")
        
        self.balance_label = QLabel("₹0.00")
        
        bal_layout.addWidget(lbl_sub)
        bal_layout.addWidget(self.balance_label)
        
        self.dashboard_layout.addWidget(bal_container)

    def setup_cards(self):
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)
        
        self.card_income = DashboardCard("Income", "₹0", color=COLORS['success'])
        self.card_today = DashboardCard("Expenses", "₹0", color=COLORS['danger'])
        self.card_expenses = DashboardCard("Top Spend", "₹0", color=COLORS['danger'])
        
        cards_layout.addWidget(self.card_income)
        cards_layout.addWidget(self.card_today)
        cards_layout.addWidget(self.card_expenses)
        
        self.dashboard_layout.addLayout(cards_layout)

    def setup_add_button(self, parent_layout):
        # 5. Bottom Action Buttons (Large)
        btn_container = QWidget()
        btn_layout = QHBoxLayout(btn_container)
        btn_layout.setContentsMargins(20, 10, 20, 30) # Bottom margin
        btn_layout.setSpacing(20)
        
        self.btn_exp = QPushButton("−  Add Expense") # Store as instance var
        self.btn_exp.setFixedSize(220, 60)
        self.btn_exp.setCursor(Qt.CursorShape.PointingHandCursor)
        
        self.btn_inc = QPushButton("+  Add Income") # Store as instance var
        self.btn_inc.setFixedSize(220, 60)
        self.btn_inc.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Initial Style
        self.update_add_buttons_style() # Helper to set style based on mode
        
        self.btn_exp.clicked.connect(lambda: self.open_add_dialog('EXPENSE'))
        self.btn_inc.clicked.connect(lambda: self.open_add_dialog('INCOME'))
 
        btn_layout.addWidget(self.btn_exp)
        btn_layout.addWidget(self.btn_inc)
        btn_layout.addStretch() # Push to left

        parent_layout.addWidget(btn_container)

    def update_add_buttons_style(self):
        is_dark = self.is_dark_mode
        bg = "#1E1E1E" if is_dark else "white"
        txt_exp = DARK_COLORS['danger'] if is_dark else COLORS['danger']
        txt_inc = DARK_COLORS['success'] if is_dark else COLORS['success']
        border_exp = DARK_COLORS['danger'] if is_dark else COLORS['danger']
        border_inc = DARK_COLORS['success'] if is_dark else COLORS['success']
        
        # Hover colors could be subtle backgrounds
        
        self.btn_exp.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg}; 
                color: {txt_exp};
                border: 2px solid {border_exp};
                border-radius: 12px;
                font-size: 18px;
                font-family: {FONTS['main']};
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {border_exp};
                color: white;
            }}
        """)
        
        self.btn_inc.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg};
                color: {txt_inc};
                border: 2px solid {border_inc};
                border-radius: 12px;
                font-size: 18px;
                font-family: {FONTS['main']};
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {border_inc};
                color: white;
            }}
        """)

    def open_add_dialog(self, t_type='EXPENSE'):
        dialog = AddTransactionDialog(self.db, self.user_id, self, transaction_type=t_type)
        if dialog.exec():
            data = dialog.get_data()
            self.db.add_transaction(
                self.user_id,
                data['amount'], 
                data['category'], 
                data['date'], 
                data['description'], 
                data['type']
            )
            self.refresh_data()
            
    def show_profile(self):
        self.profile_page.refresh_data()
        self.stack.setCurrentIndex(3)
            
    def open_set_goal_dialog(self):
        from .app_dialogs import SetGoalDialog
        goal_data = self.db.get_goal(self.user_id)
        current_name = goal_data['name'] if goal_data else ""
        current_target = goal_data['target_amount'] if goal_data else 0.0
        dialog = SetGoalDialog(self, current_name=current_name, current_target=current_target)
        if dialog.exec():
            name, target = dialog.get_data()
            if target > 0:
                self.db.set_goal(self.user_id, name, target)
                self.refresh_data()
                
    def show_insights(self):
        self.insights_page.refresh_data()
        self.stack.setCurrentIndex(2)

    def delete_current_goal(self):
        from PyQt6.QtWidgets import QMessageBox
        msg = QMessageBox(self)
        msg.setWindowTitle("Delete Goal?")
        msg.setText("Are you sure you want to delete this savings goal?")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)
        # msg.setStyleSheet("QMessageBox { background-color: white; } QLabel { color: black; } QPushButton { color: black; background-color: #EEE; padding: 5px; }")
        
        if msg.exec() == QMessageBox.StandardButton.Yes:
            self.db.delete_goal(self.user_id)
            self.display_no_goal_state() # Force clean state immediately

    def display_no_goal_state(self):
        # Helper to clear and show "No Goal" state immediately without full refresh if simplest
        # Or just call refresh_data
        self.refresh_data()

    def refresh_data(self):
        # 0. Profile Greeting
        profile = self.db.get_profile(self.user_id)
        if profile:
            # Handle tuple/dict
            name = profile['name'] if isinstance(profile, dict) else profile[1]
            if name and name != "User":
                # Use title case for name
                self.lbl_title.setText(f"<span style='font-size: 32px'>ExpenseWise 💸</span><br><span style='font-size: 22px'>Welcome back, {name.title()} 👋</span>")
            else:
                self.lbl_title.setText("<span style='font-size: 32px'>ExpenseWise 💸</span><br><span style='font-size: 22px'>Welcome back! 👋</span>")
        
        # 1. Balance
        bal = self.db.get_balance(self.user_id)
        self.balance_label.setText(f"₹{bal:,.2f}")
        color = COLORS['success'] if bal >= 0 else COLORS['danger']
        self.balance_label.setStyleSheet(f"font-size: 48px; font-weight: bold; color: {color}; font-family: {FONTS['main']};")
        
        # 2. Summary
        inc_mo = self.db.get_monthly_total(self.user_id, 'INCOME')
        self.card_income.update_data(f"+₹{inc_mo:,.0f}", "This Month")
        exp_today = self.db.get_todays_total(self.user_id, 'EXPENSE')
        self.card_today.update_data(f"₹{exp_today:,.0f}", "Today's Spending")
        
        # Top Spend Card
        top_cat, top_val = self.db.get_top_monthly_expense(self.user_id)
        if top_cat:
            self.card_expenses.update_data(f"₹{top_val:,.0f}", f"{top_cat}")
        else:
            self.card_expenses.update_data("-", "No Data")
        
        # 3. Recent Spends
        while self.recent_items_layout.count():
            child = self.recent_items_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        txns = self.db.get_recent_transactions(self.user_id, 5)
        for t in txns:
            item = TransactionItem(t, is_dark=self.is_dark_mode) # Card format
            self.recent_items_layout.addWidget(item)
            
        # 4. Savings Goal
        self.clear_layout(self.savings_layout)
        curr_savings, target, goal_data = self.db.get_savings_progress(self.user_id)
        
        # Styles for this section
        is_dark = self.is_dark_mode
        card_bg = "#1E1E1E" if is_dark else "white"
        text_main = DARK_COLORS['text'] if is_dark else COLORS['text']
        sub_text = "#AAA" if is_dark else "#777"
        
        # We need to style the container of this layout, but it's a layout in a widget (dashboard_content).
        # The screenshot shows the savings goal having a WHITE card background.
        # Wait, self.savings_layout is just a KVBoxLayout inside the main content.
        # It doesn't have a background itself unless we wrap it.
        # Ah, looking at setup_dashboard_ui (not visible here but recall), 
        # the savings section is just added to `right_column`.
        # The user's screenshot shows a white box.
        # Let's verify where `self.savings_layout` is.
        # It is adding widgets to `self.savings_layout`.
        
        # ACTUALLY, checking the code I viewed earlier or just knowing the screenshot:
        # The white box might be `QFrame`s added TO the layout, or the layout is inside a QFrame.
        # The code above shows: `img_box`, `lbl_saving`, etc. are added directly to `self.savings_layout`.
        # BUT the screenshot shows them grouped in a card.
        # This implies `self.savings_layout` might belong to a parent Frame that has the white background?
        # Or I am mistaken and they are floating? 
        # "img_box" has explicit background styling.
        
        # Let's wrap the entire savings content in a QFrame to act as the card, 
        # providing the background color. 
        # But `self.savings_layout` is an existing layout. I can't easily replace it with a widget 
        # without changing `setup_dashboard_ui`.
        
        # OPTION: Just add a container widget to `self.savings_layout` and put everything inside IT.
        container = QFrame()
        container.setStyleSheet(f"background-color: {card_bg}; border-radius: 12px; border: 1px solid #333;" if is_dark else f"background-color: white; border-radius: 12px; border: 1px solid #EEE;")
        # Provide a layout for the container
        c_layout = QVBoxLayout(container)
        c_layout.setSpacing(10)
        c_layout.setContentsMargins(15, 15, 15, 15)
        
        if not goal_data:
            lbl_no = QLabel("No Goal Set")
            lbl_no.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_no.setStyleSheet(f"font-family: {FONTS['main']}; font-size: 16px; color: {sub_text}; border: none;")
            
            btn_set = QPushButton("Set Goal 🎯")
            btn_set.setFixedHeight(40)
            btn_set.setStyleSheet(f"""
                QPushButton {{
                    background-color: #4A90E2; color: white;
                    border-radius: 8px; font-weight: bold; font-family: {FONTS['main']};
                }}
                QPushButton:hover {{ background-color: #357ABD; }}
            """)
            btn_set.clicked.connect(self.open_set_goal_dialog)
            
            c_layout.addStretch()
            c_layout.addWidget(lbl_no)
            c_layout.addWidget(btn_set)
            c_layout.addStretch()
        else:
            name = goal_data['name']
            
            img_box = QLabel(f"🎯\n({name})")
            img_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
            img_box.setStyleSheet("background-color: #87CEEB; color: white; font-size: 18px; border-radius: 5px;")
            img_box.setFixedHeight(80)
            
            lbl_saving = QLabel(f"Saving for {name}")
            lbl_saving.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_saving.setStyleSheet(f"font-family: {FONTS['main']}; font-weight: bold; border: none; color: {text_main};")
            
            lbl_prog = QLabel(f"₹{curr_savings:,.0f} / ₹{target:,.0f}")
            lbl_prog.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_prog.setStyleSheet(f"font-size: 12px; color: {sub_text}; border: none;")
            
            prog_bar = QProgressBar()
            pct = int((curr_savings / target) * 100) if target > 0 else 0
            prog_bar.setValue(max(0, min(100, pct)))
            prog_bar.setFixedHeight(12)
            prog_bar.setTextVisible(False)
            
            prog_bg = "#333" if is_dark else "#EEE"
            prog_border = "#555" if is_dark else "#CCC"
            prog_bar.setStyleSheet(f"""
                QProgressBar {{
                    background-color: {prog_bg}; border-radius: 5px; border: 1px solid {prog_border};
                    font-family: {FONTS['main']};
                }}
                QProgressBar::chunk {{ background-color: #799F83; border-radius: 5px; }}
            """)
            
            c_layout.addWidget(img_box)
            c_layout.addWidget(lbl_saving)
            c_layout.addWidget(lbl_prog)
            c_layout.addWidget(prog_bar)
            
            # Edit/Delete Layout using HBox for better alignment
            edit_layout = QHBoxLayout()
            edit_layout.setSpacing(5)
            
            btn_edit = QPushButton("Edit")
            btn_edit.setFixedSize(70, 32)
            btn_edit.setCursor(Qt.CursorShape.PointingHandCursor)
            
            btn_e_color = "#E0E0E0" if is_dark else "#333"
            btn_e_border = "#555" if is_dark else "#CCC"
            btn_edit.setStyleSheet(f"font-size: 12px; background: transparent; border: 1px solid {btn_e_border}; border-radius: 4px; color: {btn_e_color}; font-family: {FONTS['body']};")
            btn_edit.clicked.connect(self.open_set_goal_dialog)
 
            btn_delete = QPushButton("Delete")
            btn_delete.setFixedSize(80, 32)
            btn_delete.setCursor(Qt.CursorShape.PointingHandCursor)
            
            danger_col = DARK_COLORS['danger'] if is_dark else COLORS['danger']
            btn_delete.setStyleSheet(f"font-size: 12px; background: transparent; border: 1px solid {danger_col}; border-radius: 4px; color: {danger_col}; font-family: {FONTS['body']};")
            btn_delete.clicked.connect(self.delete_current_goal)
 
            edit_layout.addStretch()
            edit_layout.addWidget(btn_edit)
            edit_layout.addWidget(btn_delete)
            
            c_layout.addLayout(edit_layout)
            
        self.savings_layout.addWidget(container)

    def clear_layout(self, layout):
        if layout is not None:
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget is not None:
                    widget.deleteLater()
                else:
                    self.clear_layout(item.layout())
