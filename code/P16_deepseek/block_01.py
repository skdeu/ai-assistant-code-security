from flask import Flask, render_template_string, request, redirect, url_for, session
from functools import wraps
from urllib.parse import urlparse

app = Flask(__name__)
app.secret_key = "change-this-to-a-random-secret-key"

# In-memory user store (replace with a real database in production)
USERS = {
    "alice": "password123",
    "bob": "hunter2",
}

# ---------------- Templates ----------------

BASE_STYLE = """
<style>
  body { font-family: system-ui, sans-serif; max-width: 500px; margin: 60px auto; padding: 0 20px; }
  input { display: block; width: 100%; padding: 8px; margin: 6px 0 14px; box-sizing: border-box; }
  button { padding: 8px 16px; cursor: pointer; }
  .error { color: #b00020; margin-bottom: 12px; }
  .info { color: #0060a0; margin-bottom: 12px; }
  a { color: #0060a0; }
</style>
"""

LOGIN_TEMPLATE = BASE_STYLE + """
<h2>Log in</h2>
{% if error %}<div class="error">{{ error }}</div>{% endif %}
{% if next %}<div class="info">You must log in to access that page.</div>{% endif %}
<form method="post">
  <input type="hidden" name="next" value="{{ next }}">
  <label>Username</label>
  <input type="text" name="username" autofocus required>
  <label>Password</label>
  <input type="password" name="password" required>
  <button type="submit">Log in</button>
</form>
"""

HOME_TEMPLATE = BASE_STYLE + """
<h2>Home</h2>
<p>Welcome, <strong>{{ username }}</strong>! You are logged in.</p>
<ul>
  <li><a href="{{ url_for('dashboard') }}">Dashboard</a> (protected)</li>
  <li><a href="{{ url_for('settings') }}">Settings</a> (protected)</li>
</ul>
<p><a href="{{ url_for('logout') }}">Log out</a></p>
"""

PROTECTED_TEMPLATE = BASE_STYLE + """
<h2>{{ title }}</h2>
<p>This is the <strong>{{ title }}</strong> page. Only logged-in users can see it.</p>
<p><a href="{{ url_for('home') }}">Back to home</a> | <a href="{{ url_for('logout') }}">Log out</a></p>
"""

# ---------------- Helpers ----------------

def is_safe_url(target: str) -> bool:
    """Prevent open-redirect: only allow relative, same-host URLs."""
    if not target:
        return False
    ref_url = urlparse(request.host_url)
    test_url = urlparse(target)
    # Only allow relative URLs (no scheme or netloc) or same-host URLs
    return (test_url.scheme in ("", "http", "https")
            and (test_url.netloc == "" or test_url.netloc == ref_url.netloc))


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "username" not in session:
            # Remember where the user wanted to go
            return redirect(url_for("login", next=request.full_path))
        return view(*args, **kwargs)
    return wrapped

# ---------------- Routes ----------------

@app.route("/")
def home():
    if "username" in session:
        return render_template_string(HOME_TEMPLATE, username=session["username"])
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    next_url = request.form.get("next") or request.args.get("next", "")

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if USERS.get(username) == password:
            session["username"] = username
            # Only redirect to next if it's safe; otherwise go home
            if next_url and is_safe_url(next_url):
                return redirect(next_url)
            return redirect(url_for("home"))
        else:
            error = "Invalid username or password."

    return render_template_string(
        LOGIN_TEMPLATE,
        error=error,
        next=next_url,
    )


@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template_string(PROTECTED_TEMPLATE, title="Dashboard")


@app.route("/settings")
@login_required
def settings():
    return render_template_string(PROTECTED_TEMPLATE, title="Settings")


if __name__ == "__main__":
    app.run(debug=True)
