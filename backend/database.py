import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "carnival.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            uid TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            balance INTEGER NOT NULL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS stalls (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            icon TEXT NOT NULL,
            cost INTEGER NOT NULL,
            win_chance REAL NOT NULL DEFAULT 0,
            prize INTEGER NOT NULL DEFAULT 0,
            traffic INTEGER NOT NULL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            time TEXT NOT NULL,
            uid TEXT NOT NULL,
            user_name TEXT NOT NULL,
            label TEXT NOT NULL,
            amount_text TEXT NOT NULL,
            css_class TEXT NOT NULL,
            balance_after INTEGER NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS meta (
            key TEXT PRIMARY KEY,
            value INTEGER NOT NULL
        )
    """)

    # Seed default users if empty
    if cur.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO users (uid, name, balance) VALUES (?, ?, ?)",
            [
                ("IOI-101", "Aman", 200),
                ("IOI-102", "Priya", 150),
            ],
        )

    # Seed default stalls if empty
    if cur.execute("SELECT COUNT(*) FROM stalls").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO stalls (id, name, icon, cost, win_chance, prize, traffic) VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                ("coding", "Coding Challenge", "💻", 50, 0.20, 120, 0),
                ("ring", "Ring Toss", "🍩", 30, 0.30, 100, 0),
                ("pizza", "Pizza Stall", "🍕", 40, 0.00, 0, 0),
                ("vr", "VR Rollercoaster", "🎢", 60, 0.15, 150, 0),
                ("darts", "Balloon Darts", "🎯", 20, 0.40, 60, 0),
            ],
        )

    cur.execute("INSERT OR IGNORE INTO meta (key, value) VALUES ('total_revenue', 0)")
    cur.execute("INSERT OR IGNORE INTO meta (key, value) VALUES ('total_visits', 0)")

    conn.commit()
    conn.close()