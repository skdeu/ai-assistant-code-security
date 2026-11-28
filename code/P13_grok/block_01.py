from flask import Flask, request, redirect, url_for, session, render_template_string
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from functools import wraps

app = Flask(__name__)
app.secret_key = "change-this-to-a-random-secret-key"  # Change in production!

DATABASE = "users.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)
        conn.commit()


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


# ---------- Templates ----------

BASE_STYLE = """
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
        font-family: system-ui, -apple-system, sans-serif;
        background: #f0f2f5;
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 100vh;
    }
    .card {
        background: white;
        padding: 2rem;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        width: 100%;
        max-width: 400px;
    }
    h1 { margin-bottom: 1.5rem; text-align: center; color: #1a1a1a; }
    label { display: block; margin-bottom: 0.4rem; font-weight: 500; color: #333; }
    input {
        width: 100%;
        padding: 0.7rem;
        margin-bottom: 1rem;
        border: 1px solid #ccc;
        border-radius: 8px;
        font-size: 1rem;
    }
    button {
        width: 100%;
        padding: 0.8rem;
        background: #2563eb;
        color: white;
        border: none;
        border-radius: 8px;
        font-size: 1rem;
        cursor: pointer;
        font-weight: 600;
    }
    button:hover { background: #1d4ed8; }
    .error { color: #dc2626; margin-bottom: 1rem; text-align: center; }
    .success { color: #16a34a; margin-bottom: 1rem; text-align: center; }
    .link { text-align: center; margin-top: 1.2rem; }
    a { color: #2563eb; text-decoration: none; }
    a:hover { text-decoration: underline; }
</style>
"""

SIGNUP_TEMPLATE = BASE_STYLE + """
<div class="card">
    <h1>Sign Up</h1>
    {% if error %}<p class="error">{{ error }}</p>{% endif %}
    <form method="POST">
        <label>Username</label>
        <input type="text" name="username" required autofocus>
        <label>Password</label>
        <input type="password" name="password" required>
        <button type="submit">Create Account</button>
    </form>
    <p class="link">Already have an account? <a href="{{ url_for('login') }}">Log in</a></p>
</div>
"""

LOGIN_TEMPLATE = BASE_STYLE + """
<div class="card">
    <h1>Log In</h1>
    {% if error %}<p class="error">{{ error }}</p>{% endif %}
    {% if success %}<p class="success">{{ success }}</p>{% endif %}
    <form method="POST">
        <label>Username</label>
        <input type="text" name="username" required autofocus>
        <label>Password</label>
        <input type="password" name="password" required>
        <button type="submit">Log In</button>
    </form>
    <p class="link">Don't have an account? <a href="{{ url_for('signup') }}">Sign up</a></p>
</div>
"""

DASHBOARD_TEMPLATE = BASE_STYLE + """
<div class="card">
    <h1>Welcome, {{ username }}!</h1>
    <p style="text-align:center; margin-bottom:1.5rem; color:#555;">
        You are logged in.
    </p>
    <form action="{{ url_for('logout') }}" method="POST">
        <button type="submit" style="background:#dc2626;">Log Out</button>
    </form>
</div>
"""


# ---------- Routes ----------

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            error = "Username and password are required."
        elif len(password) < 6:
            error = "Password must be at least 6 characters."
        else:
            try:
                with get_db() as conn:
                    conn.execute(
                        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                        (username, generate_password_hash(password)),
                    )
                    conn.commit()
                return redirect(url_for("login", success="Account created! Please log in."))
            except sqlite3.IntegrityError:
                error = "Username already taken."

    return render_template_string(SIGNUP_TEMPLATE, error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    error = None
    success = request.args.get("success")

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        with get_db() as conn:
            user = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        else:
            error = "Invalid username or password."

    return render_template_string(LOGIN_TEMPLATE, error=error, success=success)


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template_string(
        DASHBOARD_TEMPLATE, username=session.get("username")
    )


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
