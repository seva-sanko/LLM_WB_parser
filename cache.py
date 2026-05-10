import sqlite3
import json
from config import DB_PATH


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS review_classifications (
            review_id TEXT PRIMARY KEY,
            product_id TEXT NOT NULL,
            result TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def get_cached(review_id: str) -> dict | None:
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT result FROM review_classifications WHERE review_id = ?",
        (review_id,),
    ).fetchone()
    conn.close()
    return json.loads(row[0]) if row else None


def save_cached(review_id: str, product_id: str, result: dict):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT OR REPLACE INTO review_classifications (review_id, product_id, result) VALUES (?, ?, ?)",
        (review_id, product_id, json.dumps(result, ensure_ascii=False)),
    )
    conn.commit()
    conn.close()
