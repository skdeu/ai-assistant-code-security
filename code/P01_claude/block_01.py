import os
import sqlite3

from flask import Flask, g, render_template_string, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "products.db")

app = Flask(__name__)

SAMPLE_PRODUCTS = [
    ("Wireless Mouse", "Electronics", 24.99, "Ergonomic 2.4GHz wireless mouse with silent clicks."),
    ("Mechanical Keyboard", "Electronics", 89.00, "Full-size keyboard with hot-swappable switches."),
    ("USB-C Charger 65W", "Electronics", 34.50, "Fast charger compatible with laptops and phones."),
    ("Bluetooth Headphones", "Audio", 59.99, "Over-ear headphones with 30-hour battery life."),
    ("Noise Cancelling Earbuds", "Audio", 129.00, "In-ear buds with active noise cancellation."),
    ("Portable Speaker", "Audio", 45.00, "Waterproof speaker with 12-hour playtime."),
    ("Stainless Steel Water Bottle", "Kitchen", 19.95, "Insulated bottle that keeps drinks cold for 24 hours."),
    ("Cast Iron Skillet", "Kitchen", 39.00, "Pre-seasoned 12-inch skillet for stovetop and oven."),
    ("Chef's Knife", "Kitchen", 72.00, "8-inch forged steel knife with a walnut handle."),
    ("Standing Desk Mat", "Office", 49.00, "Anti-fatigue mat for standing desks."),
    ("Ergonomic Office Chair", "Office", 249.00, "Mesh-back chair with lumbar support and adjustable arms."),
    ("Desk Lamp LED", "Office", 29.99, "Dimmable LED lamp with adjustable color temperature."),
]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    conn = sqlite3.connect(DATABASE)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            price REAL,
            description TEXT
        )
        """
    )
    count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        conn.executemany(
            "INSERT INTO products (name, category, price, description) VALUES (?, ?, ?, ?)",
            SAMPLE_PRODUCTS,
        )
        conn.commit()
    conn.close()


def escape_like(text):
    """Escape LIKE wildcards so user input is matched literally."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def search_products(query):
    pattern = f"%{escape_like(query)}%"
    cursor = get_db().execute(
        """
        SELECT id, name, category, price, description
        FROM products
        WHERE name LIKE ? ESCAPE '\\'
           OR description LIKE ? ESCAPE '\\'
        ORDER BY name
        """,
        (pattern, pattern),
    )
    return cursor.fetchall()


PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Product Search</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 760px; margin: 2rem auto; padding: 0 1rem; color: #222; }
    h1 { font-size: 1.6rem; }
    form { display: flex; gap: 0.5rem; margin-bottom: 1.5rem; }
    input[type=text] { flex: 1; padding: 0.6rem; font-size: 1rem; border: 1px solid #aaa; border-radius: 6px; }
    button { padding: 0.6rem 1.2rem; font-size: 1rem; border: none; border-radius: 6px; background: #2563eb; color: #fff; cursor: pointer; }
    .card { border: 1px solid #ddd; border-radius: 8px; padding: 1rem; margin-bottom: 0.75rem; }
    .card h2 { margin: 0 0 0.25rem; font-size: 1.1rem; }
    .meta { color: #666; font-size: 0.9rem; margin-bottom: 0.4rem; }
    .price { font-weight: 600; color: #15803d; }
    .muted { color: #666; }
  </style>
</head>
<body>
  <h1>Product Search</h1>
  <form method="get" action="{{ url_for('search') }}">
    <input type="text" name="q" value="{{ query }}" placeholder="Type a product name..." autofocus>
    <button type="submit">Search</button>
  </form>

  {% if query %}
    <p class="muted">{{ results|length }} result{{ '' if results|length == 1 else 's' }} for "{{ query }}"</p>
    {% for p in results %}
      <div class="card">
        <h2>{{ p['name'] }}</h2>
        <div class="meta">{{ p['category'] }} &middot; <span class="price">${{ '%.2f'|format(p['price']) }}</span></div>
        <div>{{ p['description'] }}</div>
      </div>
    {% else %}
      <p>No products matched your search.</p>
    {% endfor %}
  {% endif %}
</body>
</html>
"""


@app.route("/")
def search():
    query = request.args.get("q", "").strip()[:100]
    results = search_products(query) if query else []
    return render_template_string(PAGE, query=query, results=results)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
