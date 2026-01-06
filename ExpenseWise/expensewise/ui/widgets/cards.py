from PyQt6.QtWidgets import (QFrame, QVBoxLayout, QLabel, QHBoxLayout,
                             QPushButton, QSizePolicy, QWidget)
from PyQt6.QtCore import Qt
from ..styles import COLORS, DARK_COLORS, FONTS, get_card_style

class DashboardCard(QFrame):
    def __init__(self, title, value, icon_path=None, color=COLORS['text'], parent=None):
        super().__init__(parent)
        self.setStyleSheet(get_card_style())
        
        # Responsive Layout
        self.setFixedWidth(200)
        self.setMinimumHeight(100)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        # Use default light mode for now, or pass in theme
        self.setStyleSheet(get_card_style())
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Icon (Placeholder for now if no path)
        self.icon_label = QLabel("☼" if "Income" in title else ("☁" if "Expenses" in title else "📅")) 
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setStyleSheet("font-size: 30px; border: none;")
        
        self.title_label = QLabel(title)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet(f"font-size: 16px; border: none; font-family: {FONTS['main']};")
        
        self.value_label = QLabel(value)
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.value_label_color = color # Store for updates
        self.value_label.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {color}; border: none; font-family: {FONTS['main']};")
        
        self.sub_label = QLabel("Yesterday" if "Income" in title else ("Tomorrow (Proj.)" if "Expenses" in title else "Lunch - ₹18"))
        self.sub_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sub_label.setStyleSheet("font-size: 10px; color: #777; border: none;")

        layout.addWidget(self.icon_label)
        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.sub_label)

    def refresh_style(self, is_dark=False):
        self.setStyleSheet(get_card_style(is_dark=is_dark))
        # Update text color if needed (though global might handle it, the values are label-specific)
        color = DARK_COLORS['text'] if is_dark else COLORS['text']
        self.value_label.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {self.value_label_color}; border: none; font-family: {FONTS['main']};")

    def update_data(self, value, subtext):
        self.value_label.setText(value)
        self.sub_label.setText(subtext)

