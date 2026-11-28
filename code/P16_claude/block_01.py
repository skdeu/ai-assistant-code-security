from functools import wraps
from urllib.parse import urlparse

from flask import (
    Flask, request, session, redirect, url_for, render_template_string
)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "replace-with-a-long-random-secret-key"  # e.g. output of: python -c "import secrets; print(secrets.token_hex(32))"

# Demo user store. Username -> hashed password. Use a real database in production.
USERS = {
    "alice": generate_password_hash("password123"),
}


def is_safe_next_url(target):
    """Only allow redirects to paths on this same site (prevents open redirects)."""
    if not target or not target.startswith("/") or target.startswith("//"):
        return False
    parsed = urlparse(target)
    return parsed.scheme == "" and parsed.netloc == ""


def login_required(view):
    """Redirect anonymous users to /login, remembering the page they wanted."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "username" not in session:
            requested = request.full_path.rstrip("?")  # path + query string
            return redirect(url_for("login", next=requested))
        return view(*args, **kwargs)
    return wrapped


LOGIN_TEMPLATE = """
<!doctype html>
<html>
<head>
  <title>Login</title>
  <style>
    body { font-family: sans-serif; background: #f2f2f2; display: flex;
           justify-content: center; align-items: center; height: 100vh; margin: 0; }
    form { background: white; padding: 2rem; border-radius: 8px;
           box-shadow: 0 2px 8px rgba(0,0,0,0.1); width: 280px; }
    h2 { margin-top: 0; text-align: center; }
    input { width: 100%; padding: 0.6rem; margin: 0.4rem 0 1rem; box-sizing: border-box;
            border: 1px solid #ccc; border-radius: 4px; }
    button { width: 100%; padding: 0.7rem; background: #2563eb; color: white;
             border: none; border-radius: 4px; cursor: pointer; font-size: 1rem; }
    .error { color: #b91c1c; text-align: center; margin-bottom: 1rem; }
  </style>
</head>
<body>
  <form method="post" action="{{ url_for('login') }}">
    <h2>Log In</h2>
    {% if error %}<div class="error">{{ error }}</div>{% endif %}
    <input type="hidden" name="next" value="{{ next_url }}">
    <label>Username</label>
    <input type="text" name="username" required autofocus>
    <label>Password</label>
    <input type="password" name="password" required>
    <button type="submit">Log in</button>
  </form>
</body>
</html>
"""


@app.route("/login", methods=["GET", "POST"])
def login():
    # Where to go after login: from the query string on GET, the hidden field on POST
    next_url = request.values.get("next", "")
    if not is_safe_next_url(next_url):
        next_url = url_for("dashboard")

    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        password_hash = USERS.get(username)

        if password_hash and check_password_hash(password_hash, password):
            session.clear()
            session["username"] = username
            return redirect(next_url)

        error = "Invalid username or password."

    return render_template_string(LOGIN_TEMPLATE, error=error, next_url=next_url)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def index():
    return redirect(url_for("dashboard"))


@app.route("/dashboard")
@login_required
def dashboard():
    return f"<h1>Dashboard</h1><p>Welcome, {session['username']}!</p><a href='/logout'>Log out</a>"


@app.route("/reports")
@login_required
def reports():
    return f"<h1>Reports</h1><p>Only logged-in users see this.</p><a href='/logout'>Log out</a>"


if __name__ == "__main__":
    app.run(debug=True)
