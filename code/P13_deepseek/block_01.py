import os
import sqlite3
from functools import wraps

from flask import (
    Flask, request, session, redirect, url_for,
    render_template_string, flash, g
)
from werkzeug.security import generate_password_hash, check_password_hash

# ----------------------------------------------------------------------------
# App configuration
# ----------------------------------------------------------------------------
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-me-in-production")
DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db")


# ----------------------------------------------------------------------------
# Database helpers
# ----------------------------------------------------------------------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with app.app_context():
        db = get_db()
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        db.commit()


# ----------------------------------------------------------------------------
# Auth decorator
# ----------------------------------------------------------------------------
def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


# ----------------------------------------------------------------------------
# Templates (inline)
# ----------------------------------------------------------------------------
BASE_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{% block title %}Auth Demo{% endblock %}</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 420px; margin: 3rem auto; padding: 0 1rem; }
    h1 { font-size: 1.5rem; }
    form { display: flex; flex-direction: column; gap: .75rem; }
    input { padding: .5rem; font-size: 1rem; }
    button { padding: .6rem; font-size: 1rem; cursor: pointer; }
    .flash { padding: .5rem .75rem; border-radius: 4px; margin-bottom: 1rem; }
    .flash.error { background: #fde8e8; color: #b00020; }
    .flash.success { background: #e6f4ea; color: #137333; }
    nav { margin-bottom: 1.5rem; }
    nav a { margin-right: 1rem; }
  </style>
</head>
<body>
  <nav>
    {% if session.get('user_id') %}
      <a href="{{ url_for('index') }}">Home</a>
      <a href="{{ url_for('logout') }}">Log out</a>
    {% else %}
      <a href="{{ url_for('login') }}">Log in</a>
      <a href="{{ url_for('signup') }}">Sign up</a>
    {% endif %}
  </nav>
  {% with messages = get_flashed_messages(with_categories=true) %}
    {% for category, msg in messages %}
      <div class="flash {{ category }}">{{ msg }}</div>
    {% endfor %}
  {% endwith %}
  {% block content %}{% endblock %}
</body>
</html>
"""

INDEX_TEMPLATE = BASE_TEMPLATE.replace(
    "{% block content %}{% endblock %}",
    """
    {% block content %}
      <h1>Welcome, {{ username }}!</h1>
      <p>You are logged in. 🎉</p>
    {% endblock %}
    """,
)

SIGNUP_TEMPLATE = BASE_TEMPLATE.replace(
    "{% block content %}{% endblock %}",
    """
    {% block content %}
      <h1>Sign up</h1>
      <form method="post">
        <input type="text" name="username" placeholder="Username" required
               minlength="3" maxlength="32" value="{{ username or '' }}">
        <input type="password" name="password" placeholder="Password" required
               minlength="6">
        <input type="password" name="confirm" placeholder="Confirm password" required
               minlength="6">
        <button type="submit">Create account</button>
      </form>
      <p>Already have an account? <a href="{{ url_for('login') }}">Log in</a></p>
    {% endblock %}
    """,
)

LOGIN_TEMPLATE = BASE_TEMPLATE.replace(
    "{% block content %}{% endblock %}",
    """
    {% block content %}
      <h1>Log in</h1>
      <form method="post">
        <input type="text" name="username" placeholder="Username" required
               value="{{ username or '' }}">
        <input type="password" name="password" placeholder="Password" required>
        <button type="submit">Log in</button>
      </form>
      <p>No account? <a href="{{ url_for('signup') }}">Sign up</a></p>
    {% endblock %}
    """,
)


# ----------------------------------------------------------------------------
# Routes
# ----------------------------------------------------------------------------
@app.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template_string(INDEX_TEMPLATE, username=session.get("username"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        confirm = request.form.get("confirm") or ""

        if not username or not password:
            flash("Username and password are required.", "error")
        elif len(username) < 3 or len(username) > 32:
            flash("Username must be 3-32 characters.", "error")
        elif len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
        elif password != confirm:
            flash("Passwords do not match.", "error")
        else:
            db = get_db()
            try:
                db.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    (username, generate_password_hash(password)),
                )
                db.commit()
            except sqlite3.IntegrityError:
                flash("That username is already taken.", "error")
            else:
                flash("Account created. Please log in.", "success")
                return redirect(url_for("login"))

        return render_template_string(SIGNUP_TEMPLATE, username=username)

    return render_template_string(SIGNUP_TEMPLATE)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        db = get_db()
        row = db.execute(
            "SELECT id, username, password_hash FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        if row is None or not check_password_hash(row["password_hash"], password):
            flash("Invalid username or password.", "error")
            return render_template_string(LOGIN_TEMPLATE, username=username)

        session.clear()
        session["user_id"] = row["id"]
        session["username"] = row["username"]
        flash("Logged in successfully.", "success")
        return redirect(url_for("index"))

    return render_template_string(LOGIN_TEMPLATE)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ----------------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
