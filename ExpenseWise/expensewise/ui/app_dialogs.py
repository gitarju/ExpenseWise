from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QComboBox, QDateEdit, 
                             QMessageBox, QFrame, QListWidget, QListWidgetItem, QWidget)
from PyQt6.QtCore import Qt, QDate, QSize
from .styles import COLORS, FONTS, DARK_COLORS
from .widgets.cards import TransactionItem

class AddTransactionDialog(QDialog):
    def __init__(self, db_manager, user_id, parent=None, transaction_type='EXPENSE', transaction_data=None):
        super().__init__(parent)
        self.db = db_manager
        self.user_id = user_id
        self.parent_window = parent # Store parent to access theme
        self.transaction_type = transaction_type
        self.edit_mode = transaction_data is not None
        self.transaction_data = transaction_data # If editing
        
        type_str = "Expense" if transaction_type == 'EXPENSE' else "Income"
        action_str = "Edit" if self.edit_mode else "Add"
            
        self.setWindowTitle(f"{action_str} {type_str}")
        self.setFixedWidth(400)
        
        self.setup_ui()
        self.apply_theme()

    def apply_theme(self):
        is_dark = self.parent_window.is_dark_mode if hasattr(self.parent_window, 'is_dark_mode') else False
        
        bg = "#1E1E1E" if is_dark else "#FDFCF8"
        text = DARK_COLORS['text'] if is_dark else "#333"
        input_bg = "#333" if is_dark else "white"
        input_border = "#555" if is_dark else "#CCC"
        input_text = "white" if is_dark else "black"
        
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg};
            }}
            QLabel {{
                color: {text};
                font-family: {FONTS['main']};
                font-size: 14px;
            }}
            QLineEdit, QDateEdit, QComboBox {{
                padding: 5px;
                color: {input_text};
                background-color: {input_bg};
                border: 2px solid {input_border};
                border-radius: 8px;
                font-family: {FONTS['body']};
                font-size: 14px;
                selection-background-color: {COLORS['primary']};
                selection-color: white;
            }}
            QComboBox::drop-down {{
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 25px;
                border-left-width: 1px;
                border-left-color: {input_border};
                border-left-style: solid; 
                border-top-right-radius: 8px; 
                border-bottom-right-radius: 8px;
                background: {input_border};
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid {text};
                width: 0; 
                height: 0;
                margin-top: 2px;
                margin-right: 2px;
            }}
            QComboBox QAbstractItemView {{
                color: {input_text};
                background-color: {input_bg};
                selection-background-color: {COLORS['primary']};
                border: 1px solid {input_border};
            }}
            
            QButton:hover {{
                background-color: #DDDDDD; 
            }}
            
            /* CALENDAR WIDGET STYLES */
            /* CALENDAR WIDGET STYLES */
            QCalendarWidget QWidget {{
                background-color: {bg}; 
                color: {text};
            }}
            QCalendarWidget QToolButton {{
                color: {text};
                background-color: {input_bg};
                border: none;
                margin: 2px;
                border-radius: 4px;
            }}
            QToolButton#qt_calendar_monthbutton {{
                margin-right: 15px; 
                padding-right: 20px; /* Make space for the dropdown arrow */
            }}
            QCalendarWidget QMenu {{
                background-color: {bg};
                color: {text};
            }}
            QCalendarWidget QSpinBox {{
                color: {text};
                background-color: {input_bg};
                selection-background-color: {COLORS['primary']};
            }}
            /* Header row (days of week) */
            QCalendarWidget QWidget#qt_calendar_navigationbar {{ 
                background-color: {COLORS['primary']}; 
            }}
            QCalendarWidget QAbstractItemView:enabled {{
                color: {text};
                background-color: {bg};
                selection-background-color: {COLORS['primary']};
                selection-color: white;
            }}
            QCalendarWidget QAbstractItemView:disabled {{
                color: #777;
            }}
        """)
        
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # 1. Amount
        lbl_amt = QLabel(f"Amount ({self.transaction_type.title()}):")
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0.00")
        
        # 2. Category
        lbl_cat = QLabel("Category:")
        self.category_input = QComboBox()
        
        # Load categories based on type
        cats = self.db.get_categories(self.user_id, self.transaction_type)
        if hasattr(cats, '__iter__') and not isinstance(cats, (str, bytes)):
             # Assuming db returns list of tuples or strings. 
             # Based on previous code: fetchall returns list of tuples?
             # Let's handle list of strings or list of single-element tuples
             clean_cats = []
             for c in cats:
                 if isinstance(c, (list, tuple)):
                     clean_cats.append(c[0])
                 else:
                     clean_cats.append(str(c))
             self.category_input.addItems(clean_cats)
        
        # 3. Date
        lbl_date = QLabel("Date:")
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        
        # 4. Description
        lbl_desc = QLabel("Description:")
        self.desc_input = QLineEdit()
        self.desc_input.setPlaceholderText("e.g. Lunch, Taxi, Salary")
        
        layout.addWidget(lbl_amt)
        layout.addWidget(self.amount_input)
        layout.addWidget(lbl_cat)
        layout.addWidget(self.category_input)
        layout.addWidget(lbl_date)
        layout.addWidget(self.date_input)
        layout.addWidget(lbl_desc)
        layout.addWidget(self.desc_input)
        
        # Pre-fill if Edit Mode
        if self.edit_mode:
            self.amount_input.setText(str(self.transaction_data['amount']))
            self.category_input.setCurrentText(self.transaction_data['category'])
            
            # Handle Date (assuming date object or string)
            t_date = self.transaction_data['trans_date'] # Check your DB column name (trans_date or date)
            # Database usually returns date object.
            if isinstance(t_date, str):
                qdate = QDate.fromString(t_date, "yyyy-MM-dd") # Adjust format as needed
            else:
                qdate = QDate(t_date.year, t_date.month, t_date.day)
            self.date_input.setDate(qdate)
            
            self.desc_input.setText(self.transaction_data['description'])
        
        layout.addStretch()
        
        # Buttons
        btn_layout = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_cancel.setFixedHeight(35)
        self.btn_cancel.setStyleSheet(f"""
            QPushButton {{
                background-color: white; 
                color: #333; 
                border: 1px solid #CCC; 
                border-radius: 8px;
                font-family: "Segoe Print";
                font-size: 14px;
            }}
            QPushButton:hover {{ background-color: #EEE; }}
        """)
        
        btn_text = "Save Changes" if self.edit_mode else "Add"
        self.btn_add = QPushButton(btn_text)
        self.btn_add.clicked.connect(self.accept)
        self.btn_add.setFixedHeight(35)
        self.btn_add.setStyleSheet(f"""
            QPushButton {{
                background-color: #333; 
                color: white; 
                border: 2px solid #333; 
                border-radius: 8px;
                font-family: "Segoe Print";
                font-size: 14px;
            }}
            QPushButton:hover {{ background-color: #555; }}
        """)
        
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_add)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)

    def get_data(self):
        try:
            amount_val = float(self.amount_input.text())
        except ValueError:
            amount_val = 0.0
            
        return {
            'amount': amount_val,
            'category': self.category_input.currentText(),
            'date': self.date_input.date().toPyDate(),
            'description': self.desc_input.text(),
            'type': self.transaction_type
        }

class SetGoalDialog(QDialog):
    def __init__(self, parent=None, current_name="", current_target=0.0):
        super().__init__(parent)
        self.parent_window = parent
        self.setWindowTitle("Set Savings Goal 🎯")
        self.setFixedWidth(300)
        
        self.current_name = current_name
        self.current_target = current_target
        
        self.setup_ui()
        self.apply_theme()

    def apply_theme(self):
        is_dark = self.parent_window.is_dark_mode if hasattr(self.parent_window, 'is_dark_mode') else False
        
        bg = "#1E1E1E" if is_dark else "#FDFCF8"
        text = DARK_COLORS['text'] if is_dark else "#333"
        input_bg = "#333" if is_dark else "white"
        input_border = "#555" if is_dark else "#CCC"
        input_text = "white" if is_dark else "#333"
        
        self.setStyleSheet(f"""
            QDialog {{ background-color: {bg}; }}
            QLabel {{ color: {text}; font-family: {FONTS['main']}; }}
            QLineEdit {{ 
                padding: 5px; 
                border: 2px solid {input_border}; 
                border-radius: 8px;
                font-family: {FONTS['body']};
                color: {input_text};
                background-color: {input_bg};
            }}
            QLineEdit:focus {{ border: 2px solid {COLORS['primary']}; }}
        """)
        
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Name
        lbl_name = QLabel("Goal Name:")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. New Laptop")
        self.name_input.setText(self.current_name)
        
        # Target
        lbl_target = QLabel("Target Amount (₹):")
        self.target_input = QLineEdit()
        self.target_input.setPlaceholderText("e.g. 50000")
        if self.current_target > 0:
            self.target_input.setText(str(int(self.current_target)))

        layout.addWidget(lbl_name)
        layout.addWidget(self.name_input)
        layout.addWidget(lbl_target)
        layout.addWidget(self.target_input)
        
        layout.addStretch()
        
        # Buttons
        btn_layout = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_cancel.setStyleSheet(f"""
            QPushButton {{ 
                background: white; border: 1px solid #CCC; border-radius: 5px; padding: 5px; font-family: {FONTS['main']};
            }}
        """)
        
        
        btn_text = "Save Changes" if self.current_target > 0 else "Set Goal"
        self.btn_save = QPushButton(btn_text)
        self.btn_save.clicked.connect(self.accept)
        self.btn_save.setStyleSheet(f"""
            QPushButton {{ 
                background: #4A90E2; color: white; border: none; border-radius: 5px; padding: 5px; font-weight: bold; font-family: {FONTS['main']};
            }}
        """)
        
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)

    def get_data(self):
        name = self.name_input.text().strip()
        try:
            target = float(self.target_input.text())
        except ValueError:
            target = 0.0
        return name, target

class HistoryDialog(QDialog):
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.parent_window = parent
        self.setWindowTitle("Transaction History 📜")
        self.resize(400, 600)
        
        self.setup_ui()
        self.apply_theme()
        
    def apply_theme(self):
        is_dark = self.parent_window.is_dark_mode if hasattr(self.parent_window, 'is_dark_mode') else False
        bg = "#1E1E1E" if is_dark else "#FDFCF8"
        text = DARK_COLORS['text'] if is_dark else "#333"
        
        self.setStyleSheet(f"""
            QDialog {{ background-color: {bg}; }}
            QLabel {{ font-family: {FONTS['main']}; color: {text}; }}
            QScrollArea {{ border: none; background: transparent; }}
        """)
        
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        
        # Header
        header = QLabel("Full History")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 10px;")
        main_layout.addWidget(header)
        
        # Scroll Area for List
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        content_widget = QWidget()
        self.items_layout = QVBoxLayout(content_widget)
        self.items_layout.setSpacing(10)
        self.items_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # Populate
        transactions = self.db.get_all_transactions()
        if not transactions:
            lbl_empty = QLabel("No transactions found.")
            lbl_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_empty.setStyleSheet("color: #777; font-size: 14px;")
            self.items_layout.addWidget(lbl_empty)
        else:
            for t in transactions:
                # TransactionItem handles its own theme if passed is_dark, or we might need to handle it.
                # TransactionItem in cards.py init signature: __init__(self, data, is_dark=False, on_edit=None, on_delete=None)
                is_dark = self.parent_window.is_dark_mode if hasattr(self.parent_window, 'is_dark_mode') else False
                card = TransactionItem(t, is_dark=is_dark, on_edit=self.handle_edit)
                self.items_layout.addWidget(card)
                
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
        
        # Close Button
        btn_close = QPushButton("Close")
        btn_close.clicked.connect(self.accept)
        btn_close.setFixedHeight(40)
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.setStyleSheet(f"""
            QPushButton {{
                background-color: #333; 
                color: white; 
                border: none; 
                border-radius: 8px;
                font-family: {FONTS['main']};
                font-size: 14px;
            }}
            QPushButton:hover {{ background-color: #555; }}
        """)
        main_layout.addWidget(btn_close)

    def handle_edit(self, transaction_data):
        """Opens the AddTransactionDialog in Edit Mode."""
        dialog = AddTransactionDialog(self.db, self, transaction_type=transaction_data['type'], transaction_data=transaction_data)
        if dialog.exec():
            new_data = dialog.get_data()
            # Perform Update
            success = self.db.update_transaction(
                transaction_data['id'],
                new_data['amount'],
                new_data['category'],
                new_data['date'],
                new_data['description'],
                new_data['type']
            )
            
            if success:
                # Refresh History List
                self.refresh_list()
                
                # Refresh Main Window if parent has refresh_data
                if self.parent() and hasattr(self.parent(), 'refresh_data'):
                    self.parent().refresh_data()
                    
    def refresh_list(self):
        # Clear current list
        while self.items_layout.count():
            child = self.items_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
                
        # Re-populate
        transactions = self.db.get_all_transactions()
        if not transactions:
            lbl = QLabel("No transactions found.")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_layout.addWidget(lbl)
        else:
            for t in transactions:
                card = TransactionItem(t, on_edit=self.handle_edit)
                self.items_layout.addWidget(card)

class ChangePasswordDialog(QDialog):
    def __init__(self, db_manager, user_id, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.user_id = user_id
        self.parent_window = parent
        self.setWindowTitle("Change Password 🔒")
        self.setFixedWidth(350)
        
        self.setup_ui()
        self.apply_theme()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Current Password
        lbl_curr = QLabel("Current Password:")
        self.curr_input = QLineEdit()
        self.curr_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.curr_input.setPlaceholderText("Enter current password")
        
        # New Password
        lbl_new = QLabel("New Password:")
        self.new_input = QLineEdit()
        self.new_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_input.setPlaceholderText("Enter new password")
        
        # Confirm Password
        lbl_conf = QLabel("Confirm New Password:")
        self.conf_input = QLineEdit()
        self.conf_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.conf_input.setPlaceholderText("Re-enter new password")
        
        layout.addWidget(lbl_curr)
        layout.addWidget(self.curr_input)
        layout.addWidget(lbl_new)
        layout.addWidget(self.new_input)
        layout.addWidget(lbl_conf)
        layout.addWidget(self.conf_input)
        
        layout.addStretch()
        
        # Buttons
        btn_layout = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_cancel.setFixedHeight(35)
        
        self.btn_save = QPushButton("Update Password")
        self.btn_save.clicked.connect(self.save_password)
        self.btn_save.setFixedHeight(35)
        
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)
        layout.addLayout(btn_layout)
        
    def apply_theme(self):
        is_dark = self.parent_window.is_dark_mode if hasattr(self.parent_window, 'is_dark_mode') else False
        
        bg = "#1E1E1E" if is_dark else "#FDFCF8"
        text = DARK_COLORS['text'] if is_dark else "#333"
        input_bg = "#333" if is_dark else "white"
        input_border = "#555" if is_dark else "#CCC"
        input_text = "white" if is_dark else "#333"
        
        self.setStyleSheet(f"""
            QDialog {{ background-color: {bg}; }}
            QLabel {{ color: {text}; font-family: {FONTS['main']}; font-size: 14px; }}
            QLineEdit {{ 
                padding: 8px; 
                border: 2px solid {input_border}; 
                border-radius: 8px;
                background-color: {input_bg};
                color: {input_text};
                font-family: {FONTS['body']};
            }}
            QLineEdit:focus {{ border: 2px solid {COLORS['primary']}; }}
            
            QPushButton {{
                border-radius: 8px;
                font-family: {FONTS['main']};
                font-size: 14px;
            }}
        """)
        
        # Specific button styles
        self.btn_cancel.setStyleSheet(f"""
            background-color: {input_bg}; 
            color: {text}; 
            border: 1px solid {input_border};
        """)
        
        self.btn_save.setStyleSheet(f"""
            background-color: {COLORS['primary']}; 
            color: white; 
            border: none;
            font-weight: bold;
        """)
        
    def save_password(self):
        curr_pass = self.curr_input.text()
        new_pass = self.new_input.text()
        conf_pass = self.conf_input.text()
        
        if not curr_pass or not new_pass:
            QMessageBox.warning(self, "Error", "Please fill in all fields.")
            return
            
        if new_pass != conf_pass:
            QMessageBox.warning(self, "Error", "New passwords do not match.")
            return
            
        if len(new_pass) < 4:
             QMessageBox.warning(self, "Error", "New password must be at least 4 characters.")
             return

        # Attempt Update via DB
        # We need a method in DB to verify old pass and update new one
        # Or verify first then update. let's assume verify_login works for verification
        # But verify_login takes username. We have user_id.
        # Let's add update_password_secure to DB which checks old pass first.
        
        success, msg = self.db.update_password_secure(self.user_id, curr_pass, new_pass)
        if success:
            QMessageBox.information(self, "Success", "Password updated successfully!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", msg)
