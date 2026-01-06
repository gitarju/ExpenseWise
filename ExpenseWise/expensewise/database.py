import mysql.connector
from mysql.connector import Error
import sys

class DatabaseManager:
    def __init__(self, db_config=None):
        if db_config is None:
            self.db_config = {
                'host': 'localhost',
                'user': 'root',
                'password': '1234',
                'database': 'expense_tracker2' # Keeping consistent with previous main.py
            }
        else:
            self.db_config = db_config
        self.conn = None
        self.cursor = None

    def connect(self):
        """Establish connection to the MySQL database."""
        try:
            self.conn = mysql.connector.connect(**self.db_config)
            if self.conn.is_connected():
                self.cursor = self.conn.cursor(dictionary=True)
                print("[✔] Connected to database successfully.")
                self.ensure_tables()
        except Error as e:
            print(f"[✘] Error connecting to MySQL: {e}")
            # Optional: Attempt to create database if it doesn't exist?
            # For now, assuming the database exists or user receives error.
            sys.exit(1)

    def ensure_tables(self):
        """Create necessary tables if they don't exist."""
        # Transactions table - Added user_id
        query_trans = """
        CREATE TABLE IF NOT EXISTS transactions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            amount DECIMAL(10, 2) NOT NULL,
            category VARCHAR(100) NOT NULL,
            trans_date DATE NOT NULL,
            description VARCHAR(255),
            type VARCHAR(20) NOT NULL DEFAULT 'EXPENSE',
            FOREIGN KEY (user_id) REFERENCES user_profile(id) ON DELETE CASCADE
        );
        """
        # Goals table - Added user_id
        query_goals = """
        CREATE TABLE IF NOT EXISTS goals (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            name VARCHAR(100) NOT NULL,
            target_amount DECIMAL(10, 2) NOT NULL,
            icon VARCHAR(50) DEFAULT '🎯',
            FOREIGN KEY (user_id) REFERENCES user_profile(id) ON DELETE CASCADE
        );
        """
        # User Profile table - Removed default ID, made auto-increment
        query_profile = """
        CREATE TABLE IF NOT EXISTS user_profile (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) DEFAULT 'User',
            username VARCHAR(100) UNIQUE NOT NULL,
            password VARCHAR(255),
            currency VARCHAR(10) DEFAULT '₹'
        );
        """
        try:
            self.cursor.execute(query_profile)
            self.cursor.execute(query_trans)
            self.cursor.execute(query_goals)
            
            # Ensure default profile exists (for backward compatibility or first run)
            self.cursor.execute("SELECT COUNT(*) FROM user_profile")
            if self.cursor.fetchone()['COUNT(*)'] == 0:
                 # Default password is '1234'
                 self.cursor.execute("INSERT INTO user_profile (id, name, username, password) VALUES (1, 'User', 'user', '1234')")
            
            # --- Migrations for existing tables ---
            
            # 1. Add password to user_profile if missing
            self.cursor.execute("SHOW COLUMNS FROM user_profile LIKE 'password'")
            if not self.cursor.fetchone():
                print("Migrating: Adding password column...")
                self.cursor.execute("ALTER TABLE user_profile ADD COLUMN password VARCHAR(255) DEFAULT '1234'")
            
            # 2. Add user_id to transactions if missing
            self.cursor.execute("SHOW COLUMNS FROM transactions LIKE 'user_id'")
            if not self.cursor.fetchone():
                print("Migrating: Adding user_id to transactions...")
                self.cursor.execute("ALTER TABLE transactions ADD COLUMN user_id INT NOT NULL DEFAULT 1")
                self.cursor.execute("ALTER TABLE transactions ADD CONSTRAINT fk_trans_user FOREIGN KEY (user_id) REFERENCES user_profile(id) ON DELETE CASCADE")
                
            # 3. Add user_id to goals if missing
            self.cursor.execute("SHOW COLUMNS FROM goals LIKE 'user_id'")
            if not self.cursor.fetchone():
                print("Migrating: Adding user_id to goals...")
            # 4. Modify id to AUTO_INCREMENT if it's not
            self.cursor.execute("SELECT EXTRA FROM information_schema.columns WHERE table_schema = %s AND table_name = 'user_profile' AND column_name = 'id'", (self.db_config['database'],))
            row = self.cursor.fetchone()
            if row and 'auto_increment' not in row['EXTRA'].lower():
                print("Migrating: Rebuilding ID column for AUTO_INCREMENT...")
                try:
                    # Drop FKs first
                    try: self.cursor.execute("ALTER TABLE transactions DROP FOREIGN KEY fk_trans_user")
                    except: pass
                    try: self.cursor.execute("ALTER TABLE goals DROP FOREIGN KEY fk_goals_user")
                    except: pass
                    
                    # Modify ID
                    self.cursor.execute("ALTER TABLE user_profile MODIFY id INT AUTO_INCREMENT")
                    
                    # Re-add FKs
                    self.cursor.execute("ALTER TABLE transactions ADD CONSTRAINT fk_trans_user FOREIGN KEY (user_id) REFERENCES user_profile(id) ON DELETE CASCADE")
                    self.cursor.execute("ALTER TABLE goals ADD CONSTRAINT fk_goals_user FOREIGN KEY (user_id) REFERENCES user_profile(id) ON DELETE CASCADE")
                    
                    self.conn.commit()
                except Error as e:
                    print(f"Migration error (ID fix): {e}")

            # 5. Migration: Rename email to username if it exists
            self.cursor.execute("SHOW COLUMNS FROM user_profile LIKE 'email'")
            if self.cursor.fetchone():
                print("Migrating: Renaming email to username...")
                try:
                    self.cursor.execute("ALTER TABLE user_profile CHANGE email username VARCHAR(100) UNIQUE")
                    self.conn.commit()
                except Error as e:
                    print(f"Migration error (email -> username): {e}")

            self.conn.commit()
        except Error as e:
            print(f"Error creating tables: {e}")

    def verify_login(self, username, password):
        """Verify credentials and return user_id if successful, else None."""
        try:
            query = "SELECT * FROM user_profile WHERE username = %s"
            self.cursor.execute(query, (username,))
            user = self.cursor.fetchone()
            
            if user:
                # Handle both dict and tuple if necessary
                db_pass = user['password'] if 'password' in user else '1234'
                
                if password == db_pass:
                    return user['id'] if 'id' in user else user[0]
        except Error as e:
            print(f"Login error: {e}")
        return None

    def create_account(self, name, username, password):
        """Create a new user account."""
        try:
            # Check if username exists
            self.cursor.execute("SELECT id FROM user_profile WHERE username = %s", (username,))
            if self.cursor.fetchone():
                return False, "Username already exists."
                
            query = "INSERT INTO user_profile (name, username, password) VALUES (%s, %s, %s)"
            self.cursor.execute(query, (name, username, password))
            self.conn.commit()
            return True, "Account created successfully."
        except Error as e:
            print(f"Create account error: {e}")
            return False, str(e)

    def add_transaction(self, user_id, amount, category, date_obj, description, t_type='EXPENSE'):
        query = "INSERT INTO transactions (user_id, amount, category, trans_date, description, type) VALUES (%s, %s, %s, %s, %s, %s)"
        values = (user_id, amount, category, date_obj, description, t_type)
        try:
            self.cursor.execute(query, values)
            self.conn.commit()
            return True
        except Error as e:
            print(f"Error adding transaction: {e}")
            return False

    def update_transaction(self, user_id, t_id, amount, category, date_obj, description, t_type):
        query = "UPDATE transactions SET amount=%s, category=%s, trans_date=%s, description=%s, type=%s WHERE id=%s AND user_id=%s"
        values = (amount, category, date_obj, description, t_type, t_id, user_id)
        try:
            self.cursor.execute(query, values)
            self.conn.commit()
            return True
        except Error as e:
            print(f"Error updating transaction: {e}")
            return False

    def delete_transaction(self, user_id, t_id):
        query = "DELETE FROM transactions WHERE id=%s AND user_id=%s"
        try:
            self.cursor.execute(query, (t_id, user_id))
            self.conn.commit()
            return True
        except Error as e:
            print(f"Error deleting transaction: {e}")
            return False

    def get_expense_breakdown(self, user_id):
        """Returns list of (category, total_amount) for expenses."""
        query = "SELECT category, SUM(amount) as total FROM transactions WHERE type='EXPENSE' AND user_id=%s GROUP BY category ORDER BY total DESC"
        try:
            self.cursor.execute(query, (user_id,))
            results = self.cursor.fetchall()
            # Handle if cursor returns dictionaries (mysql-connector dictionary=True)
            cleaned_data = []
            for row in results:
                if isinstance(row, dict):
                    cleaned_data.append((row['category'], row['total']))
                else:
                    cleaned_data.append(row)
            return cleaned_data
        except Error as e:
            print(f"Error fetching breakdown: {e}")
            return []

    def get_recent_transactions(self, user_id, limit=5):
        query = "SELECT * FROM transactions WHERE user_id=%s ORDER BY trans_date DESC, id DESC LIMIT %s"
        self.cursor.execute(query, (user_id, limit))
        return self.cursor.fetchall()

    def get_all_transactions(self, user_id):
        query = "SELECT * FROM transactions WHERE user_id=%s ORDER BY trans_date DESC, id DESC"
        self.cursor.execute(query, (user_id,))
        return self.cursor.fetchall()

    def set_goal(self, user_id, name, target, icon='🎯'):
        try:
            self.cursor.execute("DELETE FROM goals WHERE user_id=%s", (user_id,))
            query = "INSERT INTO goals (user_id, name, target_amount, icon) VALUES (%s, %s, %s, %s)"
            self.cursor.execute(query, (user_id, name, target, icon))
            self.conn.commit()
            return True
        except Error as e:
            print(f"Error setting goal: {e}")
            return False

    def delete_goal(self, user_id):
        try:
            self.cursor.execute("DELETE FROM goals WHERE user_id=%s", (user_id,))
            self.conn.commit()
            return True
        except Error as e:
            print(f"Error deleting goal: {e}")
            return False

    def get_goal(self, user_id):
        try:
            self.cursor.execute("SELECT * FROM goals WHERE user_id=%s LIMIT 1", (user_id,))
            return self.cursor.fetchone()
        except Error as e:
            print(f"Error fetching goal: {e}")
            return None

    def get_balance(self, user_id):
        # Income - Expenses
        query = """
        SELECT 
            COALESCE(SUM(CASE WHEN type = 'INCOME' THEN amount ELSE 0 END), 0) as total_income,
            COALESCE(SUM(CASE WHEN type = 'EXPENSE' THEN amount ELSE 0 END), 0) as total_expenses
        FROM transactions WHERE user_id = %s
        """
        self.cursor.execute(query, (user_id,))
        result = self.cursor.fetchone()
        if not result: return 0.0
        return result['total_income'] - result['total_expenses']

    def get_profile(self, user_id):
        try:
            self.cursor.execute("SELECT * FROM user_profile WHERE id=%s", (user_id,))
            return self.cursor.fetchone()
        except Error as e:
            print(f"Error fetching profile: {e}")
            return None

    def update_profile(self, user_id, name, username, password=None):
        try:
            # Check if new username is taken by someone else
            self.cursor.execute("SELECT id FROM user_profile WHERE username=%s AND id!=%s", (username, user_id))
            if self.cursor.fetchone():
                 return False # Username taken

            if password:
                query = "UPDATE user_profile SET name=%s, username=%s, password=%s WHERE id=%s"
                self.cursor.execute(query, (name, username, password, user_id))
            else:
                query = "UPDATE user_profile SET name=%s, username=%s WHERE id=%s"
                self.cursor.execute(query, (name, username, user_id))
            self.conn.commit()
            return True
        except Error as e:
            print(f"Error updating profile: {e}")
            return False

    def update_password_secure(self, user_id, current_password, new_password):
        """Verifies old password and updates to new one."""
        try:
            # Verify old password
            self.cursor.execute("SELECT password FROM user_profile WHERE id=%s", (user_id,))
            res = self.cursor.fetchone()
            if not res:
                return False, "User not found."
            
            # handle dict/tuple
            stored_pass = res['password'] if isinstance(res, dict) else res[0]
            
            if stored_pass != current_password:
                return False, "Incorrect current password."
                
            # Update
            self.cursor.execute("UPDATE user_profile SET password=%s WHERE id=%s", (new_password, user_id))
            self.conn.commit()
            return True, "Success"
        except Error as e:
            print(f"Error updating password: {e}")
            return False, str(e)

    def get_summary_by_category(self, user_id, t_type='EXPENSE'):
        query = "SELECT category, SUM(amount) as total FROM transactions WHERE type = %s AND user_id = %s GROUP BY category ORDER BY total DESC"
        self.cursor.execute(query, (t_type, user_id))
        return self.cursor.fetchall()
    
    def get_categories(self, user_id, t_type='EXPENSE'):
        """Fetch distinct categories from transactions filtered by type."""
        query = "SELECT DISTINCT category FROM transactions WHERE type = %s AND user_id = %s ORDER BY category ASC"
        self.cursor.execute(query, (t_type, user_id))
        rows = self.cursor.fetchall()
        
        if t_type == 'INCOME':
            defaults = ["💰 Salary", "💻 Freelance", "🎁 Gift", "📈 Investments", "📦 Others"]
        else:
            defaults = ["🍔 Food", "🚗 Transport", "🛍️ Shopping", "💡 Bills", "🎬 Entertainment", "🏥 Health", "📦 Others"]
            
        # Clean up existing to remove duplicates that match defaults (e.g. "Salary" vs "💰 Salary")
        # Helper to strip non-ascii (emojis) or just split
        def clean_cat(c):
            return c.split(' ', 1)[1] if ' ' in c else c
            
        default_clean = {clean_cat(d) for d in defaults}
        
        # Filter existing: keep only if it's NOT in defaults (fuzzy match) AND not exactly in defaults
        filtered_existing = []
        for row in rows:
            cat = row['category']
            if not cat: continue
            if cat in defaults: continue # Already in defaults
            
            # Check if this is a legacy version of a default
            # e.g. cat="Salary", default_clean has "Salary"
            if cat in default_clean:
                continue
            
            filtered_existing.append(cat)

        # Merge unique
        return sorted(list(set(defaults + filtered_existing)))
    
    def get_todays_total(self, user_id, t_type='EXPENSE'):
        import datetime
        today = datetime.date.today()
        query = "SELECT SUM(amount) as total FROM transactions WHERE type = %s AND trans_date = %s AND user_id = %s"
        self.cursor.execute(query, (t_type, today, user_id))
        res = self.cursor.fetchone()
        return res['total'] if res['total'] else 0.0

    def get_savings_progress(self, user_id):
        """Calculate progress towards the current goal."""
        goal = self.get_goal(user_id)
        if not goal:
            return 0, 0, None # current, target, goal_data
            
        target = goal['target_amount']
        bal = self.get_balance(user_id)
        if bal < 0: bal = 0
        
        return bal, target, goal

    def get_monthly_total(self, user_id, t_type='EXPENSE'):
        import datetime
        today = datetime.date.today()
        # Month start
        start_date = today.replace(day=1)
        # Next month start (to get end of month effectively) - simpler is just match Month and Year logic or >= start_date
        query = "SELECT SUM(amount) as total FROM transactions WHERE type = %s AND trans_date >= %s AND user_id = %s"
        self.cursor.execute(query, (t_type, start_date, user_id))
        res = self.cursor.fetchone()
        return res['total'] if res['total'] else 0.0

    def get_top_monthly_expense(self, user_id):
        """Get the highest expense category and amount for the current month."""
        import datetime
        today = datetime.date.today()
        start_date = today.replace(day=1)
        query = "SELECT category, SUM(amount) as total FROM transactions WHERE type='EXPENSE' AND trans_date >= %s AND user_id=%s GROUP BY category ORDER BY total DESC LIMIT 1"
        try:
            self.cursor.execute(query, (start_date, user_id))
            res = self.cursor.fetchone()
            if res:
                # Handle dict or tuple
                if isinstance(res, dict):
                    return res['category'], res['total']
                else:
                    return res[0], res[1]
            return None, 0.0
        except Error as e:
            print(f"Error fetching top spend: {e}")
            return None, 0.0

    def close(self):
        if self.conn and self.conn.is_connected():
            self.cursor.close()
            self.conn.close()
            print("Database connection closed.")
