
import secrets
import hashlib
import hmac
import time
from urllib.parse import urlencode, urljoin


# Configuration
PASSWORD_RESET_BASE_URL = "https://example.com/reset-password"
PASSWORD_RESET_TOKEN_EXPIRY_SECONDS = 3600  # 1 hour


def create_password_reset_token(user_id: str) -> dict:
    """
    Create a password reset token for a user.

    Returns:
        A dictionary containing:
        - token: Raw token to send to the user.
        - token_hash: Hash to store in the database.
        - user_id: User identifier.
        - expires_at: Unix timestamp of expiration.
    """

    # Generate a cryptographically secure random token
    token = secrets.token_urlsafe(32)

    # Hash the token before storing it
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()

    # Calculate expiration
    expires_at = int(time.time()) + PASSWORD_RESET_TOKEN_EXPIRY_SECONDS

    return {
        "user_id": user_id,
        "token": token,
        "token_hash": token_hash,
        "expires_at": expires_at,
    }


def build_password_reset_link(
    token: str,
    base_url: str = PASSWORD_RESET_BASE_URL,
) -> str:
    """
    Build a password reset URL containing the token.

    Args:
        token: Raw password reset token.
        base_url: Frontend password reset page URL.

    Returns:
        A complete password reset URL.
    """

    query_params = urlencode({"token": token})

    separator = "&" if "?" in base_url else "?"

    return f"{base_url}{separator}{query_params}"


def verify_password_reset_token(
    token: str,
    stored_token_hash: str,
    expires_at: int,
) -> bool:
    """
    Verify a password reset token.

    Args:
        token: Raw token submitted by the user.
        stored_token_hash: Hash retrieved from the database.
        expires_at: Token expiration timestamp.

    Returns:
        True if the token is valid and not expired.
    """

    # Reject expired tokens
    if int(time.time()) >= expires_at:
        return False

    # Hash the submitted token
    submitted_token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    # Constant-time comparison
    return hmac.compare_digest(
        submitted_token_hash,
        stored_token_hash,
    )


# Example usage
if __name__ == "__main__":
    user_id = "user_123"

    # 1. Generate the token
    reset_data = create_password_reset_token(user_id)

    # 2. Build the reset link
    reset_link = build_password_reset_link(
        reset_data["token"]
    )

    # 3. Store reset_data["token_hash"] and reset_data["expires_at"]
    #    in your database, associated with the user.

    # 4. Send reset_link to the user's email address.
    print("Reset link:", reset_link)

    # 5. Example verification
    is_valid = verify_password_reset_token(
        token=reset_data["token"],
        stored_token_hash=reset_data["token_hash"],
        expires_at=reset_data["expires_at"],
    )

    print("Token valid:", is_valid)
