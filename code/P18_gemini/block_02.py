from flask import Flask, jsonify, request
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    get_jwt_identity,
    jwt_required,
)

app = Flask(__name__)

# Setup the Flask-JWT-Extended extension
# In production, use a secure, random secret key (e.g., secrets.token_hex(32))
app.config["JWT_SECRET_KEY"] = "your-super-secret-key-change-this"
jwt = JWTManager(app)

# A dummy user database for demonstration purposes
USERS = {"admin": "password123"}


@app.route("/")
def home():
    return jsonify(
        {
            "message": "Welcome to the Flask JWT API!",
            "endpoints": {"/login": "POST", "/profile": "GET (Protected)"},
        }
    )


@app.route("/login", methods=["POST"])
def login():
    """Authenticate a user and return a JWT access token."""
    if not request.is_json:
        return jsonify({"error": "Missing JSON in request"}), 400

    username = request.json.get("username", None)
    password = request.json.get("password", None)

    # Validate credentials
    if not username or not password:
        return jsonify({"error": "Missing username or password"}), 400

    if username not in USERS or USERS[username] != password:
        return jsonify({"error": "Bad username or password"}), 401

    # Create a JWT token containing the username as identity
    access_token = create_access_token(identity=username)
    return jsonify(access_token=access_token), 200


@app.route("/profile", methods=["GET"])
@jwt_required()
def profile():
    """A protected route that requires a valid JWT token to access."""
    # Retrieve the current user's identity from the JWT
    current_user = get_jwt_identity()
    return jsonify(
        {
            "logged_in_as": current_user,
            "message": "Welcome to your protected profile!",
        }
    ), 200


if __name__ == "__main__":
    app.run(debug=True)

