import sqlite3 
import os
from fastmcp import FastMCP

DB_PATH = os.path.join(os.path.dirname(__file__),"expense.db")


mcp = FastMCP("Expense Tracker")

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT,
                note TEXT
            )
        """)
        conn.commit()
init_db()

def add_expense(date, amount, category, subcategory="", note=""):
    """Add new expense to tracker"""

    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            """
            INSERT INTO expenses
            (date, amount, category, subcategory, note)
            VALUES (?, ?, ?, ?, ?)
            """,
            (date, amount, category, subcategory, note)
        )

        conn.commit()

        return {
            "status": "ok",
            "id": cur.lastrowid
        }

def list_expenses():
    """List down expenses from tracker"""

    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("""SELECT * FROM expenses
                           order by id asc""")
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols,r)) for r in cur.fetchall()]

print(list_expenses())