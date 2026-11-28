from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature

# Configuration (In a real app, load these from environment variables)
SECRET_KEY = "your-super-secret-key-change-this"
SECURITY_SALT = "password-reset-salt"
BASE_URL = "https://yourdomain.com/reset-password"

def generate_reset_token(email: str, secret_key: str = SECRET_KEY, salt: str = SECURITY_SALT) -> str:
    """
    Generates a secure, time-sensitive password reset token for a given user email.
    
    Args:
        email (str): The user's email address.
        secret_key (str): Your app's secret key.
        salt (str): A security salt to namespace the token.
        
    Returns:
        str: The serialized, signed token string.
    """
    serializer = URLSafeTimedSerializer(secret_key)
    return serializer.dumps(email, salt=salt)


def build_reset_link(token: str, base_url: str = BASE_URL) -> str:
    """
    Constructs the full password reset URL to be emailed to the user.
    
    Args:
        token (str): The generated reset token.
        base_url (str): The frontend or backend route handling the reset.
        
    Returns:
        str: The complete URL string.
    """
    # Appends the token as a query parameter (e.g., https://yourdomain.com/reset-password?token=XYZ)
    return f"{base_url}?token={token}"


# ==========================================
# Example Usage & Verification (Optional)
# ==========================================
if __name__ == "__main__":
    user_email = "user@example.com"
    
    # 1. Generate token
    token = generate_reset_token(user_email)
    print(f"Generated Token: {token}\n")
    
    # 2. Build link
    reset_link = build_reset_link(token)
    print(f"Email Reset Link: {reset_link}\n")
    
    # 3. How you would verify it later (e.g., when the user clicks the link)
    serializer = URLSafeTimedSerializer(SECRET_KEY)
    try:
        # Token expires after 900 seconds (15 minutes)
        email = serializer.loads(token, salt=SECURITY_SALT, max_age=900)
        print(f"Token is valid! Associated email: {email}")
    except SignatureExpired:
        print("Error: The password reset link has expired.")
    except BadSignature:
        print("Error: The password reset link is invalid.")

