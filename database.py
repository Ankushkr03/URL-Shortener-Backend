"""
database.py — SQLite database layer for the URL Shortener.

Handles table creation, URL storage, retrieval, click tracking,
expiration checks, and analytics queries.
"""

import sqlite3
from datetime import datetime

DATABASE = "urls.db"


def get_connection():
    """Return a new SQLite connection with row factory enabled."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the `urls` table if it does not already exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            short_code  TEXT    UNIQUE NOT NULL,
            original_url TEXT   NOT NULL,
            created_at  TEXT    NOT NULL,
            expires_at  TEXT,
            click_count INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def code_exists(short_code: str) -> bool:
    """Return True if short_code is already stored in the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM urls WHERE short_code = ?", (short_code,))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists


def save_url(short_code: str, original_url: str, expires_at: str | None = None):
    """Insert a new short_code → original_url mapping."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO urls (short_code, original_url, created_at, expires_at) "
        "VALUES (?, ?, ?, ?)",
        (short_code, original_url, datetime.utcnow().isoformat(), expires_at),
    )
    conn.commit()
    conn.close()


def get_url(short_code: str) -> str | None:
    """
    Fetch the original URL for the given short_code.

    • Returns None if the code does not exist or has expired.
    • Increments click_count on a successful lookup.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT original_url, expires_at FROM urls WHERE short_code = ?",
        (short_code,),
    )
    row = cursor.fetchone()

    if row is None:
        conn.close()
        return None

    # Check expiration
    if row["expires_at"]:
        if datetime.utcnow().isoformat() > row["expires_at"]:
            conn.close()
            return None

    # Increment click count
    cursor.execute(
        "UPDATE urls SET click_count = click_count + 1 WHERE short_code = ?",
        (short_code,),
    )
    conn.commit()
    conn.close()
    return row["original_url"]


def get_link_details(short_code: str) -> dict | None:
    """Return full details for a single link, or None if not found."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM urls WHERE short_code = ?", (short_code,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return None

    return {
        "id": row["id"],
        "short_code": row["short_code"],
        "original_url": row["original_url"],
        "created_at": row["created_at"],
        "expires_at": row["expires_at"],
        "click_count": row["click_count"],
    }


def get_analytics() -> dict:
    """Return aggregate analytics: total links, total clicks, top 10 links."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) AS total_links FROM urls")
    total_links = cursor.fetchone()["total_links"]

    cursor.execute("SELECT COALESCE(SUM(click_count), 0) AS total_clicks FROM urls")
    total_clicks = cursor.fetchone()["total_clicks"]

    cursor.execute(
        "SELECT short_code, original_url, click_count, created_at "
        "FROM urls ORDER BY click_count DESC LIMIT 10"
    )
    top_links = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return {
        "total_links": total_links,
        "total_clicks": total_clicks,
        "top_links": top_links,
    }
