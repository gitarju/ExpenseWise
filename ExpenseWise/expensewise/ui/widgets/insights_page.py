from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QFrame, QScrollArea)
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont
from ..styles import COLORS, DARK_COLORS, FONTS

# Vibrant pastel colors for the chart
CHART_COLORS = [
    "#FF6B6B", # Red
    "#4ECDC4", # Teal
    "#45B7D1", # Blue
    "#FFA07A", # Orange
    "#98D8C8", # Mint
    "#F7DC6F", # Yellow
    "#BB8FCE", # Purple
    "#E74C3C", # Dark Red
]

class PieChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.data = [] # List of (category, amount)
        self.total = 0.0
        self.setMinimumSize(300, 300)

    def set_data(self, data):
        # Ensure amounts are floats (DB might return Decimal or string)
        self.data = [(cat, float(amt)) for cat, amt in data]
        self.total = sum(amount for _, amount in self.data)
        self.update() # Trigger repaint

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()
        side = min(rect.width(), rect.height())
        # Center the chart
        chart_rect = QRectF(
            (rect.width() - side) / 2 + 20, 
            (rect.height() - side) / 2 + 20, 
            side - 40, 
            side - 40
        )

        if not self.data or self.total <= 0:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor("#EEEEEE")))
            painter.drawEllipse(chart_rect)
            return

        start_angle = 90 * 16 # Start at 12 o'clock
        
        for i, (cat, val) in enumerate(self.data):
            if val <= 0: continue
            
            # 16 represents 1/16th of a degree in Qt
            span_angle = -(val / self.total) * 360 * 16
            
            color = QColor(CHART_COLORS[i % len(CHART_COLORS)])
            painter.setBrush(QBrush(color))
            painter.setPen(QPen(Qt.GlobalColor.white, 2)) # White border for slices
            
            painter.drawPie(chart_rect, int(start_angle), int(span_angle))
            start_angle += span_angle

