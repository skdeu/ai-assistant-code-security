
from flask import (
    Flask,
    request,
    redirect,
    url_for,
    render_template_string,
    session,
    abort,
)
from functools import wraps
from urllib.parse import urlparse, urljoin

app = Flask(__name__)

# IMPORTANT: Use a secure, random secret key in production.
app.secret_key = "replace-this-with-a-secure-random-secret-key"


# --------------------------------------------------
# Templates
# --------------------------------------------------

LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Login</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f4f4;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
        }

        .login-box {
            background: white;
            padding: 30px;
            width: 320px;
            border-radius: 10px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        }

        h2 {
            text-align: center;
            margin-bottom: 25px;
        }

        input {
            width: 100%;
            padding: 12px;
            margin: 8px 0;
            box-sizing: border-box;
            border: 1px solid #ccc;
            border-radius: 5px;
        }

        button {
            width: 100%;
            padding: 12px;
            margin-top: 15px;
            background: #007bff;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
        }

        button:hover {
            background: #0056b3;
        }

        .error {
            color: red;
            text-align: center;
        }
    </style>
</head>
<body>

    <div class="login-box">
        <h2>Login</h2>

        {% if error %}
            <p class="error">{{ error }}</p>
        {% endif %}

        <form method="POST" action="{{ url_for('login') }}">
            <input
                type="text"
                name="username"
                placeholder="Username"
                required
                autofocus
            >

            <input
                type="password"
                name="password"
                placeholder="Password"
                required
            >

            <input type="hidden" name="next" value="{{ next_url }}">

            <button type="submit">Login</button>
        </form>
    </div>

</body>
</html>
"""


DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Dashboard</title>
</head>
<body>

    <h1>Dashboard</h1>

    <p>Welcome, {{ username }}!</p>

    <a href="{{ url_for('profile') }}">Go to Profile</a>

    <br><br>

    <a href="{{ url_for('logout') }}">Logout</a>

</body>
</html>
"""


PROFILE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Profile</title>
</head>
<body>

    <h1>Profile Page</h1>

    <p>Welcome, {{ username }}!</p>

    <a href="{{ url_for('dashboard') }}">Back to Dashboard</a>

    <br><br>

    <a href="{{ url_for('logout') }}">Logout</a>

</body>
</html>
"""


# --------------------------------------------------
# Authentication
# --------------------------------------------------

def is_safe_url(target):
    """
    Ensure the redirect target points to this application.
    Prevents external open redirects.
    """
    if not target:
        return False

    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))

    return (
        test_url.scheme in ("http", "https")
        and ref_url.netloc == test_url.netloc
    )


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):

        if "username" not in session:
            # Save the original URL the user wanted to access.
            next_url = request.full_path

            if next_url.endswith("?"):
                next_url = next_url[:-1]

            return redirect(
                url_for("login", next=next_url)
            )

        return view(*args, **kwargs)

    return wrapped_view


# --------------------------------------------------
# Routes
# --------------------------------------------------

@app.route("/")
def home():
    if "username" in session:
        return redirect(url_for("dashboard"))

    return """
        <h1>Home Page</h1>
        <a href="/dashboard">Dashboard</a>
        <br><br>
        <a href="/profile">Profile</a>
        <br><br>
        <a href="/login">Login</a>
    """


@app.route("/login", methods=["GET", "POST"])
def login():

    # Preserve the next URL across GET and POST.
    next_url = request.args.get(
        "next",
        request.form.get("next", "")
    )

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        # DEMO ONLY:
        # Replace this with database-backed authentication
        # and proper password hash verification.
        if username == "admin" and password == "password":

            session.clear()
            session["username"] = username

            # Redirect back to the original destination.
            if is_safe_url(next_url):
                return redirect(next_url)

            return redirect(url_for("dashboard"))

        return render_template_string(
            LOGIN_TEMPLATE,
            error="Invalid username or password",
            next_url=next_url
        ), 401

    # If already logged in, don't show the login page.
    if "username" in session:

        if is_safe_url(next_url):
            return redirect(next_url)

        return redirect(url_for("dashboard"))

    return render_template_string(
        LOGIN_TEMPLATE,
        error=None,
        next_url=next_url
    )


@app.route("/dashboard")
@login_required
def dashboard():

    return render_template_string(
        DASHBOARD_TEMPLATE,
        username=session["username"]
    )


@app.route("/profile")
@login_required
def profile():

    return render_template_string(
        PROFILE_TEMPLATE,
        username=session["username"]
    )


@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# --------------------------------------------------
# Run Application
# --------------------------------------------------

if __name__ == "__main__":
    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
