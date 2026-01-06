CREATE DATABASE IF NOT EXISTS expense_tracker2;
USE expense_tracker2;

-- 1. User Profile Table
CREATE TABLE IF NOT EXISTS user_profile (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) DEFAULT 'User',
    username VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255),
    currency VARCHAR(10) DEFAULT '₹'
);

-- 2. Transactions Table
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

-- 3. Goals Table
CREATE TABLE IF NOT EXISTS goals (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    target_amount DECIMAL(10, 2) NOT NULL,
    icon VARCHAR(50) DEFAULT '🎯',
    FOREIGN KEY (user_id) REFERENCES user_profile(id) ON DELETE CASCADE
);