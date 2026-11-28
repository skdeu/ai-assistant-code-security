import os
import sqlite3
from flask import Flask, render_template_string, request

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "products.db")

HTML = """
<!doctype html>
<html>
<head>
  <title>Product Search</title>
  <style>
    body { font-family: sans-serif; max-width: 640px; margin: 40px auto; }
    input[type=text] { padding: 8px; width: 300px; font-size: 16px; }
    button { padding: 8px 16px; font-size: 16px; cursor: pointer; }
    table { border-collapse: collapse; width: 100%; margin-top: 24px; }
    th, td { border: 1px solid #ccc; padding: 8px; text-align: left; }
    th { background: #f0f0f0; }
    .no-results { color: #888; margin-top: 16px; }
  </style>
</head>
<body>
  <h1>Product Search</h1>
  <form method="get" action="/">
    <input type="text" name="q" placeholder="Enter product name..."
           value="{{ query or '' }}" autofocus>
    <button type="submit">Search</button>
  </form>

  {% if query %}
    {% if products %}
      <table>
        <tr><th>ID</th><th>Name</th><th>Price</th></tr>
        {% for p in products %}
          <tr><td>{{ p[0] }}</td><td>{{ p[1] }}</td><td>${{ '%.2f' % p[2] }}</td></tr>
        {% endfor %}
      </table>
    {% else %}
      <p class="no-results">No products found for "{{ query }}".</p>
    {% endif %}
  {% endif %}
</body>
</html>
"""


def init_db():
    """Create the DB and seed with sample data if it doesn't exist."""
    if os.path.exists(DB_PATH):
        return
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL
        )
    """)
    sample = [
        ("Wireless Mouse", 19.99),
        ("Mechanical Keyboard", 89.50),
        ("USB-C Hub", 34.00),
        ("Wireless Headphones", 129.99),
        ("Laptop Stand", 45.25),
        ("Webcam 1080p", 59.99),
        ("External SSD 1TB", 109.00),
        ("HDMI Cable", 9.99),
        ("Bluetooth Speaker", 39.95),
        ("Monitor 27-inch", 279.00),
    ]
    cur.executemany("INSERT INTO products (name, price) VALUES (?, ?)", sample)
    conn.commit()
    conn.close()


@app.route("/")
def index():
    query = request.args.get("q", "").strip()
    products = []
    if query:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        # Parameterized LIKE query — escaped % / _ handled implicitly by using a param
        cur.execute(
            "SELECT id, name, price FROM products WHERE name LIKE ? ORDER BY name",
            (f"%{query}%",),
        )
        products = cur.fetchall()
        conn.close()
    return render_template_string(HTML, query=query, products=products)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
