from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QFrame, QMessageBox, QScrollArea, QSizePolicy)
from PyQt6.QtCore import Qt, pyqtSignal
from ..styles import COLORS, FONTS, DARK_COLORS

class ProfilePage(QWidget):
    logout_requested = pyqtSignal() # Emits when user wants to logout

    def __init__(self, db_manager, main_window):
        super().__init__()
        self.db = db_manager
        self.main_window = main_window
        
        # Main Layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Scroll Area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Content Container
        content_widget = QWidget()
        content_widget.setObjectName("ProfileContent") # For styling if needed
        self.layout = QVBoxLayout(content_widget)
        self.layout.setContentsMargins(10, 5, 10, 5) # Ultra compact margins
        self.layout.setSpacing(5) # Ultra compact spacing
        self.layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        
        self.setup_ui()
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)
        
        # Initial style
        self.refresh_style()
        
    def refresh_style(self, is_dark=False):
        # Update styling for dark mode or light mode
        bg_color = "#1E1E1E" if is_dark else "white"
        text_color = DARK_COLORS['text'] if is_dark else COLORS['text']
        input_bg = "#333" if is_dark else "#FAFAFA"
        input_border = "#555" if is_dark else "#CCC"
        input_text = "white" if is_dark else "#333"
        
        # Container Style
        # Card
        card_bg = "#1E1E1E" if is_dark else "white"
        card_border = "#333" if is_dark else "#EEE"
        self.card.setStyleSheet(f"background-color: {card_bg}; border-radius: 20px; border: 2px solid {card_border};")
        
        # Title
        t_col = DARK_COLORS['text'] if is_dark else COLORS['primary']
        self.lbl_title.setStyleSheet(f"font-family: {FONTS['main']}; font-size: 24px; font-weight: bold; color: {t_col};")
        
        # Avatar
        self.lbl_avatar.setStyleSheet(f"font-size: 70px; margin-bottom: 5px; color: {text_color};") # Assuming emoji handles itself but color might affect fallback
        
        # Text Labels
        lbl_col = DARK_COLORS['text'] if is_dark else "#333"
        self.lbl_name_label.setStyleSheet(f"font-family: {FONTS['body']}; font-size: 16px; font-weight: bold; color: {lbl_col}; margin-left: 5px;")
        self.lbl_username_label.setStyleSheet(f"font-family: {FONTS['body']}; font-size: 16px; font-weight: bold; color: {lbl_col}; margin-left: 5px;")
        
        # Divider
        self.line.setStyleSheet(f"color: {input_border};")
        
        # Inputs
        input_style = f"""
            QLineEdit {{
                background-color: {input_bg};
                padding: 12px;
                border: 2px solid {input_border};
                border-radius: 8px;
                font-family: {FONTS['main']};
                font-size: 16px;
                color: {input_text};
            }}
            QLineEdit:focus {{ 
                border: 2px solid {COLORS['primary']}; 
                background-color: {bg_color};
            }}
        """
        self.name_input.setStyleSheet(input_style)
        self.username_input.setStyleSheet(input_style)
        
        # Buttons are styled mostly in setup_ui but let's ensure text color if needed.
        # Save button is primary color, always visible.
        # Logout is danger.
        # Change password is white/light.
        
        btn_pass_bg = "#333" if is_dark else "white"
        btn_pass_text = "white" if is_dark else COLORS['text']
        btn_pass_border = "#555" if is_dark else "#DDD"
        
        if hasattr(self, 'btn_pass'):
            self.btn_pass.setStyleSheet(f"""
                QPushButton {{
                    background-color: {btn_pass_bg};
                    color: {btn_pass_text};
                    font-family: {FONTS['main']};
                    font-size: 16px;
                    font-weight: bold;
                    border: 2px solid {btn_pass_border};
                    border-radius: 10px;
                }}
                QPushButton:hover {{
                    background-color: {input_border};
                    border-color: {input_border};
                }}
            """)
        
        # Back Button
        back_col = DARK_COLORS['text'] if is_dark else "#555"
        back_hover = DARK_COLORS['primary'] if is_dark else COLORS['primary']
        self.btn_back.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {back_col};
                font-family: {FONTS['main']};
                font-size: 16px;
                border: none;
                margin-top: 2px;
            }}
            QPushButton:hover {{ color: {back_hover}; }}
        """)
        
        # Specific overrides if needed, e.g. "Save Changes" button is usually blue (primary)
        # "Back" button is transparent/outlined.
        
    def setup_ui(self):
        # Container Card
        self.card = QFrame()
        self.card.setFixedWidth(500)
        # Initial style, will be updated by refresh_style
        
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(40, 20, 40, 20) # Reduced vertical padding inside card
        card_layout.setSpacing(15)
        
        # Avatar
        self.lbl_avatar = QLabel("👤")
        self.lbl_avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_avatar.setStyleSheet("font-size: 70px; margin-bottom: 5px;")
        card_layout.addWidget(self.lbl_avatar)
        
        # Title
        self.lbl_title = QLabel("Edit Profile")
        self.lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(self.lbl_title)
        
        # Divider
        self.line = QFrame()
        self.line.setFrameShape(QFrame.Shape.HLine)
        card_layout.addWidget(self.line)
        
        # Form
        self.lbl_name_label = QLabel("Name:")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter your name")
        self.name_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: #F8F9FA;
                padding: 12px;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                font-family: {FONTS['main']};
                font-size: 16px;
                color: #333;
            }}
            QLineEdit:focus {{ 
                border: 2px solid {COLORS['primary']}; 
                background-color: #FFF;
            }}
        """)
        
        self.lbl_username_label = QLabel("Username:")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        self.username_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: #F8F9FA;
                padding: 12px;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                font-family: {FONTS['main']};
                font-size: 16px;
                color: #333;
            }}
            QLineEdit:focus {{ 
                border: 2px solid {COLORS['primary']}; 
                background-color: #FFF;
            }}
        """)
        
        card_layout.addWidget(self.lbl_name_label)
        card_layout.addWidget(self.name_input)
        card_layout.addSpacing(10)
        card_layout.addWidget(self.lbl_username_label)
        card_layout.addWidget(self.username_input)
        
        card_layout.addSpacing(20)
        
        # Save Button
        self.btn_save = QPushButton("Save Changes")
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.clicked.connect(self.save_profile)
        self.btn_save.setFixedHeight(50)
        self.btn_save.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['primary']};
                color: white;
                font-family: {FONTS['main']};
                font-size: 16px;
                font-weight: bold;
                border-radius: 10px;
                border: none;
            }}
            QPushButton:hover {{
                background-color: #357ABD;
            }}
        """)
        card_layout.addWidget(self.btn_save)
        
        card_layout.addSpacing(10)

        # Change Password Button
        self.btn_pass = QPushButton("Change Password")
        self.btn_pass.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pass.clicked.connect(self.open_change_password)
        self.btn_pass.setFixedHeight(50)
        self.btn_pass.setStyleSheet(f"""
            QPushButton {{
                background-color: white;
                color: {COLORS['text']};
                font-family: {FONTS['main']};
                font-size: 16px;
                font-weight: bold;
                border: 2px solid #DDD;
                border-radius: 10px;
            }}
            QPushButton:hover {{
                background-color: #F5F5F5;
                border-color: #BBB;
            }}
        """)
        card_layout.addWidget(self.btn_pass)
        
        card_layout.addSpacing(10)
        
        # Logout Button
        self.btn_logout = QPushButton("Logout")
        self.btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_logout.clicked.connect(self.handle_logout)
        self.btn_logout.setFixedHeight(50)
        self.btn_logout.setStyleSheet(f"""
            QPushButton {{
                background-color: white;
                color: {COLORS['danger']};
                font-family: {FONTS['main']};
                font-size: 16px;
                font-weight: bold;
                border: 2px solid {COLORS['danger']};
                border-radius: 10px;
            }}
            QPushButton:hover {{
                background-color: {COLORS['danger']};
                color: white;
            }}
        """)
        card_layout.addWidget(self.btn_logout)
        
        self.layout.addWidget(self.card)
        
        # Back Button
        self.btn_back = QPushButton("← Back to Dashboard")
        self.btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_back.clicked.connect(self.go_back)
        self.layout.addWidget(self.btn_back)
        

        
        self.layout.addStretch() # Add stretch at bottom to push content up if allowed to scroll

    def handle_logout(self):
        msg = QMessageBox(self)
        msg.setWindowTitle("Logout")
        msg.setText("Are you sure you want to log out?")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)
        if msg.exec() == QMessageBox.StandardButton.Yes:
            self.logout_requested.emit()

    def refresh_data(self):
        profile = self.db.get_profile(self.main_window.user_id)
        if profile:
            # Handle dictionary or tuple
            if isinstance(profile, dict):
                self.name_input.setText(profile['name'])
                self.username_input.setText(profile['username'])
            else:
                 # id, name, username, password, currency
                self.name_input.setText(profile[1])
                self.username_input.setText(profile[2])
    
    def save_profile(self):
        name = self.name_input.text().strip()
        username = self.username_input.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Input Error", "Name cannot be empty.")
            return

        success = self.db.update_profile(self.main_window.user_id, name, username)
        if success:
            QMessageBox.information(self, "Success", "Profile updated successfully! ✅")
            self.main_window.refresh_data() # Update header name
        else:
            QMessageBox.critical(self, "Error", "Failed to update profile. Username might be taken.")

    def open_change_password(self):
        from ..app_dialogs import ChangePasswordDialog
        dialog = ChangePasswordDialog(self.db, self.main_window.user_id, self.main_window)
        dialog.exec()

    def go_back(self):
        self.main_window.show_dashboard()
