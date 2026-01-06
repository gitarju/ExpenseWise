from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QScrollArea, QFrame)
from PyQt6.QtCore import Qt, QDate
from ..styles import COLORS, FONTS
from .cards import TransactionItem
from ..app_dialogs import AddTransactionDialog

class HistoryPage(QWidget):
    def __init__(self, db_manager, main_window_ref):
        super().__init__()
        self.db = db_manager
        self.main_window = main_window_ref # Reference to switch pages
        
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        # Header Row
        header_layout = QHBoxLayout()
        
        # Back Button
        btn_back = QPushButton("← Back")
        btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_back.setStyleSheet(f"""
            QPushButton {{
                background: transparent; 
                border: 2px solid #CCC; 
                border-radius: 8px;
                padding: 5px 15px;
                font-family: {FONTS['main']}; 
                font-size: 14px; 
                color: #555;
            }}
            QPushButton:hover {{
                border-color: #333;
                color: #333;
            }}
        """)
        btn_back.clicked.connect(self.go_back)
        
        title = QLabel("Transaction Archive 📚")
        title.setStyleSheet(f"font-family: {FONTS['main']}; font-size: 28px; font-weight: bold; color: #333;")
        
        header_layout.addWidget(btn_back)
        header_layout.addSpacing(20)
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Scroll Area for Rows
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")
        self.items_layout = QVBoxLayout(content_widget)
        self.items_layout.setSpacing(10)
        self.items_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        scroll.setWidget(content_widget)
        layout.addWidget(scroll)
        
    def showEvent(self, event):
        """Called when widget is shown. Refresh data."""
        super().showEvent(event)
        self.refresh_list()
        
    def refresh_style(self, is_dark=False):
        # Update specific elements if needed
        # Iterate over transaction items and update them
        count = self.items_layout.count()
        for i in range(count):
            item_widget = self.items_layout.itemAt(i).widget()
            if item_widget and isinstance(item_widget, TransactionItem):
                item_widget.refresh_style(is_dark)

    def refresh_list(self):
        # Clear
        while self.items_layout.count():
            child = self.items_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
                
        # Populate
        # Populate
        transactions = self.db.get_all_transactions(self.main_window.user_id)
        if not transactions:
            lbl = QLabel("No transactions found in archive.")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet(f"font-family: {FONTS['body']}; font-size: 16px; color: #777; margin-top: 50px;")
            self.items_layout.addWidget(lbl)
        else:
            for t in transactions:
                # Add transaction item (Row mode)
                is_dark = self.main_window.is_dark_mode if hasattr(self.main_window, 'is_dark_mode') else False
                item = TransactionItem(t, on_edit=self.handle_edit, on_delete=self.handle_delete, layout_mode='row', is_dark=is_dark)
                self.items_layout.addWidget(item)
                
    def handle_edit(self, transaction_data):
        # reuse the dialog logic
        pass 
        # Actually logic is same as dialog:
        dialog = AddTransactionDialog(self.db, self.main_window.user_id, self, transaction_type=transaction_data['type'], transaction_data=transaction_data)
        if dialog.exec():
            new_data = dialog.get_data()
            success = self.db.update_transaction(
                self.main_window.user_id,
                transaction_data['id'],
                new_data['amount'],
                new_data['category'],
                new_data['date'],
                new_data['description'],
                new_data['type']
            )
            if success:
                self.refresh_list()
                if self.main_window:
                    self.main_window.refresh_data() # Update balance etc

    def handle_delete(self, transaction_data):
        from PyQt6.QtWidgets import QMessageBox
        msg = QMessageBox(self)
        msg.setWindowTitle("Delete Transaction?")
        msg.setText(f"Are you sure you want to delete this {transaction_data['type'].lower()}?")
        msg.setInformativeText(f"{transaction_data['category']} - ₹{transaction_data['amount']}")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)
        msg.setStyleSheet("QMessageBox { background-color: white; } QLabel { color: black; } QPushButton { color: black; background-color: #EEE; padding: 5px; }")
        
        if msg.exec() == QMessageBox.StandardButton.Yes:
            success = self.db.delete_transaction(self.main_window.user_id, transaction_data['id'])
            if success:
                self.refresh_list()
                if self.main_window:
                    self.main_window.refresh_data()
                    
    def go_back(self):
        if self.main_window:
            self.main_window.show_dashboard()
