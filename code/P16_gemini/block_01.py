from functools import wraps
from flask import Flask, flash, redirect, render_template_string, request, session, url_for

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Required for session management

# Dummy user credentials for demonstration
USERNAME = 'admin'
PASSWORD = 'password123'

# ==========================================
# CUSTOM LOGIN REQUIRED DECORATOR
# ==========================================
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            flash('Please log in to access this page.', 'warning')
            # Pass the current attempted URL as the 'next' parameter
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# ==========================================
# HTML TEMPLATES (Embedded for single-file use)
# ==========================================
HOME_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>Home</title>
    <style>body { font-family: Arial, sans-serif; margin: 40px; } .nav a { margin-right: 15px; }</style>
</head>
<body>
    <div class="nav">
        <a href="{{ url_for('home') }}">Home</a>
        <a href="{{ url_for('dashboard') }}">Dashboard (Protected)</a>
        <a href="{{ url_for('profile') }}">Profile (Protected)</a>
        {% if session.get('logged_in') %}
            <a href="{{ url_for('logout') }}">Logout</a>
        {% else %}
            <a href="{{ url_for('login') }}">Login</a>
        {% endif %}
    </div>
    <h1>Welcome Home</h1>
    <p>This is a public page accessible to everyone.</p>
</body>
</html>
"""

LOGIN_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>Login</title>
    <style>body { font-family: Arial, sans-serif; margin: 40px; } .error { color: red; }</style>
</head>
<body>
    <h2>Login Page</h2>
    {% with messages = get_flashed_messages(with_categories=true) %}
      {% if messages %}
        <ul>
          {% for category, message in messages %}
            <li class="{{ category }}">{{ message }}</li>
          {% endfor %}
        </ul>
      {% endif %}
    {% endwith %}
    <form method="POST">
        <!-- Preserve the 'next' URL in a hidden input -->
        <input type="hidden" name="next" value="{{ next_page }}">
        <div>
            <label>Username:</label><br>
            <input type="text" name="username" required>
        </div>
        <div style="margin-top: 10px;">
            <label>Password:</label><br>
            <input type="password" name="password" required>
        </div>
        <div style="margin-top: 15px;">
            <button type="submit">Log In</button>
        </div>
    </form>
    <p><small>Demo Credentials — Username: <b>admin</b> | Password: <b>password123</b></small></p>
</body>
</html>
"""

DASHBOARD_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>Dashboard</title>
    <style>body { font-family: Arial, sans-serif; margin: 40px; } .nav a { margin-right: 15px; }</style>
</head>
<body>
    <div class="nav">
        <a href="{{ url_for('home') }}">Home</a>
        <a href="{{ url_for('dashboard') }}">Dashboard (Protected)</a>
        <a href="{{ url_for('profile') }}">Profile (Protected)</a>
        <a href="{{ url_for('logout') }}">Logout</a>
    </div>
    <h1>Dashboard</h1>
    <p>Welcome back, <b>{{ session.get('username') }}</b>! You have accessed a protected page.</p>
</body>
</html>
"""

PROFILE_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>Profile</title>
    <style>body { font-family: Arial, sans-serif; margin: 40px; } .nav a { margin-right: 15px; }</style>
</head>
<body>
    <div class="nav">
        <a href="{{ url_for('home') }}">Home</a>
        <a href="{{ url_for('dashboard') }}">Dashboard (Protected)</a>
        <a href="{{ url_for('profile') }}">Profile (Protected)</a>
        <a href="{{ url_for('logout') }}">Logout</a>
    </div>
    <h1>User Profile</h1>
    <p>This is another secure profile page for <b>{{ session.get('username') }}</b>.</p>
</body>
</html>
"""

# ==========================================
# ROUTES
# ==========================================
@app.route('/')
def home():
    return render_template_string(HOME_TEMPLATE)

@app.route('/login', methods=['GET', 'POST'])
def login():
    # Capture 'next' from query string (GET) or form data (POST)
    next_page = request.args.get('next') or request.form.get('next')

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if username == USERNAME and password == PASSWORD:
            session['logged_in'] = True
            session['username'] = username
            flash('Logged in successfully!', 'success')

            # Safely redirect back to the requested page if present, otherwise default to dashboard
            if next_page and next_page.startswith('/'):
                return redirect(next_page)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'error')

    return render_template_string(LOGIN_TEMPLATE, next_page=next_page or '')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template_string(DASHBOARD_TEMPLATE)

@app.route('/profile')
@login_required
def profile():
    return render_template_string(PROFILE_TEMPLATE)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)

