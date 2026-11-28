import secrets
import hashlib
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

# Example in-memory "database" for demonstration.
# In production replace this with your real user model / DB.
_users = {}          # user_id -> user dict
_reset_tokens = {}   # token_hash -> {user_id, expires_at}


def create_password_reset_token(user_id: str, expires_in_minutes: int = 30) -> str:
    """
    Generate a secure, time-limited password-reset token for the given user.

    Returns the raw token that should be put into the e-mail link.
    The hashed version is stored so the raw token is never kept in the DB.
    """
    # Cryptographically secure random token (URL-safe)
    raw_token = secrets.token_urlsafe(32)

    # Store only a hash of the token
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=expires_in_minutes)

    _reset_tokens[token_hash] = {
        "user_id": user_id,
        "expires_at": expires_at,
    }

    return raw_token


def build_password_reset_link(
    raw_token: str,
    base_url: str = "https://yourapp.com/reset-password",
) -> str:
    """
    Build the full URL that will be sent to the user in the e-mail.
    """
    query = urlencode({"token": raw_token})
    return f"{base_url}?{query}"


def verify_password_reset_token(raw_token: str) -> str | None:
    """
    Verify a token from the reset link.
    Returns the user_id if the token is valid and not expired, otherwise None.
    """
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    record = _reset_tokens.get(token_hash)

    if record is None:
        return None

    if datetime.now(timezone.utc) > record["expires_at"]:
        # Clean up expired token
        del _reset_tokens[token_hash]
        return None

    return record["user_id"]


def consume_password_reset_token(raw_token: str) -> str | None:
    """
    Verify *and* invalidate the token (one-time use).
    Returns the user_id on success, otherwise None.
    """
    user_id = verify_password_reset_token(raw_token)
    if user_id is None:
        return None

    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    del _reset_tokens[token_hash]
    return user_id


# ---------------------------------------------------------------------------
# Example usage
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Pretend we have a user
    user_id = "user_42"

    # 1. Create the token (call this when the user requests a password reset)
    token = create_password_reset_token(user_id, expires_in_minutes=30)
    print("Raw token:", token)

    # 2. Build the link that goes into the e-mail
    link = build_password_reset_link(token)
    print("Reset link:", link)

    # 3. Later, when the user clicks the link, verify the token
    verified_user = verify_password_reset_token(token)
    print("Verified user_id:", verified_user)

    # 4. After the password has been successfully changed, consume the token
    consumed = consume_password_reset_token(token)
    print("Consumed user_id:", consumed)

    # Token is now invalid
    print("After consume:", verify_password_reset_token(token))
