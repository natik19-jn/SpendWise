import sqlite3
from pathlib import Path

import pandas as pd

# Database file ka exact path (database.py wale folder ke andar spendwise.db)
DB_PATH = Path(__file__).with_name("spendwise.db")


def get_connection():
    """Local SQLite database se connection open karta hai."""
    return sqlite3.connect(DB_PATH)


def create_table():
    """Expenses aur settings tables banata hai agar pehle se nahi hain."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expense_date TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                description TEXT
            )
            """
        )
        # Monthly budget jaise settings save karne ke liye simple key-value table
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        # Category-wise monthly budgets (naya table, existing schema untouched)
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS category_budgets (
                category TEXT PRIMARY KEY,
                monthly_limit REAL NOT NULL CHECK(monthly_limit >= 0)
            )
            """
        )


def add_expense(expense_date, amount, category, description):
    """Ek naya expense database mein save karta hai."""
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO expenses (expense_date, amount, category, description)
            VALUES (?, ?, ?, ?)
            """,
            (expense_date.isoformat(), amount, category, description.strip()),
        )


def load_expenses():
    """Saare saved expenses padhkar ek Pandas DataFrame mein return karta hai."""
    with get_connection() as conn:
        return pd.read_sql_query(
            """
            SELECT id, expense_date, amount, category, description
            FROM expenses
            ORDER BY expense_date DESC, id DESC
            """,
            conn,
        )


def update_expense(expense_id, expense_date, amount, category, description):
    """Existing expense ko uski unique ID se update karta hai."""
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE expenses
            SET expense_date = ?, amount = ?, category = ?, description = ?
            WHERE id = ?
            """,
            (
                expense_date.isoformat(),
                amount,
                category,
                description.strip(),
                int(expense_id),
            ),
        )


def delete_expense(expense_id):
    """Unique ID ke basis par ek expense delete karta hai."""
    with get_connection() as conn:
        conn.execute("DELETE FROM expenses WHERE id = ?", (int(expense_id),))


def get_monthly_budget(default_budget=10000.0):
    """Saved monthly budget return karta hai (agar nahi hai toh default)."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT value FROM settings WHERE key = 'monthly_budget'"
        ).fetchone()
    return float(row[0]) if row else default_budget


def set_monthly_budget(amount):
    """Monthly budget ko settings table mein save ya update karta hai."""
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO settings (key, value)
            VALUES ('monthly_budget', ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (str(float(amount)),),
        )


def get_category_budgets():
    """Saare category budgets ko {category: limit} dict ke roop mein return karta hai."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT category, monthly_limit FROM category_budgets"
        ).fetchall()
    return {category: float(limit) for category, limit in rows}


def set_category_budget(category, amount):
    """Ek category ka monthly budget save ya update karta hai."""
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO category_budgets (category, monthly_limit)
            VALUES (?, ?)
            ON CONFLICT(category) DO UPDATE SET monthly_limit = excluded.monthly_limit
            """,
            (category, float(amount)),
        )


def delete_category_budget(category):
    """Ek category ka budget hata deta hai."""
    with get_connection() as conn:
        conn.execute("DELETE FROM category_budgets WHERE category = ?", (category,)) 