class InsightsPage(QWidget):
    def __init__(self, db_manager, main_window):
        super().__init__()
        self.db = db_manager
        self.main_window = main_window
        
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(40, 40, 40, 40)
        self.layout.setSpacing(40)
        
        self.setup_ui()
        self.refresh_data()

    def refresh_style(self, is_dark=False):
        # Update Right Container
        bg = "#1E1E1E" if is_dark else "white"
        border = "#333" if is_dark else "#EEE"
        self.right_container.setStyleSheet(f"background-color: {bg}; border-radius: 15px; border: 1px solid {border};")
        
        # Update Labels in Right Container
        # We need references to them or just findChildren. 
        # But we have `lbl_total_val` and `lbl_highest_val` as attributes.
        t_col = COLORS['text'] if not is_dark else DARK_COLORS['text']
        self.lbl_highest_val.setStyleSheet(f"font-family: {FONTS['main']}; font-size: 24px; font-weight: bold; color: {t_col};")
        
        # Chart redraw (trigger paintEvent if logic changes there)
        self.chart.update()

    def setup_ui(self):
        # --- LEFT SIDE: CHART ---
        left_container = QWidget()
        left_layout = QVBoxLayout(left_container)
        
        lbl_chart_title = QLabel("Expense Distribution")
        lbl_chart_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_chart_title.setStyleSheet(f"font-family: {FONTS['main']}; font-size: 20px; font-weight: bold; color: {COLORS['primary']};")
        
        self.chart = PieChartWidget()
        
        # Legend
        self.legend_layout = QVBoxLayout()
        self.legend_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        left_layout.addWidget(lbl_chart_title)
        left_layout.addWidget(self.chart, stretch=1)
        left_layout.addLayout(self.legend_layout)
        
        # --- RIGHT SIDE: STATS ---
        self.right_container = QFrame()
        self.right_container.setStyleSheet("background-color: white; border-radius: 15px; border: 1px solid #EEE;")
        right_layout = QVBoxLayout(self.right_container)
        right_layout.setContentsMargins(30, 30, 30, 30)
        right_layout.setSpacing(25)
        
        # Header
        lbl_insight = QLabel("💡 Insights & Tips")
        lbl_insight.setStyleSheet(f"font-family: {FONTS['main']}; font-size: 18px; font-weight: bold; color: {COLORS['primary']};")
        right_layout.addWidget(lbl_insight)
        
        # Divider
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #EEE;")
        right_layout.addWidget(line)
        
        # Total Spent
        lbl_total_title = QLabel("Total Spent")
        lbl_total_title.setStyleSheet(f"font-family: {FONTS['body']}; font-size: 14px; color: #777;")
        self.lbl_total_val = QLabel("₹0.00")
        self.lbl_total_val.setStyleSheet(f"font-family: {FONTS['main']}; font-size: 32px; font-weight: bold; color: {COLORS['danger']};")
        
        right_layout.addWidget(lbl_total_title)
        right_layout.addWidget(self.lbl_total_val)
        
        # Highest Spending
        lbl_highest_title = QLabel("Highest Spending")
        lbl_highest_title.setStyleSheet(f"font-family: {FONTS['body']}; font-size: 14px; color: #777;")
        self.lbl_highest_val = QLabel("-")
        self.lbl_highest_val.setStyleSheet(f"font-family: {FONTS['main']}; font-size: 24px; font-weight: bold; color: #333;")
        
        right_layout.addWidget(lbl_highest_title)
        right_layout.addWidget(self.lbl_highest_val)
        
        # Suggestion Box
        lbl_sugg_title = QLabel("Suggestion")
        lbl_sugg_title.setStyleSheet(f"font-family: {FONTS['main']}; font-size: 14px; font-weight: bold; color: {COLORS['success']};")
        
        self.sugg_box = QLabel("Review your recent transactions. Identifying small leaks is the first step to saving big.")
        self.sugg_box.setWordWrap(True)
        self.sugg_box.setStyleSheet(f"""
            border-left: 4px solid {COLORS['success']};
            border-right: 4px solid {COLORS['success']}; /* Added closing bracket equivalent */
            padding-left: 10px;
            padding-right: 10px;
            font-family: {FONTS['body']};
            font-size: 14px;
            font-style: italic;
            color: #555;
        """)
        
        right_layout.addWidget(lbl_sugg_title)
        right_layout.addWidget(self.sugg_box)
        right_layout.addStretch()
        
        # Close/Back Button
        btn_close = QPushButton("Close Analysis")
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.clicked.connect(self.go_back)
        btn_close.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: #333;
                font-family: {FONTS['main']};
                font-size: 14px;
                font-weight: bold;
                border: none;
            }}
            QPushButton:hover {{ color: {COLORS['danger']}; }}
        """)
        
        # Align close button to right
        hbox_close = QHBoxLayout()
        hbox_close.addStretch()
        hbox_close.addWidget(btn_close)
        
        right_layout.addLayout(hbox_close)
        
        # Add to main layout (ratio 60% chart, 40% stats)
        self.layout.addWidget(left_container, stretch=3)
        self.layout.addWidget(self.right_container, stretch=2)

    def refresh_data(self):
        breakdown = self.db.get_expense_breakdown(self.main_window.user_id) # List of (cat, amt)
        
        # Update Chart
        self.chart.set_data(breakdown)
        
        # Update Legend
        self.update_legend(breakdown)
        
        # Update Right Panel
        total = sum(float(amt) for _, amt in breakdown)
        self.lbl_total_val.setText(f"₹{total:,.2f}")
        
        if breakdown:
            highest_cat, highest_amt = breakdown[0] # Sorted DESC in DB
            self.lbl_highest_val.setText(highest_cat)
            
            # Dynamic Literal Suggestions (Randomized)
            TIPS = {
                'Food': [
                    "Cooking at home is a wallet-friendly superpower. Try meal prepping ensures you save while eating well! 🍱",
                    "Pack a lunch! Buying lunch everyday adds up to a small vacation every year. 🥪",
                    "Grocery shopping with a list prevents impulse snack buys. Stick to the plan! 📝",
                    "Love leftovers? They are the best way to save time and money on tomorrow's dinner. 🥘"
                ],
                'Entertainment': [
                    "Streaming services add up. Pick your top favorite and pause the rest for an instant savings boost. 🎬",
                    "Look for free local events! Parks, museums, and community centers often have great free activities. 🌳",
                    "Have a game night at home instead of going out. It's cheaper and often more fun! 🎲",
                    "Library cards are magical. Free books, movies, and sometimes even passes to attractions! 📚"
                ],
                'Shopping': [
                    "Impulse buys are the enemy. Try the '24-hour rule': wait a day before buying non-essentials. ⏳",
                    "Unsubscribe from marketing emails. Out of sight, out of mind, out of debt! 📧",
                    "Always check for a coupon code or cashback offer before checking out online. 💸",
                    "Quality over quantity. Buy one good item that lasts instead of five cheap ones that break. 👕"
                ],
                'Transport': [
                    "Walking or cycling for short trips isn't just free—it's a workout! Consider it for your next errand. 🚶",
                    "Carpooling saves gas and the planet. Plus, you get to use the HOV lane! 🚗",
                    "Check your tire pressure. Properly inflated tires improve gas mileage and save money. ⛽",
                    "Public transport can be a relaxing time to read or listen to podcasts while saving on parking. 🚌"
                ],
                'Health': [
                    "Health is wealth, but generic brands often offer the same benefits for a fraction of the price. 💊",
                    "Home workouts can be just as effective as a gym membership. YouTube is your new personal trainer! 🧘",
                    "Drink more water. It's the cheapest health supplement and prevents expensive sodas! 💧",
                    "Preventative care saves money. Don't skip those free annual check-ups! 🩺"
                ],
                'Education': [
                    "Knowledge pays the best interest. Keep investing in yourself, but look for scholarships or free courses too! 📚",
                    "Used textbooks or digital versions can save a fortune compared to new hardcovers. 📖",
                    "YouTube and free online courses are great for learning new skills without tuition fees. 🎓",
                    "Libraries offer free access to premium learning platforms like LinkedIn Learning. Check yours! 🏫"
                ],
                'Gift': [
                    "Thoughtful DIY gifts often mean more than expensive store-bought ones. Get creative! 🎁",
                    "Plan ahead for birthdays and holidays to avoid last-minute panic buying at premium prices. 🗓️",
                    "Experiences (like a home-cooked meal) make better memories than clutter. 🍽️",
                    "Regifting isn't a crime if done tastefully! (Just remember who gave it to you). 📦"
                ],
                'Bills': [
                    "Check your subscriptions and energy usage. Small changes like LED bulbs can lower these fixed costs. 💡",
                    "Unplug phantom electronics. Even when off, they sip power and drain your wallet. 🔌",
                    "Negotiate your internet or phone bill. A quick call can often lower your monthly rate. 📞",
                    "Set up auto-pay to avoid late fees, but always check the statement for errors! 💳"
                ]
            }
            
            # Default fallback tips
            DEFAULT_TIPS = [
                "Tracking every penny is the first step to financial freedom. Keep reviewing your history! 📝",
                "Small leaks sink great ships. Watch those tiny daily expenses! ⛵",
                "Save first, spend later. Pay yourself a savings 'salary' as soon as income hits. 💰",
                "Review your budget monthly. Life changes, and your budget should too. 📊"
            ]

            # Match category by substring (because DB stores "🍔 Food", "🎬 Entertainment", etc.)
            matched_key = None
            for key in TIPS.keys():
                if key in highest_cat:
                    matched_key = key
                    break
            
            category_tips = TIPS.get(matched_key, DEFAULT_TIPS)
            import random
            tip = random.choice(category_tips)
        else:
            self.lbl_highest_val.setText("-")
            tip = "Start adding expenses to generate insights!"
            
        self.sugg_box.setText(tip)

    def update_legend(self, data):
        # Clear existing
        while self.legend_layout.count():
            child = self.legend_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Add new items in rows of 3
        items_per_row = 3
        current_row_layout = None
        
        for i, (cat, _) in enumerate(data):
            # Create new row container every 3 items
            if i % items_per_row == 0:
                row_container = QWidget()
                current_row_layout = QHBoxLayout(row_container)
                current_row_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                current_row_layout.setSpacing(15)
                current_row_layout.setContentsMargins(0, 5, 0, 5)
                self.legend_layout.addWidget(row_container)
            
            # Legend Item
            item = QWidget()
            row = QHBoxLayout(item)
            row.setContentsMargins(0,0,0,0)
            row.setSpacing(5)
            
            color_box = QLabel()
            color_box.setFixedSize(12, 12)
            color_box.setStyleSheet(f"background-color: {CHART_COLORS[i % len(CHART_COLORS)]}; border-radius: 2px;")
            
            lbl_name = QLabel(cat)
            lbl_name.setStyleSheet(f"font-family: {FONTS['body']}; font-size: 12px; color: #555;")
            
            row.addWidget(color_box)
            row.addWidget(lbl_name)
            
            current_row_layout.addWidget(item)

    def go_back(self):
        self.main_window.show_dashboard()
