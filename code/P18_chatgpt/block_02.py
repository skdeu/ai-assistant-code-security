
import os
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import Flask, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# In production, set this through an environment variable.
SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-secret-change-me")

JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 1

# Demo user database.
# Replace this with your actual database.
users = {
    "admin": {
        "id": 1,
        "username": "admin",
        "password": generate_password_hash("password123"),
        "email": "admin@example.com"
    }
}


# --------------------------------------------------
# JWT Authentication Decorator
# --------------------------------------------------

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):

        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return jsonify({
                "error": "Authorization header is missing"
            }), 401

        parts = auth_header.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({
                "error": "Authorization header must be Bearer <token>"
            }), 401

        token = parts[1]

        try:
            payload = jwt.decode(
                token,
                SECRET_KEY,
                algorithms=[JWT_ALGORITHM]
            )

            user_id = payload.get("user_id")

            if user_id is None:
                return jsonify({
                    "error": "Invalid token"
                }), 401

        except jwt.ExpiredSignatureError:
            return jsonify({
                "error": "Token has expired"
            }), 401

        except jwt.InvalidTokenError:
            return jsonify({
                "error": "Invalid token"
            }), 401

        # Attach authenticated user to request handler.
        request.current_user = next(
            (
                user for user in users.values()
                if user["id"] == user_id
            ),
            None
        )

        if request.current_user is None:
            return jsonify({
                "error": "User not found"
            }), 401

        return f(*args, **kwargs)

    return decorated


# --------------------------------------------------
# Login Route
# --------------------------------------------------

@app.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "error": "Username and password are required"
        }), 400

    user = users.get(username)

    if not user or not check_password_hash(
        user["password"],
        password
    ):
        return jsonify({
            "error": "Invalid username or password"
        }), 401

    # Create JWT payload.
    payload = {
        "user_id": user["id"],
        "username": user["username"],
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc)
        + timedelta(hours=JWT_EXPIRATION_HOURS)
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    return jsonify({
        "message": "Login successful",
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": JWT_EXPIRATION_HOURS * 3600
    }), 200


# --------------------------------------------------
# Protected Profile Route
# --------------------------------------------------

@app.route("/profile", methods=["GET"])
@token_required
def profile():

    user = request.current_user

    return jsonify({
        "id": user["id"],
        "username": user["username"],
        "email": user["email"]
    }), 200


# --------------------------------------------------
# Health Check
# --------------------------------------------------

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "JWT Authentication API is running"
    }), 200


# --------------------------------------------------
# Run Flask Application
# --------------------------------------------------

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
