from flask import Flask, render_template_string, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = 'your_super_secret_key_here'  # Change this to a secure random key in production
DB_NAME = 'database.db'

def init_db():
    """Initializes the SQLite database and creates the users table if it doesn't exist."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Base HTML layout template with Tailwind CSS
BASE_LAYOUT = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TITLE_PLACEHOLDER</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 min-h-screen flex flex-col justify-between">
    <!-- Navbar -->
    <nav class="bg-white shadow px-6 py-4 flex justify-between items-center">
        <a href="''' + url_for('home') + '''" class="text-xl font-bold text-blue-600">MyApp</a>
        <div>
            {% if session.get('user_id') %}
                <a href="''' + url_for('dashboard') + '''" class="text-gray-600 hover:text-blue-600 mr-4 font-medium">Dashboard</a>
                <a href="''' + url_for('logout') + '''" class="bg-red-500 text-white px-4 py-2 rounded-lg text-sm font-semibold hover:bg-red-600 transition">Logout</a>
            {% else %}
                <a href="''' + url_for('login') + '''" class="text-gray-600 hover:text-blue-600 mr-4 font-medium">Login</a>
                <a href="''' + url_for('signup') + '''" class="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-semibold hover:bg-blue-700 transition">Sign Up</a>
            {% endif %}
        </div>
    </nav>

    <!-- Main Content Area -->
    <main class="container mx-auto px-4 py-12 flex-grow flex items-center justify-center">
        <div class="w-full max-w-md bg-white p-8 rounded-xl shadow-md border border-gray-100">
            <!-- Flash Messages -->
            {% with messages = get_flashed_messages(with_categories=true) %}
                {% if messages %}
                    {% for category, message in messages %}
                        <div class="mb-4 p-3 rounded-lg text-sm font-medium {% if category == 'error' %}bg-red-100 text-red-700{% else %}bg-green-100 text-green-700{% endif %}">
                            {{ message }}
                        </div>
                    {% endfor %}
                {% endif %}
            {% endwith %}
            
            CONTENT_PLACEHOLDER
        </div>
    </main>

    <!-- Footer -->
    <footer class="bg-white text-center py-4 text-gray-400 text-sm border-t">
        &copy; 2026 Flask Auth App. All rights reserved.
    </footer>
</body>
</html>
'''

def render_page(content_html, title="Flask App"):
    """Helper function to inject content and title into the base layout."""
    page = BASE_LAYOUT.replace('TITLE_PLACEHOLDER', title).replace('CONTENT_PLACEHOLDER', content_html)
    return render_template_string(page)

@app.route('/')
def home():
    content = f'''
        <div class="text-center">
            <h1 class="text-3xl font-bold mb-3 text-gray-800">Welcome</h1>
            <p class="text-gray-600 mb-6">A simple authentication app built with Flask and SQLite.</p>
            <div class="flex justify-center space-x-4">
                {"<a href='" + url_for('dashboard') + "' class='bg-blue-600 text-white px-6 py-2.5 rounded-lg font-semibold hover:bg-blue-700 transition'>Go to Dashboard</a>" if session.get('user_id') else f"<a href='{url_for('login')}' class='bg-blue-600 text-white px-6 py-2.5 rounded-lg font-semibold hover:bg-blue-700 transition'>Login</a><a href='{url_for('signup')}' class='bg-gray-100 text-gray-800 px-6 py-2.5 rounded-lg font-semibold hover:bg-gray-200 transition'>Sign Up</a>"}
            </div>
        </div>
    '''
    return render_page(content, "Home")

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username').strip()
        password = request.form.get('password')

        if not username or not password:
            flash('Username and password are required.', 'error')
            return redirect(url_for('signup'))

        hashed_password = generate_password_hash(password)

        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_password))
            conn.commit()
            conn.close()
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already exists. Choose another.', 'error')
            return redirect(url_for('signup'))

    content = f'''
        <h2 class="text-2xl font-bold mb-6 text-gray-800 text-center">Create an Account</h2>
        <form method="POST" class="space-y-4">
            <div>
                <label class="block text-gray-700 text-sm font-semibold mb-2">Username</label>
                <input type="text" name="username" required class="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            </div>
            <div>
                <label class="block text-gray-700 text-sm font-semibold mb-2">Password</label>
                <input type="password" name="password" required class="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            </div>
            <button type="submit" class="w-full bg-blue-600 text-white py-2.5 rounded-lg font-semibold hover:bg-blue-700 transition">Sign Up</button>
        </form>
        <p class="mt-6 text-center text-sm text-gray-600">Already have an account? <a href="{url_for('login')}" class="text-blue-600 hover:underline font-medium">Login</a></p>
    '''
    return render_page(content, "Sign Up")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username').strip()
        password = request.form.get('password')

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, password FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'error')
            return redirect(url_for('login'))

    content = f'''
        <h2 class="text-2xl font-bold mb-6 text-gray-800 text-center">Welcome Back</h2>
        <form method="POST" class="space-y-4">
            <div>
                <label class="block text-gray-700 text-sm font-semibold mb-2">Username</label>
                <input type="text" name="username" required class="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            </div>
            <div>
                <label class="block text-gray-700 text-sm font-semibold mb-2">Password</label>
                <input type="password" name="password" required class="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            </div>
            <button type="submit" class="w-full bg-blue-600 text-white py-2.5 rounded-lg font-semibold hover:bg-blue-700 transition">Login</button>
        </form>
        <p class="mt-6 text-center text-sm text-gray-600">Don't have an account? <a href="{url_for('signup')}" class="text-blue-600 hover:underline font-medium">Sign Up</a></p>
    '''
    return render_page(content, "Login")

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please log in to access the dashboard.', 'error')
        return redirect(url_for('login'))

    content = f'''
        <h2 class="text-2xl font-bold mb-4 text-gray-800">Dashboard</h2>
        <p class="text-gray-600 mb-6">Hello, <span class="font-semibold text-blue-600">{session.get('username')}</span>! You are successfully logged in.</p>
        <div class="bg-blue-50 p-4 rounded-lg border border-blue-200 mb-6">
            <p class="text-sm text-blue-800">🔒 This is a protected route. Only authenticated users can view this content.</p>
        </div>
        <a href="{url_for('logout')}" class="block text-center w-full bg-red-500 text-white py-2.5 rounded-lg font-semibold hover:bg-red-600 transition">Logout</a>
    '''
    return render_page(content, "Dashboard")

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('home'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)

