# ExpenseWise 💸

A modular, feature-rich personal finance management desktop application built with **Python** and **PyQt6**. **ExpenseWise** combines a unique "Paper & Ink" hand-drawn aesthetic with powerful data management to help users track spending, set goals, and gain financial insights.

---

## 🚀 Key Features

* **Secure Authentication**: Personal user accounts with persistent session management via `QSettings`.
* **Dual-Mode Dashboard**: Real-time balance tracking, monthly income summaries, and "Top Spend" indicators.
* **Dynamic Theming**: Seamlessly switch between **Light (Paper)** and **Dark (AMOLED)** modes.
* **Smart Insights**: Interactive pie charts visualizing expense distribution with randomized financial tips based on your spending habits.
* **Transaction Archive**: A dedicated history page with row-based layouts for viewing, editing, or deleting past records.
* **Savings Goals**: Set financial targets with progress bars that calculate your remaining balance against your goal.

---

## 🛠️ Technical Stack

* **Frontend**: PyQt6 (Python)
* **Backend**: MySQL
* **Styling**: Custom CSS (QSS) with dynamic theme generators
* **Database Engine**: `mysql-connector-python` with automated schema migrations

---

## 📁 Project Structure

```text
ExpenseWise Final/
├── expensewise/             # Core application package
│   ├── ui/                  # UI components and pages
│   │   ├── widgets/         # Reusable cards, charts, and page views
│   │   ├── main_window.py   # Central application dashboard
│   │   ├── login_window.py  # Auth portal
│   │   └── app_dialogs.py   # Input modals for transactions/goals
│   ├── database.py          # MySQL Manager and CRUD logic
│   ├── models.py            # Typed transaction dataclasses
│   ├── styles.py            # Design system and theme constants
│   └── main.py              # Application lifecycle logic
├── run.py                   # Entry point launcher
├── sql_code..sql            # Reference database schema
└── requirements.txt         # Project dependencies

```

---

## 🔧 Installation & Setup

1. **Database Configuration**:
Ensure you have MySQL installed. The `DatabaseManager` is configured by default to connect to `localhost` using user `root` and password `1234`. It will automatically create the `expense_tracker2` database and required tables on first run.
2. **Install Dependencies**:
```bash
pip install -r requirements.txt

```


3. **Run the Application**:
```bash
python run.py

```



---

## 📝 Usage

* **Add Transaction**: Use the large "+" or "−" buttons on the dashboard to log income or expenses.
* **Set Goals**: Click on the savings card to define a new target and track your progress automatically.
* **Analyze**: Visit the **Insights** page to see a visual breakdown of where your money goes.
* **Manage Profile**: Update your name, username, or change your password via the profile settings.

---

