from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QFrame, QMessageBox, QHBoxLayout)
from PyQt6.QtCore import Qt, pyqtSignal
from .styles import COLORS, FONTS

class LoginWindow(QMainWindow):
    login_successful = pyqtSignal(int) # Emits user_id

    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.setWindowTitle("Login - ExpenseWise")
        self.resize(1000, 700)
        self.is_signup_mode = False
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main background
        central_widget = QWidget()
        central_widget.setObjectName("LoginContainer")
        self.setCentralWidget(central_widget)
        
        # Main Layout (Center content)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Container Card
        card = QFrame()
        card.setFixedWidth(400)
        card.setObjectName("LoginCard")
        
        self.card_layout = QVBoxLayout(card)
        self.card_layout.setContentsMargins(40, 40, 40, 40)
        self.card_layout.setSpacing(15)
        
        # Logo/Icon
        lbl_icon = QLabel("🔐")
        lbl_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_icon.setStyleSheet("font-size: 60px; margin-bottom: 10px;")
        self.card_layout.addWidget(lbl_icon)
        
        # Title
        self.lbl_title = QLabel("Welcome Back")
        self.lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_title.setStyleSheet(f"font-family: {FONTS['main']}; font-size: 28px; font-weight: bold; color: {COLORS['primary']};")
        self.card_layout.addWidget(self.lbl_title)
        
        self.lbl_subtitle = QLabel("Please sign in to continue")
        self.lbl_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_subtitle.setStyleSheet(f"font-family: {FONTS['body']}; font-size: 14px; color: #777; margin-bottom: 15px;")
        self.card_layout.addWidget(self.lbl_subtitle)
        
        # -- Inputs --
        
        # Name (Hidden by default)
        self.lbl_name = QLabel("Full Name")
        self.lbl_name.setStyleSheet(f"font-family: {FONTS['body']}; font-weight: bold; color: {COLORS['text']};")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter your name")
        self.name_input.setStyleSheet(self._get_input_style())
        
        self.lbl_name.setVisible(False)
        self.name_input.setVisible(False)
        
        self.card_layout.addWidget(self.lbl_name)
        self.card_layout.addWidget(self.name_input)
        
        # Username
        lbl_username = QLabel("Username")
        lbl_username.setStyleSheet(f"font-family: {FONTS['body']}; font-weight: bold; color: {COLORS['text']};")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username")
        self.username_input.setStyleSheet(self._get_input_style())
        
        # Password
        lbl_pass = QLabel("Password")
        lbl_pass.setStyleSheet(f"font-family: {FONTS['body']}; font-weight: bold; color: {COLORS['text']};")
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Enter password")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.setStyleSheet(self._get_input_style())
        self.pass_input.returnPressed.connect(self.handle_action)
        
        self.card_layout.addWidget(lbl_username)
        self.card_layout.addWidget(self.username_input)
        self.card_layout.addSpacing(5)
        self.card_layout.addWidget(lbl_pass)
        self.card_layout.addWidget(self.pass_input)
        
        self.card_layout.addSpacing(20)
        
        # Action Button (Login/Signup)
        self.btn_action = QPushButton("Login")
        self.btn_action.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_action.clicked.connect(self.handle_action)
        self.btn_action.setFixedHeight(50)
        self.btn_action.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['primary']};
                color: white;
                font-family: {FONTS['main']};
                font-size: 16px;
                font-weight: bold;
                border: none;
                border-radius: 10px;
            }}
            QPushButton:hover {{
                background-color: #357ABD;
            }}
        """)
        self.card_layout.addWidget(self.btn_action)
        
        # Toggle Mode Button
        self.btn_toggle = QPushButton("Don't have an account? Sign Up")
        self.btn_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_toggle.clicked.connect(self.toggle_mode)
        self.btn_toggle.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: none;
                color: #555;
                font-family: {FONTS['body']};
                font-size: 14px;
                margin-top: 10px;
            }}
            QPushButton:hover {{
                color: {COLORS['primary']};
                text-decoration: underline;
            }}
        """)
        self.card_layout.addWidget(self.btn_toggle)
        
        main_layout.addWidget(card)
        
        # Global Styles for this window
        self.setStyleSheet(f"""
            QWidget#LoginContainer {{
                background-color: {COLORS['background']};
            }}
            QFrame#LoginCard {{
                background-color: white;
                border-radius: 20px;
                border: 1px solid #E0E0E0;
            }}
        """)

    def _get_input_style(self):
        return f"""
            QLineEdit {{
                background-color: #F8F9FA;
                padding: 12px;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                font-family: {FONTS['body']};
                font-size: 15px;
                color: #333;
            }}
            QLineEdit:focus {{
                border: 2px solid {COLORS['primary']};
                background-color: white;
            }}
        """

    def toggle_mode(self):
        self.is_signup_mode = not self.is_signup_mode
        
        if self.is_signup_mode:
            self.lbl_title.setText("Create Account")
            self.lbl_subtitle.setText("Join ExpenseWise today!")
            self.btn_action.setText("Sign Up")
            self.btn_toggle.setText("Already have an account? Login")
            self.lbl_name.setVisible(True)
            self.name_input.setVisible(True)
        else:
            self.lbl_title.setText("Welcome Back")
            self.lbl_subtitle.setText("Please sign in to continue")
            self.btn_action.setText("Login")
            self.btn_toggle.setText("Don't have an account? Sign Up")
            self.lbl_name.setVisible(False)
            self.name_input.setVisible(False)

    def handle_action(self):
        username = self.username_input.text().strip()
        password = self.pass_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "Input Error", "Please fill in all fields.")
            return

        if self.is_signup_mode:
            name = self.name_input.text().strip()
            if not name:
                QMessageBox.warning(self, "Input Error", "Please enter your name.")
                return
                
            success, msg = self.db.create_account(name, username, password)
            if success:
                QMessageBox.information(self, "Success", "Account created! Logging you in...")
                # Auto login
                self.perform_login(username, password)
            else:
                QMessageBox.critical(self, "Registration Failed", msg)
        else:
            self.perform_login(username, password)
            
    def perform_login(self, username, password):
        user_id = self.db.verify_login(username, password)
        if user_id:
            self.login_successful.emit(user_id)
            self.close()
        else:
            QMessageBox.critical(self, "Login Failed", "Invalid username or password.")
