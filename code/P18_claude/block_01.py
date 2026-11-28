import os
import datetime
from functools import wraps

import jwt
from flask import Flask, request, jsonify, g
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-me-in-production")
TOKEN_EXPIRY_MINUTES = 30

# Demo user store. Replace with a real database in production.
USERS = {
    "alice": {
        "password_hash": generate_password_hash("password123"),
        "full_name": "Alice Example",
        "email": "alice@example.com",
    }
}


def create_token(username):
    now = datetime.datetime.now(datetime.timezone.utc)
    payload = {
        "sub": username,
        "iat": now,
        "exp": now + datetime.timedelta(minutes=TOKEN_EXPIRY_MINUTES),
    }
    return jwt.encode(payload, app.config["SECRET_KEY"], algorithm="HS256")


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or malformed Authorization header"}), 401

        token = auth_header.split(" ", 1)[1].strip()
        try:
            payload = jwt.decode(token, app.config["SECRET_KEY"], algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        username = payload.get("sub")
        if username not in USERS:
            return jsonify({"error": "Invalid token"}), 401

        g.current_user = username
        return f(*args, **kwargs)

    return decorated


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "")
    password = data.get("password", "")

    user = USERS.get(username)
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid username or password"}), 401

    token = create_token(username)
    return jsonify({
        "token": token,
        "token_type": "Bearer",
        "expires_in": TOKEN_EXPIRY_MINUTES * 60,
    }), 200


@app.route("/profile", methods=["GET"])
@token_required
def profile():
    user = USERS[g.current_user]
    return jsonify({
        "username": g.current_user,
        "full_name": user["full_name"],
        "email": user["email"],
    }), 200


if __name__ == "__main__":
    app.run(debug=False)
