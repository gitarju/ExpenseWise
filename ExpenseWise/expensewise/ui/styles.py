
COLORS = {
    'background': '#FCFAF5',  # Off-white paper
    'text': '#2D2D2D',         # Charcoal
    'primary': '#4A90E2',      # Blue
    'success': '#2E7D32',      # Green (Income)
    'danger': '#D32F2F',       # Red (Expense)
    'accent': '#FFD700',       # Gold
    'card_bg': '#FFFFFF',
    'input_bg': '#F0F0F0'
}

DARK_COLORS = {
    'background': '#000000',  # AMOLED Black
    'text': '#E0E0E0',        # Off-white text
    'primary': '#64B5F6',     # Lighter Blue
    'success': '#81C784',     # Lighter Green
    'danger': '#E57373',      # Lighter Red
    'accent': '#FFD700',      # Gold
    'card_bg': '#121212',     # Dark Grey (Material Dark)
    'input_bg': '#2C2C2C'
}

FONTS = {
    'main': 'Segoe Print, "Comic Sans MS", cursive',
    'body': 'Segoe UI, sans-serif'
}

# Dynamic Style Generator
def get_global_styles(is_dark=False):
    theme = DARK_COLORS if is_dark else COLORS
    
    return f"""
    QMainWindow, QScrollArea, QStackedWidget {{
        background-color: {theme['background']};
        border: none;
    }}
    /* Ensure the widget INSIDE scroll area is also colored */
    QWidget#DashboardContent, QWidget#ProfileContent {{
        background-color: {theme['background']};
    }}
    QMessageBox {{
        background-color: {'#1E1E1E' if is_dark else 'white'};
    }}
    QMessageBox QLabel {{
        color: {theme['text']};
        font-family: 'Segoe UI', sans-serif; /* Fallback safe font */
        font-size: 14px;
    }}
    QMessageBox QPushButton {{
        background-color: {theme['input_bg']};
        color: {theme['text']};
        border: 1px solid {'#555' if is_dark else '#CCC'};
        border-radius: 5px;
        padding: 5px 15px;
        min-width: 60px;
    }}
    QMessageBox QPushButton:hover {{
        background-color: {theme['card_bg']};
    }}
    QLabel {{
        color: {theme['text']};
        font-family: {FONTS['main']};
    }}
    QPushButton {{
        font-family: {FONTS['main']};
        font-size: 14px;
        color: {theme['text']};
        background-color: {theme['card_bg']};
        border: 2px solid {theme['text']};
        border-radius: 10px; /* Slightly irregular look isn't easy in pure css, but we can do rounded */
        padding: 8px;
    }}
    QPushButton:hover {{
        background-color: {theme['input_bg']};
    }}
    QFrame#Card {{
        background-color: {theme['card_bg']};
        border: 2px solid {theme['text']};
        border-radius: 5px;
        /* Simple shadow workaround usually needs GraphicsEffect, but border works for sketchy look */
    }}
    """

def get_card_style(rotation=0, is_dark=False):
    theme = DARK_COLORS if is_dark else COLORS
    # We can't rotate frames with CSS alone easily in standard widgets without transform, 
    # but we can simulate the 'sketchy' border style.
    return f"""
        QFrame {{
            background-color: {theme['card_bg']};
            border: 2px solid {theme['text']};
            border-radius: 8px;
            /* To simulate marker strokes, we'd need SVGs, but this is a start */
        }}
    """
