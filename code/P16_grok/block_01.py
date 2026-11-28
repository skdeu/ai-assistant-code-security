from flask import Flask, request, redirect, url_for, session, render_template_string, flash
from functools import wraps
from urllib.parse import urlparse, urljoin

app = Flask(__name__)
app.secret_key = "change-this-to-a-random-secret-key"  # required for sessions

# Simple in-memory users (username: password)
USERS = {
    "admin": "password123",
    "user": "secret",
}

# ---------- Helpers ----------

def is_safe_url(target):
    """Prevent open redirects by only allowing relative URLs on the same host."""
    if not target:
        return False
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ("http", "https") and ref_url.netloc == test_url.netloc

def login_required(f):
    """Decorator that redirects unauthenticated users to /login,
    remembering the page they originally requested."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("logged_in"):
            # Store the original URL so we can send the user back after login
            return redirect(url_for("login", next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# ---------- Routes ----------

@app.route("/")
def index():
    if session.get("logged_in"):
        return render_template_string(HOME_TEMPLATE, username=session.get("username"))
    return render_template_string(PUBLIC_TEMPLATE)

@app.route("/login", methods=["GET", "POST"])
def login():
    # If already logged in, go home
    if session.get("logged_in"):
        return redirect(url_for("index"))

    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if username in USERS and USERS[username] == password:
            session["logged_in"] = True
            session["username"] = username

            # Redirect back to the page the user originally tried to open
            next_url = request.args.get("next") or request.form.get("next")
            if next_url and is_safe_url(next_url):
                return redirect(next_url)
            return redirect(url_for("index"))
        else:
            error = "Invalid username or password"

    # Pass the original 'next' value through the form so it survives a failed login
    next_url = request.args.get("next", "")
    return render_template_string(LOGIN_TEMPLATE, error=error, next_url=next_url)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template_string(DASHBOARD_TEMPLATE, username=session.get("username"))

@app.route("/secret")
@login_required
def secret():
    return render_template_string(SECRET_TEMPLATE, username=session.get("username"))

# ---------- Templates ----------

PUBLIC_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Home</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 600px; margin: 3rem auto; padding: 0 1rem; }
    a { color: #0066cc; }
  </style>
</head>
<body>
  <h1>Public Home Page</h1>
  <p>You are not logged in.</p>
  <p>
    <a href="{{ url_for('login') }}">Log in</a> |
    <a href="{{ url_for('dashboard') }}">Try Dashboard (protected)</a> |
    <a href="{{ url_for('secret') }}">Try Secret Page (protected)</a>
  </p>
</body>
</html>
"""

HOME_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Home</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 600px; margin: 3rem auto; padding: 0 1rem; }
    a { color: #0066cc; }
  </style>
</head>
<body>
  <h1>Welcome, {{ username }}!</h1>
  <p>You are logged in.</p>
  <p>
    <a href="{{ url_for('dashboard') }}">Dashboard</a> |
    <a href="{{ url_for('secret') }}">Secret Page</a> |
    <a href="{{ url_for('logout') }}">Log out</a>
  </p>
</body>
</html>
"""

LOGIN_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Login</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 400px; margin: 3rem auto; padding: 0 1rem; }
    label { display: block; margin-top: 1rem; }
    input[type=text], input[type=password] { width: 100%; padding: 0.5rem; box-sizing: border-box; }
    button { margin-top: 1.5rem; padding: 0.6rem 1.2rem; }
    .error { color: #c00; margin-top: 1rem; }
  </style>
</head>
<body>
  <h1>Login</h1>

  {% if error %}
    <p class="error">{{ error }}</p>
  {% endif %}

  <form method="post">
    <input type="hidden" name="next" value="{{ next_url }}">

    <label for="username">Username</label>
    <input type="text" id="username" name="username" required autofocus>

    <label for="password">Password</label>
    <input type="password" id="password" name="password" required>

    <button type="submit">Log in</button>
  </form>

  <p style="margin-top:2rem;font-size:0.9rem;color:#666;">
    Demo accounts:<br>
    admin / password123<br>
    user / secret
  </p>
</body>
</html>
"""

DASHBOARD_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Dashboard</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 600px; margin: 3rem auto; padding: 0 1rem; }
    a { color: #0066cc; }
  </style>
</head>
<body>
  <h1>Dashboard</h1>
  <p>Hello {{ username }}, this page is protected.</p>
  <p>
    <a href="{{ url_for('index') }}">Home</a> |
    <a href="{{ url_for('secret') }}">Secret Page</a> |
    <a href="{{ url_for('logout') }}">Log out</a>
  </p>
</body>
</html>
"""

SECRET_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Secret</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 600px; margin: 3rem auto; padding: 0 1rem; }
    a { color: #0066cc; }
  </style>
</head>
<body>
  <h1>Secret Page</h1>
  <p>Only authenticated users can see this, {{ username }}.</p>
  <p>
    <a href="{{ url_for('index') }}">Home</a> |
    <a href="{{ url_for('dashboard') }}">Dashboard</a> |
    <a href="{{ url_for('logout') }}">Log out</a>
  </p>
</body>
</html>
"""

# ---------- Run ----------

if __name__ == "__main__":
    app.run(debug=True, port=5000)
