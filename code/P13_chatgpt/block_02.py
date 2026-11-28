
from flask import Flask, request, redirect, url_for, session, render_template_string
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)

# Replace this with a strong, random secret key in production
app.config["SECRET_KEY"] = "change-this-to-a-secure-random-secret"

DATABASE = "users.db"


# ---------------- DATABASE ----------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


# ---------------- AUTH DECORATOR ----------------

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated_function


# ---------------- HTML TEMPLATES ----------------

BASE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f4f6f9;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
        }

        .container {
            width: 100%;
            max-width: 400px;
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 5px 25px rgba(0, 0, 0, 0.08);
        }

        h2 {
            text-align: center;
            margin-bottom: 25px;
            color: #222;
        }

        input {
            width: 100%;
            padding: 12px;
            margin-bottom: 15px;
            border: 1px solid #ddd;
            border-radius: 6px;
            font-size: 15px;
        }

        button {
            width: 100%;
            padding: 12px;
            background: #2563eb;
            color: white;
            border: none;
            border-radius: 6px;
            font-size: 16px;
            cursor: pointer;
        }

        button:hover {
            background: #1d4ed8;
        }

        .message {
            text-align: center;
            margin-bottom: 15px;
            color: #dc2626;
        }

        .success {
            color: #16a34a;
        }

        p {
            text-align: center;
            margin-top: 20px;
        }

        a {
            color: #2563eb;
            text-decoration: none;
        }
    </style>
</head>
<body>
    <div class="container">
        {{ content | safe }}
    </div>
</body>
</html>
"""


# ---------------- SIGN UP ----------------

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or not password:
            return render_template_string(
                BASE_HTML,
                title="Sign Up",
                content="""
                    <h2>Sign Up</h2>
                    <div class="message">All fields are required.</div>
                    <a href="/signup">Try again</a>
                """
            )

        if len(password) < 8:
            return render_template_string(
                BASE_HTML,
                title="Sign Up",
                content="""
                    <h2>Sign Up</h2>
                    <div class="message">
                        Password must be at least 8 characters.
                    </div>
                    <a href="/signup">Try again</a>
                """
            )

        hashed_password = generate_password_hash(password)

        try:
            with get_db() as conn:
                conn.execute(
                    """
                    INSERT INTO users (username, email, password)
                    VALUES (?, ?, ?)
                    """,
                    (username, email, hashed_password)
                )

            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            return render_template_string(
                BASE_HTML,
                title="Sign Up",
                content="""
                    <h2>Sign Up</h2>
                    <div class="message">
                        Username or email already exists.
                    </div>
                    <a href="/signup">Try again</a>
                """
            )

    content = """
        <h2>Create Account</h2>

        <form method="POST">
            <input
                type="text"
                name="username"
                placeholder="Username"
                required
                autocomplete="username"
            >

            <input
                type="email"
                name="email"
                placeholder="Email"
                required
                autocomplete="email"
            >

            <input
                type="password"
                name="password"
                placeholder="Password (min. 8 characters)"
                minlength="8"
                required
                autocomplete="new-password"
            >

            <button type="submit">Sign Up</button>
        </form>

        <p>
            Already have an account?
            <a href="/login">Login</a>
        </p>
    """

    return render_template_string(
        BASE_HTML,
        title="Sign Up",
        content=content
    )


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        with get_db() as conn:
            user = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()

        if user and check_password_hash(user["password"], password):

            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]

            return redirect(url_for("dashboard"))

        return render_template_string(
            BASE_HTML,
            title="Login",
            content="""
                <h2>Login</h2>
                <div class="message">
                    Invalid email or password.
                </div>
                <a href="/login">Try again</a>
            """
        )

    content = """
        <h2>Welcome Back</h2>

        <form method="POST">
            <input
                type="email"
                name="email"
                placeholder="Email"
                required
                autocomplete="email"
            >

            <input
                type="password"
                name="password"
                placeholder="Password"
                required
                autocomplete="current-password"
            >

            <button type="submit">Login</button>
        </form>

        <p>
            Don't have an account?
            <a href="/signup">Sign Up</a>
        </p>
    """

    return render_template_string(
        BASE_HTML,
        title="Login",
        content=content
    )


# ---------------- DASHBOARD ----------------

@app.route("/")
@login_required
def dashboard():

    content = f"""
        <h2>Dashboard</h2>

        <div class="message success">
            Welcome, {session["username"]}!
        </div>

        <p>You are successfully logged in.</p>

        <form action="/logout" method="POST">
            <button type="submit">Logout</button>
        </form>
    """

    return render_template_string(
        BASE_HTML,
        title="Dashboard",
        content=content
    )


# ---------------- LOGOUT ----------------

@app.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return redirect(url_for("login"))


# ---------------- RUN APP ----------------

if __name__ == "__main__":
    init_db()

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
