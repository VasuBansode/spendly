import os
import sqlite3
from datetime import datetime

from werkzeug.security import generate_password_hash

# Path to spendly.db in the project root (this file lives in database/).
_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "spendly.db",
)


def get_db():
    """Return a SQLite connection with dict-like rows and FK enforcement on."""
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row
    # Foreign keys are OFF by default in SQLite and must be enabled per
    # connection, so do it here on every connection.
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they don't exist. Safe to call repeatedly."""
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT NOT NULL,
            email         TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at    TEXT DEFAULT (datetime('now'))
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL REFERENCES users(id),
            amount      REAL NOT NULL,
            category    TEXT NOT NULL,
            date        TEXT NOT NULL,
            description TEXT,
            created_at  TEXT DEFAULT (datetime('now'))
        )
        """
    )
    conn.commit()
    conn.close()


def seed_db():
    """Insert demo data once. No-op if the users table already has rows."""
    conn = get_db()

    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count > 0:
        conn.close()
        return

    cursor = conn.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        ("Demo User", "demo@spendly.com", generate_password_hash("demo123")),
    )
    user_id = cursor.lastrowid

    # Dates spread across the current month, always YYYY-MM-DD.
    month = datetime.now().strftime("%Y-%m")
    expenses = [
        (user_id, 12.50, "Food", f"{month}-02", "Lunch at cafe"),
        (user_id, 45.00, "Transport", f"{month}-04", "Monthly metro pass"),
        (user_id, 120.75, "Bills", f"{month}-06", "Electricity bill"),
        (user_id, 30.00, "Health", f"{month}-09", "Pharmacy"),
        (user_id, 25.00, "Entertainment", f"{month}-12", "Movie tickets"),
        (user_id, 89.99, "Shopping", f"{month}-15", "New shoes"),
        (user_id, 15.00, "Other", f"{month}-18", "Gift"),
        (user_id, 8.25, "Food", f"{month}-21", "Coffee and snacks"),
    ]
    conn.executemany(
        """
        INSERT INTO expenses (user_id, amount, category, date, description)
        VALUES (?, ?, ?, ?, ?)
        """,
        expenses,
    )

    conn.commit()
    conn.close()
