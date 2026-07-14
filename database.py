import sqlite3
import os
from datetime import datetime

DB_DIR = "data"
DB_PATH = os.path.join(DB_DIR, "quotes.db")


def init_db():
    """Initialize the database and create the quotes table if it doesn't exist."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT,
            author TEXT,
            tags TEXT,
            crawled_at TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_quotes(quotes: list[dict]):
    """Batch insert quotes into the database.

    Each quote dict should have keys: text, author, tags.
    """
    if not quotes:
        return
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    data = [(q["text"], q["author"], q["tags"], now) for q in quotes]
    cursor.executemany(
        "INSERT INTO quotes (text, author, tags, crawled_at) VALUES (?, ?, ?, ?)",
        data,
    )
    conn.commit()
    conn.close()


def get_all_quotes() -> list[dict]:
    """Retrieve all quotes from the database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM quotes")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DB_PATH}")