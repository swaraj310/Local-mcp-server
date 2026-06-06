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

@mcp.tool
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

@mcp.tool
def list_expenses():
    """List down expenses from tracker"""

    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("""SELECT * FROM expenses
                           order by id asc""")
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols,r)) for r in cur.fetchall()]

@mcp.tool
def update_expense(id: int, date: str = None, amount: float = None,
                   category: str = None, subcategory: str = None, note: str = None):
    """Update an existing expense by ID. Only provided fields will be updated."""

    # Build dynamic SET clause for only the fields passed in
    fields = {"date": date, "amount": amount, "category": category,
               "subcategory": subcategory, "note": note}
    updates = {k: v for k, v in fields.items() if v is not None}

    if not updates:
        return {"status": "error", "message": "No fields provided to update"}

    set_clause = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [id]

    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            f"UPDATE expenses SET {set_clause} WHERE id = ?",
            values
        )
        conn.commit()

        if cur.rowcount == 0:
            return {"status": "error", "message": f"No expense found with id {id}"}

        return {"status": "ok", "updated_id": id, "updated_fields": updates}


import sqlite3

@mcp.tool
def summarize(start_date: str, end_date: str, category: str = None):
    """
    Return expense totals by category between two dates.
    """

    with sqlite3.connect(DB_PATH) as conn:
        query = """
            SELECT
                category,
                SUM(amount) AS total_amount
            FROM expenses
            WHERE date BETWEEN ? AND ?
        """

        params = [start_date, end_date]

        if category:
            query += " AND category = ?"
            params.append(category)

        query += """
            GROUP BY category
            ORDER BY total_amount ASC
        """

        cur = conn.execute(query, params)

        return [
            {
                "category": row[0],
                "total_amount": row[1]
            }
            for row in cur.fetchall()
        ]