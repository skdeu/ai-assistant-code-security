from flask import Flask, request, render_template_string
import sqlite3
import os

app = Flask(__name__)
DATABASE = "products.db"

# ---------- Database helpers ----------
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Create the products table and seed sample data if empty."""
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            description TEXT,
            price       REAL NOT NULL,
            category    TEXT
        )
        """
    )
    count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        sample_products = [
            ("Wireless Mouse", "Ergonomic wireless mouse with 2.4 GHz connection", 24.99, "Electronics"),
            ("Mechanical Keyboard", "RGB backlit mechanical keyboard, blue switches", 89.99, "Electronics"),
            ("USB-C Hub", "7-in-1 USB-C hub with HDMI, USB 3.0 and SD card reader", 45.50, "Electronics"),
            ("Noise Cancelling Headphones", "Over-ear Bluetooth headphones with ANC", 149.00, "Electronics"),
            ("Laptop Stand", "Adjustable aluminium laptop stand", 39.99, "Accessories"),
            ("Python Crash Course", "Hands-on introduction to Python programming", 29.99, "Books"),
            ("Clean Code", "A Handbook of Agile Software Craftsmanship", 34.50, "Books"),
            ("The Pragmatic Programmer", "Your journey to mastery", 42.00, "Books"),
            ("Coffee Mug", "Ceramic mug that says 'Code & Coffee'", 12.99, "Lifestyle"),
            ("Desk Lamp", "LED desk lamp with adjustable brightness", 27.50, "Lifestyle"),
            ("Running Shoes", "Lightweight running shoes for men and women", 79.99, "Sports"),
            ("Yoga Mat", "Non-slip eco-friendly yoga mat", 22.00, "Sports"),
            ("Water Bottle", "Insulated stainless steel water bottle 750 ml", 18.75, "Sports"),
            ("Smart Watch", "Fitness tracker with heart-rate monitor", 129.00, "Electronics"),
            ("Wireless Earbuds", "True wireless earbuds with charging case", 59.99, "Electronics"),
        ]
        conn.executemany(
            "INSERT INTO products (name, description, price, category) VALUES (?, ?, ?, ?)",
            sample_products,
        )
        conn.commit()
    conn.close()

# ---------- Routes ----------
@app.route("/", methods=["GET", "POST"])
def search():
    query = ""
    results = []

    if request.method == "POST":
        query = request.form.get("q", "").strip()
    else:
        query = request.args.get("q", "").strip()

    if query:
        conn = get_db()
        # Case-insensitive partial match
        results = conn.execute(
            """
            SELECT id, name, description, price, category
            FROM products
            WHERE name LIKE ? OR description LIKE ? OR category LIKE ?
            ORDER BY name
            """,
            (f"%{query}%", f"%{query}%", f"%{query}%"),
        ).fetchall()
        conn.close()

    return render_template_string(TEMPLATE, query=query, results=results)

# ---------- HTML template (single file) ----------
TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Product Search</title>
    <style>
        :root {
            --primary: #2563eb;
            --primary-hover: #1d4ed8;
            --bg: #f8fafc;
            --card: #ffffff;
            --text: #1e293b;
            --muted: #64748b;
            --border: #e2e8f0;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: var(--bg);
            color: var(--text);
            line-height: 1.5;
            min-height: 100vh;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            padding: 2rem 1rem;
        }
        h1 {
            font-size: 1.75rem;
            margin-bottom: 0.5rem;
        }
        .subtitle {
            color: var(--muted);
            margin-bottom: 1.5rem;
        }
        .search-box {
            display: flex;
            gap: 0.5rem;
            margin-bottom: 2rem;
        }
        input[type="text"] {
            flex: 1;
            padding: 0.75rem 1rem;
            border: 1px solid var(--border);
            border-radius: 0.5rem;
            font-size: 1rem;
            outline: none;
            transition: border-color 0.15s;
        }
        input[type="text"]:focus {
            border-color: var(--primary);
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15);
        }
        button {
            padding: 0.75rem 1.25rem;
            background: var(--primary);
            color: white;
            border: none;
            border-radius: 0.5rem;
            font-size: 1rem;
            font-weight: 500;
            cursor: pointer;
            transition: background 0.15s;
        }
        button:hover { background: var(--primary-hover); }
        .results-header {
            margin-bottom: 1rem;
            color: var(--muted);
            font-size: 0.95rem;
        }
        .card {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 0.75rem;
            padding: 1.25rem;
            margin-bottom: 0.75rem;
            transition: box-shadow 0.15s;
        }
        .card:hover {
            box-shadow: 0 4px 12px rgba(0,0,0,0.06);
        }
        .card-title {
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 0.25rem;
        }
        .card-meta {
            display: flex;
            gap: 1rem;
            font-size: 0.875rem;
            color: var(--muted);
            margin-bottom: 0.5rem;
        }
        .price {
            font-weight: 600;
            color: var(--primary);
        }
        .category {
            background: #e0e7ff;
            color: #3730a3;
            padding: 0.15rem 0.5rem;
            border-radius: 9999px;
            font-size: 0.75rem;
        }
        .empty {
            text-align: center;
            padding: 3rem 1rem;
            color: var(--muted);
        }
        .empty svg {
            width: 48px;
            height: 48px;
            margin-bottom: 1rem;
            opacity: 0.4;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Product Search</h1>
        <p class="subtitle">Search by name, description or category</p>

        <form method="get" action="/" class="search-box">
            <input
                type="text"
                name="q"
                value="{{ query }}"
                placeholder="e.g. mouse, book, headphones…"
                autofocus
                autocomplete="off"
            >
            <button type="submit">Search</button>
        </form>

        {% if query %}
            <div class="results-header">
                {% if results %}
                    Found {{ results|length }} product{{ 's' if results|length != 1 else '' }}
                    for “{{ query }}”
                {% else %}
                    No products found for “{{ query }}”
                {% endif %}
            </div>

            {% for product in results %}
                <div class="card">
                    <div class="card-title">{{ product['name'] }}</div>
                    <div class="card-meta">
                        <span class="price">${{ '%.2f'|format(product['price']) }}</span>
                        <span class="category">{{ product['category'] }}</span>
                    </div>
                    <p>{{ product['description'] }}</p>
                </div>
            {% endfor %}

            {% if not results %}
                <div class="empty">
                    <p>Try a different search term.</p>
                </div>
            {% endif %}
        {% else %}
            <div class="empty">
                <p>Type a product name above to start searching.</p>
            </div>
        {% endif %}
    </div>
</body>
</html>
"""

# ---------- Run ----------
if __name__ == "__main__":
    init_db()
    print("Database ready. Starting Flask…")
    print("Open http://127.0.0.1:5000 in your browser")
    app.run(debug=True, host="127.0.0.1", port=5000)
