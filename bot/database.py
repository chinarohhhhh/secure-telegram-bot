import sqlite3
import time

DB = "securebot.db"

def init_db():
    with sqlite3.connect(DB) as conn:
        c = conn.cursor()

        c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            telegram_id INTEGER PRIMARY KEY,
            username TEXT,
            approved INTEGER DEFAULT 0,
            setup_complete INTEGER DEFAULT 0,
            public_key TEXT,
            last_action INTEGER DEFAULT 0,
            is_premium INTEGER DEFAULT 0
        )
        """)

        c.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender INTEGER,
            recipient INTEGER,
            ciphertext TEXT,
            timestamp INTEGER
        )
        """)

        conn.commit()

# ---------------- USERS ----------------

def add_user(tid, username):
    with sqlite3.connect(DB) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO users (telegram_id, username) VALUES (?, ?)",
            (tid, username)
        )

def approve_user(tid):
    with sqlite3.connect(DB) as conn:
        conn.execute("UPDATE users SET approved=1 WHERE telegram_id=?", (tid,))

def is_user_approved(tid):
    with sqlite3.connect(DB) as conn:
        row = conn.execute(
            "SELECT approved FROM users WHERE telegram_id=?", (tid,)
        ).fetchone()
        return row and row[0] == 1

def has_user_setup(tid):
    with sqlite3.connect(DB) as conn:
        row = conn.execute(
            "SELECT setup_complete FROM users WHERE telegram_id=?", (tid,)
        ).fetchone()
        return row and row[0] == 1

def save_public_key(tid, key):
    with sqlite3.connect(DB) as conn:
        conn.execute(
            "UPDATE users SET public_key=?, setup_complete=1 WHERE telegram_id=?",
            (key, tid)
        )

def get_public_key(tid):
    with sqlite3.connect(DB) as conn:
        row = conn.execute(
            "SELECT public_key FROM users WHERE telegram_id=?", (tid,)
        ).fetchone()
        return row[0] if row else None

# ---------------- MESSAGES ----------------

def store_message(sender, recipient, ciphertext):
    with sqlite3.connect(DB) as conn:
        conn.execute(
            "INSERT INTO messages (sender, recipient, ciphertext, timestamp) VALUES (?, ?, ?, ?)",
            (sender, recipient, ciphertext, int(time.time()))
        )

def get_inbox(tid):
    with sqlite3.connect(DB) as conn:
        return conn.execute(
            "SELECT sender, ciphertext, timestamp FROM messages WHERE recipient=?",
            (tid,)
        ).fetchall()

# ---------------- ABUSE ----------------

def rate_limited(tid, seconds=5):
    now = int(time.time())
    with sqlite3.connect(DB) as conn:
        row = conn.execute(
            "SELECT last_action FROM users WHERE telegram_id=?", (tid,)
        ).fetchone()

        if row and now - row[0] < seconds:
            return True

        conn.execute(
            "UPDATE users SET last_action=? WHERE telegram_id=?",
            (now, tid)
        )
        return False
