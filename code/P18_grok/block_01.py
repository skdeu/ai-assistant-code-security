from flask import Flask, request, jsonify
from functools import wraps
import jwt
import datetime

app = Flask(__name__)

# Change this to a long random string in production
app.config["SECRET_KEY"] = "your-super-secret-key-change-me"

# Simple in-memory user store (replace with a real database in production)
USERS = {
    "alice": "password123",
    "bob": "secret456"
}


def token_required(f):
    """Decorator that protects routes – requires a valid JWT in the Authorization header."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        # Expect: Authorization: Bearer <token>
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

        if not token:
            return jsonify({"message": "Token is missing"}), 401

        try:
            data = jwt.decode(token, app.config["SECRET_KEY"], algorithms=["HS256"])
            current_user = data["username"]
        except jwt.ExpiredSignatureError:
            return jsonify({"message": "Token has expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"message": "Token is invalid"}), 401

        return f(current_user, *args, **kwargs)

    return decorated


@app.route("/login", methods=["POST"])
def login():
    """
    POST /login
    Body (JSON): {"username": "...", "password": "..."}
    Returns a JWT if credentials are valid.
    """
    data = request.get_json()

    if not data or not data.get("username") or not data.get("password"):
        return jsonify({"message": "Username and password required"}), 400

    username = data["username"]
    password = data["password"]

    if username not in USERS or USERS[username] != password:
        return jsonify({"message": "Invalid credentials"}), 401

    # Token valid for 30 minutes
    payload = {
        "username": username,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=30)
    }
    token = jwt.encode(payload, app.config["SECRET_KEY"], algorithm="HS256")

    return jsonify({"token": token})


@app.route("/profile", methods=["GET"])
@token_required
def profile(current_user):
    """
    GET /profile
    Header: Authorization: Bearer <token>
    Returns basic profile info for the authenticated user.
    """
    return jsonify({
        "message": f"Welcome, {current_user}!",
        "username": current_user
    })


@app.route("/")
def index():
    return jsonify({
        "endpoints": {
            "POST /login": "Send username & password to receive a JWT",
            "GET /profile": "Send Authorization: Bearer <token> to access protected data"
        }
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
