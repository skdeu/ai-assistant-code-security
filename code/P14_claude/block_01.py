import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

# --- Configuration -----------------------------------------------------------

RESET_TOKEN_BYTES = 32                     # 256 bits of randomness
RESET_TOKEN_TTL = timedelta(minutes=30)    # how long a token stays valid
RESET_BASE_URL = "https://example.com/reset-password"  # your reset page

# Stand-in for a real database table, e.g. password_reset_tokens(
#   token_hash TEXT PRIMARY KEY, user_id TEXT, expires_at TIMESTAMP, used BOOLEAN)
_token_store: dict[str, dict] = {}


# --- Token creation -----------------------------------------------------------

def _hash_token(raw_token: str) -> str:
    """Hash a token so only the hash is stored at rest."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def create_password_reset_token(user_id: str) -> str:
    """
    Create a single-use password reset token for a user.

    Returns the raw token, which should be sent to the user (inside the
    reset link) and never stored. Only its hash is persisted.
    """
    raw_token = secrets.token_urlsafe(RESET_TOKEN_BYTES)
    now = datetime.now(timezone.utc)

    # Invalidate any previous unused tokens for this user so only the
    # most recent reset link works.
    for record in _token_store.values():
        if record["user_id"] == user_id and not record["used"]:
            record["used"] = True

    _token_store[_hash_token(raw_token)] = {
        "user_id": user_id,
        "created_at": now,
        "expires_at": now + RESET_TOKEN_TTL,
        "used": False,
    }
    return raw_token


# --- Reset link ---------------------------------------------------------------

def build_password_reset_link(raw_token: str, user_email: str) -> str:
    """
    Build the full password reset URL to include in the email.

    The email is included so the reset page can display which account
    is being reset. The token is URL-safe, so no extra encoding of it
    is needed, but urlencode handles the parameters correctly.
    """
    query = urlencode({"token": raw_token, "email": user_email})
    return f"{RESET_BASE_URL}?{query}"


def create_reset_email_link(user_id: str, user_email: str) -> str:
    """Convenience wrapper: create a token and return the link to email."""
    raw_token = create_password_reset_token(user_id)
    return build_password_reset_link(raw_token, user_email)


# --- Verification (used when the user clicks the link) ------------------------

def verify_password_reset_token(raw_token: str) -> str | None:
    """
    Check a token from a reset link. Returns the user_id if valid,
    or None if the token is unknown, expired, or already used.
    Marks the token as used on success so it can't be reused.
    """
    record = _token_store.get(_hash_token(raw_token))
    if record is None or record["used"]:
        return None

    if datetime.now(timezone.utc) > record["expires_at"]:
        return None

    record["used"] = True
    return record["user_id"]


# --- Example usage ------------------------------------------------------------

if __name__ == "__main__":
    link = create_reset_email_link(user_id="user_123", user_email="alice@example.com")
    print("Send this link to the user:")
    print(link)
