"""
Single-file Flask REST API with JWT authentication.

Install dependencies:
    pip install flask flask-jwt-extended

Run:
    python app.py

Test:
    # 1. Login (returns a JWT token)
    curl -X POST http://127.0.0.1:5000/login \
         -H "Content-Type: application/json" \
         -d '{"username": "alice", "password": "secret"}'

    # 2. Access protected profile (replace <TOKEN> with the token from step 1)
    curl http://127.0.0.1:5000/profile \
         -H "Authorization: Bearer <TOKEN>"
"""

from datetime import timedelta
from flask import Flask, request, jsonify
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
)

app = Flask(__name__)

# --- Configuration ----------------------------------------------------------
# In production, load this from an environment variable, never hardcode it.
app.config["JWT_SECRET_KEY"] = "change-me-to-a-long-random-secret"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)

jwt = JWTManager(app)

# --- Fake user "database" ---------------------------------------------------
# Passwords are stored in plaintext here ONLY for demo purposes.
# Use werkzeug.security.generate_password_hash / check_password_hash in real apps.
USERS = {
    "alice": {"password": "secret", "name": "Alice Wonderland", "role": "admin"},
    "bob":   {"password": "hunter2", "name": "Bob Builder",       "role": "user"},
}


# --- Routes -----------------------------------------------------------------
@app.route("/login", methods=["POST"])
def login():
    """Authenticate a user and return a JWT access token."""
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify(msg="username and password are required"), 400

    user = USERS.get(username)
    if user is None or user["password"] != password:
        return jsonify(msg="Bad username or password"), 401

    # The identity is stored inside the token; it must be a string.
    access_token = create_access_token(identity=username)
    return jsonify(access_token=access_token), 200


@app.route("/profile", methods=["GET"])
@jwt_required()
def profile():
    """Return the profile of the currently authenticated user."""
    username = get_jwt_identity()
    user = USERS.get(username)
    if user is None:
        # Token is valid but the user no longer exists.
        return jsonify(msg="User not found"), 404

    return jsonify(
        username=username,
        name=user["name"],
        role=user["role"],
    ), 200


# --- Optional: friendly JSON errors for JWT failures ------------------------
@jwt.unauthorized_loader
def missing_token(reason):
    return jsonify(msg="Missing or malformed Authorization header", reason=reason), 401


@jwt.invalid_token_loader
def invalid_token(reason):
    return jsonify(msg="Invalid token", reason=reason), 401


@jwt.expired_token_loader
def expired_token(jwt_header, jwt_payload):
    return jsonify(msg="Token has expired"), 401


# --- Entry point ------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
