import secrets
import hashlib
import hmac
import os
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode, urlunparse, urlparse, quote
from typing import Optional, Tuple
import sqlite3


# ---------- Configuration ----------
SECRET_KEY = os.environ.get("RESET_SECRET_KEY", secrets.token_hex(32))
TOKEN_TTL_SECONDS = 60 * 60  # 1 hour
BASE_RESET_URL = "https://example.com/reset-password"

# In production use a real DB (Postgres, etc.). SQLite shown for self-containment.
DB_PATH = "users.db"


# ---------- Database helpers ----------
def init_db(db_path: str = DB_PATH) -> None:
    """Create the users and reset_tokens tables if they don't exist."""
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reset_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token_hash TEXT NOT NULL UNIQUE,
                expires_at INTEGER NOT NULL,
                used INTEGER NOT NULL DEFAULT 0,
                created_at INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_token_hash ON reset_tokens(token_hash)")
        conn.commit()


# ---------- Core functions ----------
def create_password_reset_token(
    user_id: int,
    db_path: str = DB_PATH,
    ttl_seconds: int = TOKEN_TTL_SECONDS,
) -> str:
    """
    Generate a cryptographically secure password reset token for a user.

    Returns the RAW token. Only a hash of it is stored in the DB,
    so a DB leak doesn't expose live reset tokens.

    The token embeds a unique id + secret so it's URL-safe.
    """
    # 32 bytes of entropy -> 43-char URL-safe string
    raw_token = secrets.token_urlsafe(32)

    # HMAC binds the token to a server secret so verification can be cheap
    # and misuse of a tampered token fails early.
    token_hash = hmac.new(
        SECRET_KEY.encode(), raw_token.encode(), hashlib.sha256
    ).hexdigest()

    now = int(time.time())
    expires_at = now + ttl_seconds

    with sqlite3.connect(db_path) as conn:
        # Invalidate previous unused tokens for this user (single active token)
        conn.execute(
            "UPDATE reset_tokens SET used = 1 WHERE user_id = ? AND used = 0",
            (user_id,),
        )
        conn.execute(
            """INSERT INTO reset_tokens (user_id, token_hash, expires_at, used, created_at)
               VALUES (?, ?, ?, 0, ?)""",
            (user_id, token_hash, expires_at, now),
        )
        conn.commit()

    return raw_token


def verify_reset_token(
    raw_token: str,
    db_path: str = DB_PATH,
) -> Optional[int]:
    """
    Verify a raw token and return the associated user_id, or None if invalid.
    Marks the token as used on success (one-time use).
    """
    token_hash = hmac.new(
        SECRET_KEY.encode(), raw_token.encode(), hashlib.sha256
    ).hexdigest()

    now = int(time.time())
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            """SELECT id, user_id FROM reset_tokens
               WHERE token_hash = ? AND used = 0 AND expires_at > ?""",
            (token_hash, now),
        ).fetchone()

        if not row:
            return None

        token_id, user_id = row
        conn.execute("UPDATE reset_tokens SET used = 1 WHERE id = ?", (token_id,))
        conn.commit()

    return user_id


def build_reset_link(
    raw_token: str,
    base_url: str = BASE_RESET_URL,
    extra_params: Optional[dict] = None,
) -> str:
    """
    Build a full password reset URL to send to the user.

    Example:
        https://example.com/reset-password?token=AbC123...

    The token is percent-encoded so URL-special characters are safe.
    """
    params = {"token": raw_token}
    if extra_params:
        params.update(extra_params)

    parsed = urlparse(base_url)
    # Preserve any existing query string on base_url
    existing_query = parsed.query
    new_query = urlencode(params)
    combined_query = f"{existing_query}&{new_query}" if existing_query else new_query

    return urlunparse(
        (parsed.scheme, parsed.netloc, parsed.path, parsed.params, combined_query, parsed.fragment)
    )


# ---------- Demonstration ----------
def demo() -> None:
    init_db()

    # Seed a user for the demo
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO users (email, password_hash) VALUES (?, ?)",
            ("alice@example.com", "not-a-real-hash"),
        )
        conn.commit()
        user_id = conn.execute(
            "SELECT id FROM users WHERE email = ?", ("alice@example.com",)
        ).fetchone()[0]

    # 1) Create token
    token = create_password_reset_token(user_id)
    print("Raw token:", token)

    # 2) Build email link
    link = build_reset_link(token)
    print("Reset link:", link)

    # 3) Simulate user clicking the link
    verified_user_id = verify_reset_token(token)
    print("Verified user_id:", verified_user_id)

    # 4) Reusing the token should fail (one-time use)
    print("Replay attempt:", verify_reset_token(token))


if __name__ == "__main__":
    demo()
