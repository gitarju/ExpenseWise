import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QSettings
from .ui.main_window import MainWindow
from .ui.login_window import LoginWindow
from .database import DatabaseManager

def main():
    app = QApplication(sys.argv)
    
    # Initialize Database
    db = DatabaseManager()
    db.connect()
    
    # Initialize Windows
    # Container for windows to prevent garbage collection
    windows = {
        'login': None,
        'main': None
    }

    def show_login():
        if windows['main']:
            windows['main'].close()
        windows['login'] = LoginWindow(db)
        windows['login'].login_successful.connect(on_login_success)
        windows['login'].show()

    def on_login_success(user_id):
        # Save session
        settings = QSettings("Antigravity", "ExpenseWise")
        settings.setValue("current_user_id", user_id)
        
        if windows['login']:
            windows['login'].close()
        windows['main'] = MainWindow(user_id, db)
        windows['main'].logout_signal.connect(on_logout)
        windows['main'].show()
        
    def on_logout():
        # Clear session
        settings = QSettings("Antigravity", "ExpenseWise")
        settings.remove("current_user_id")
        show_login()

    # Check for existing session
    settings = QSettings("Antigravity", "ExpenseWise")
    existing_user_id = settings.value("current_user_id")
    
    if existing_user_id:
        try:
            # Validate user still exists
            # We assume DB manager has method or we do a quick check
            # For now, just pass it. Explicit validation is better but basic persistence is requested.
            on_login_success(int(existing_user_id))
        except:
            show_login()
    else:
        show_login()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
