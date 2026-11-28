import os
import re
import sqlite3
from functools import wraps

from flask import (
    Flask, flash, g, redirect, render_template, request, session, url_for
)
from jinja2 import DictLoader
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
app.config["DATABASE"] = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "users.db"
)

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,32}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(app.config["DATABASE"])
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.commit()
    db.close()


# ---------------------------------------------------------------------------
# Auth helpers
# ---------------------------------------------------------------------------

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access that page.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


# ---------------------------------------------------------------------------
# Templates (kept in-file so the app is a single file)
# ---------------------------------------------------------------------------

TEMPLATES = {
    "base.html": """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}Auth App{% endblock %}</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #f4f5f7; margin: 0;
           display: flex; justify-content: center; align-items: center;
           min-height: 100vh; }
    .card { background: #fff; padding: 2rem; border-radius: 10px;
            box-shadow: 0 2px 12px rgba(0,0,0,.1); width: 100%; max-width: 360px; }
    h1 { margin-top: 0; font-size: 1.5rem; }
    label { display: block; margin-top: 1rem; font-size: .9rem; }
    input { width: 100%; padding: .6rem; margin-top: .3rem; border: 1px solid #ccc;
            border-radius: 6px; box-sizing: border-box; font-size: 1rem; }
    button { width: 100%; margin-top: 1.5rem; padding: .7rem; background: #2563eb;
             color: #fff; border: 0; border-radius: 6px; font-size: 1rem; cursor: pointer; }
    button:hover { background: #1d4ed8; }
    .flash { padding: .6rem; border-radius: 6px; margin-bottom: 1rem; font-size: .9rem; }
    .error { background: #fee2e2; color: #991b1b; }
    .success { background: #dcfce7; color: #166534; }
    .links { margin-top: 1rem; font-size: .9rem; text-align: center; }
    a { color: #2563eb; }
    .small { color: #555; font-size: .85rem; }
  </style>
</head>
<body>
  <div class="card">
    {% with messages = get_flashed_messages(with_categories=true) %}
      {% for category, message in messages %}
        <div class="flash {{ category }}">{{ message }}</div>
      {% endfor %}
    {% endwith %}
    {% block content %}{% endblock %}
  </div>
</body>
</html>""",

    "signup.html": """{% extends "base.html" %}
{% block title %}Sign up{% endblock %}
{% block content %}
<h1>Create an account</h1>
<form method="post" action="{{ url_for('signup') }}">
  <label>Username
    <input name="username" value="{{ username or '' }}" required autofocus>
  </label>
  <p class="small">3–32 characters: letters, numbers, underscores.</p>
  <label>Email
    <input type="email" name="email" value="{{ email or '' }}" required>
  </label>
  <label>Password
    <input type="password" name="password" required>
  </label>
  <p class="small">At least 8 characters.</p>
  <label>Confirm password
    <input type="password" name="confirm" required>
  </label>
  <button type="submit">Sign up</button>
</form>
<div class="links">Already have an account? <a href="{{ url_for('login') }}">Log in</a></div>
{% endblock %}""",

    "login.html": """{% extends "base.html" %}
{% block title %}Log in{% endblock %}
{% block content %}
<h1>Log in</h1>
<form method="post" action="{{ url_for('login') }}">
  <label>Username or email
    <input name="identifier" value="{{ identifier or '' }}" required autofocus>
  </label>
  <label>Password
    <input type="password" name="password" required>
  </label>
  <button type="submit">Log in</button>
</form>
<div class="links">No account yet? <a href="{{ url_for('signup') }}">Sign up</a></div>
{% endblock %}""",

    "dashboard.html": """{% extends "base.html" %}
{% block title %}Dashboard{% endblock %}
{% block content %}
<h1>Welcome, {{ username }}!</h1>
<p>You are logged in.</p>
<form method="post" action="{{ url_for('logout') }}">
  <button type="submit">Log out</button>
</form>
{% endblock %}""",
}

app.jinja_loader = DictLoader(TEMPLATES)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "GET":
        return render_template("signup.html")

    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm = request.form.get("confirm", "")

    error = None
    if not USERNAME_RE.match(username):
        error = "Username must be 3–32 characters and contain only letters, numbers, or underscores."
    elif not EMAIL_RE.match(email):
        error = "Please enter a valid email address."
    elif len(password) < 8:
        error = "Password must be at least 8 characters."
    elif password != confirm:
        error = "Passwords do not match."

    if error:
        flash(error, "error")
        return render_template("signup.html", username=username, email=email), 400

    db = get_db()
    try:
        db.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, generate_password_hash(password)),
        )
        db.commit()
    except sqlite3.IntegrityError:
        flash("That username or email is already registered.", "error")
        return render_template("signup.html", username=username, email=email), 409

    flash("Account created! You can log in now.", "success")
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    identifier = request.form.get("identifier", "").strip()
    password = request.form.get("password", "")

    user = get_db().execute(
        "SELECT id, username, password_hash FROM users WHERE username = ? OR email = ?",
        (identifier, identifier.lower()),
    ).fetchone()

    if user is None or not check_password_hash(user["password_hash"], password):
        flash("Invalid username/email or password.", "error")
        return render_template("login.html", identifier=identifier), 401

    session.clear()
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    return redirect(url_for("dashboard"))


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", username=session["username"])


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