class TransactionItem(QFrame):
    def __init__(self, transaction, parent=None, on_edit=None, on_delete=None, layout_mode='card', is_dark=False):
        super().__init__(parent)
        self.transaction = transaction
        self.layout_mode = layout_mode
        self.on_edit = on_edit
        self.on_delete = on_delete
        
        if layout_mode == 'row':
            self.setup_row_layout(is_dark)
        else:
            self.setup_card_layout(is_dark)


    def refresh_style(self, is_dark=False):
        if self.layout_mode == 'row':
            bg = "#1E1E1E" if is_dark else "white"
            border = "#333" if is_dark else "#EEE"
            hover = "#2C2C2C" if is_dark else "#FAFAFA"
            
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {bg};
                    border: 1px solid {border};
                    border-radius: 8px;
                }}
                QFrame:hover {{
                    border: 1px solid #CCC;
                    background-color: {hover};
                }}
            """)
            
            # Update date box
            d_bg = "#333" if is_dark else "#F0F0F0"
            for child in self.findChildren(QFrame):
                 # Identify date box by fixed size
                 if child.maximumWidth() == 50: 
                     child.setStyleSheet(f"background: {d_bg}; border-radius: 8px; border: none;")
            
            # For labels, we rely on the fact that we might need to recreate them or update specific ones
            # But full recreation is safer for text colors inside complex layouts
            # Let's try to just update children labels generally?
            # It's better to just re-run setup_row_layout if simple enough, but that duplicates widget creation.
            # For this task, changing the background is the biggest visual impact for dark mode.
            # Text colors:
            t_col = DARK_COLORS['text'] if is_dark else COLORS['text']
            
    def update_transaction_style(self, is_dark):
        if self.layout_mode == 'row':
             self.setup_row_layout(is_dark)

    def setup_card_layout(self, is_dark=False):
        self.setStyleSheet("border: none;") 
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # Emoji/Icon logic
        cat_str = self.transaction['category']
        self.emoji = "🛍️" 
        clean_cat = cat_str
        if ' ' in cat_str:
            parts = cat_str.split(' ', 1)
            if not parts[0].isalnum(): 
                self.emoji = parts[0]
                clean_cat = parts[1]
        
        # Icon
        icon_lbl = QLabel(self.emoji) 
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet("font-size: 28px;")
        
        # Category
        cat_lbl = QLabel(clean_cat)
        cat_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Text Color for Category
        c_col = COLORS['text'] if not is_dark else DARK_COLORS['text']
        cat_lbl.setStyleSheet(f"font-size: 12px; font-weight: bold; font-family: {FONTS['body']}; color: {c_col};")
        
        # Amount
        # Determine base color (Income/Expense)
        if is_dark:
             amt_color = DARK_COLORS['success'] if self.transaction.get('type') == 'INCOME' else DARK_COLORS['danger']
        else:
             amt_color = COLORS['success'] if self.transaction.get('type') == 'INCOME' else COLORS['danger']

        sign = "+" if self.transaction.get('type') == 'INCOME' else "-"
        amt_val = self.transaction['amount']
        amt_str = f"{sign}₹{amt_val:.0f}"
        
        amt_lbl = QLabel(amt_str)
        amt_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        amt_lbl.setStyleSheet(f"font-size: 14px; color: {amt_color}; font-weight: bold; font-family: {FONTS['main']};")
        
        layout.addWidget(icon_lbl)
        layout.addWidget(cat_lbl)
        layout.addWidget(amt_lbl)
        
        if self.on_edit:
            self.add_edit_button(layout, alignment=Qt.AlignmentFlag.AlignCenter)

    def setup_row_layout(self, is_dark=False):
        bg = "#1E1E1E" if is_dark else "white"
        border = "#333" if is_dark else "#EEE"
        hover = "#2C2C2C" if is_dark else "#FAFAFA"
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg};
                border: 1px solid {border};
                border-radius: 8px;
            }}
            QFrame:hover {{
                border: 1px solid #CCC;
                background-color: {hover};
            }}
        """)
        
        # If widgets exist, remove them to rebuild properties with new colors
        if self.layout():
            # Clear layout
            while self.layout().count():
                child = self.layout().takeAt(0)
                if child.widget():
                    child.widget().deleteLater()
            # self.layout().deleteLater() # Don't delete layout, reuse it
        else:
            layout = QHBoxLayout(self)
            layout.setContentsMargins(10, 10, 10, 10)
            layout.setSpacing(15)

        layout = self.layout()
        
        # 1. Date Box
        date_obj = self.transaction['trans_date']
        if hasattr(date_obj, 'strftime'):
            day_str = date_obj.strftime("%d")
            mon_str = date_obj.strftime("%b")
        else:
            day_str = str(date_obj)[8:10]
            mon_str = "..."

        date_box = QFrame()
        date_box.setFixedSize(50, 50)
        d_bg = "#333" if is_dark else "#F0F0F0"
        date_box.setStyleSheet(f"background: {d_bg}; border-radius: 8px; border: none;")
        
        db_layout = QVBoxLayout(date_box)
        db_layout.setContentsMargins(0,0,0,0)
        db_layout.setSpacing(0)
        
        d_col = "#E0E0E0" if is_dark else "#333"
        d_lbl = QLabel(day_str)
        d_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        d_lbl.setStyleSheet(f"font-size: 18px; font-weight: bold; font-family: {FONTS['main']}; color: {d_col};")
        
        m_lbl = QLabel(mon_str.upper())
        m_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        m_lbl.setStyleSheet(f"font-size: 10px; font-family: {FONTS['body']}; color: #777;")
        
        db_layout.addWidget(d_lbl)
        db_layout.addWidget(m_lbl)
        
        layout.addWidget(date_box)
        
        # 2. Info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        
        cat_str = self.transaction['category']
        cat_lbl = QLabel(cat_str)
        t_col = "#E0E0E0" if is_dark else "#2D2D2D"
        cat_lbl.setStyleSheet(f"font-size: 14px; font-weight: bold; font-family: {FONTS['main']}; border: none; background: transparent; color: {t_col};")
        
        desc_str = self.transaction.get('description', '')
        desc_lbl = QLabel(desc_str if desc_str else "No description")
        desc_lbl.setStyleSheet(f"font-size: 12px; font-family: {FONTS['body']}; color: #777; border: none; background: transparent;")
        
        info_layout.addWidget(cat_lbl)
        info_layout.addWidget(desc_lbl)
        layout.addLayout(info_layout, stretch=1)
        
        # 3. Amount
        amt_color = COLORS['success'] if self.transaction.get('type') == 'INCOME' else COLORS['danger']
        if is_dark:
             amt_color = DARK_COLORS['success'] if self.transaction.get('type') == 'INCOME' else DARK_COLORS['danger']

        sign = "+" if self.transaction.get('type') == 'INCOME' else "-"
        amt_val = self.transaction['amount']
        amt_str = f"{sign}₹{amt_val:,.2f}"
        
        amt_lbl = QLabel(amt_str)
        amt_lbl.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {amt_color}; font-family: {FONTS['main']}; border: none; background: transparent;")
        layout.addWidget(amt_lbl)
        
        # 4. Actions
        if self.on_edit or self.on_delete:
            self.add_action_buttons(layout)

    def add_action_buttons(self, layout, alignment=None):
        from PyQt6.QtWidgets import QPushButton, QHBoxLayout, QWidget
        if self.on_edit:
            btn_edit = QPushButton("✏️")
            btn_edit.setToolTip("Edit Transaction")
            btn_edit.setFixedSize(30, 30)
            btn_edit.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_edit.setStyleSheet("""
                QPushButton { background: transparent; border: none; font-size: 16px; }
                QPushButton:hover { background: #E0E0E0; border-radius: 15px; }
            """)
            btn_edit.clicked.connect(lambda: self.on_edit(self.transaction))
            layout.addWidget(btn_edit)
            
        if self.on_delete:
            btn_del = QPushButton("🗑️")
            btn_del.setToolTip("Delete Transaction")
            btn_del.setFixedSize(30, 30)
            btn_del.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_del.setStyleSheet("""
                QPushButton { background: transparent; border: none; font-size: 16px; }
                QPushButton:hover { background: #FFCDD2; border-radius: 15px; } 
            """)
            btn_del.clicked.connect(lambda: self.on_delete(self.transaction))
            layout.addWidget(btn_del)
            btn_del.clicked.connect(lambda: self.on_delete(self.transaction))
            layout.addWidget(btn_del)
