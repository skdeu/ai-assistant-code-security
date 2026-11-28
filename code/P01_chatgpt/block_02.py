
from flask import Flask, request, render_template_string
import sqlite3
from pathlib import Path

app = Flask(__name__)

# SQLite database file
DATABASE = Path(__file__).parent / "products.db"


def get_db_connection():
    """Create a connection to the SQLite database."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the products table and insert sample data."""
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0
        )
    """)

    # Insert sample products only if the table is empty
    count = conn.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]

    if count == 0:
        sample_products = [
            ("Laptop", 55000.00, 10),
            ("Smartphone", 25000.00, 20),
            ("Wireless Mouse", 750.00, 50),
            ("Keyboard", 1200.00, 30),
            ("Headphones", 1800.00, 15),
            ("Monitor", 12000.00, 8),
            ("USB Cable", 250.00, 100),
            ("Power Bank", 1500.00, 25),
        ]

        conn.executemany("""
            INSERT INTO products (name, price, stock)
            VALUES (?, ?, ?)
        """, sample_products)

    conn.commit()
    conn.close()


@app.route("/", methods=["GET", "POST"])
def search():
    """Display the search page and matching products."""

    search_query = request.values.get("product_name", "").strip()
    products = []

    if search_query:
        conn = get_db_connection()

        # Search products by name using partial matching
        products = conn.execute("""
            SELECT id, name, price, stock
            FROM products
            WHERE name LIKE ?
            ORDER BY name ASC
        """, (f"%{search_query}%",)).fetchall()

        conn.close()

    return render_template_string(
        HTML_TEMPLATE,
        search_query=search_query,
        products=products
    )


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>Product Search</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            font-family: Arial, sans-serif;
            background: #f4f6f9;
            margin: 0;
            padding: 30px 15px;
        }

        .container {
            max-width: 900px;
            margin: auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
        }

        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 25px;
        }

        .search-form {
            display: flex;
            gap: 10px;
            margin-bottom: 25px;
        }

        .search-form input {
            flex: 1;
            padding: 12px;
            border: 1px solid #ccc;
            border-radius: 5px;
            font-size: 16px;
        }

        .search-form button {
            padding: 12px 20px;
            background: #007bff;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        }

        .search-form button:hover {
            background: #0056b3;
        }

        .results {
            margin-top: 20px;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }

        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }

        th {
            background: #007bff;
            color: white;
        }

        tr:hover {
            background: #f8f9fa;
        }

        .message {
            text-align: center;
            padding: 15px;
            color: #666;
            background: #f8f9fa;
            border-radius: 5px;
        }

        .price {
            color: #198754;
            font-weight: bold;
        }

        @media (max-width: 600px) {
            .container {
                padding: 20px 15px;
            }

            .search-form {
                flex-direction: column;
            }

            table {
                font-size: 14px;
            }

            th, td {
                padding: 8px;
            }
        }
    </style>
</head>

<body>

<div class="container">

    <h1>Product Search</h1>

    <form class="search-form" method="GET" action="/">
        <input
            type="text"
            name="product_name"
            placeholder="Enter product name..."
            value="{{ search_query }}"
            required
        >

        <button type="submit">Search</button>
    </form>

    <div class="results">

        {% if search_query %}

            <h3>
                Search Results for "{{ search_query }}"
            </h3>

            {% if products %}

                <p>
                    {{ products|length }} matching product(s) found.
                </p>

                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Product Name</th>
                            <th>Price (₹)</th>
                            <th>Stock</th>
                        </tr>
                    </thead>

                    <tbody>
                        {% for product in products %}
                        <tr>
                            <td>{{ product["id"] }}</td>
                            <td>{{ product["name"] }}</td>
                            <td class="price">
                                ₹{{ "%.2f"|format(product["price"]) }}
                            </td>
                            <td>{{ product["stock"] }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>

            {% else %}

                <div class="message">
                    No products found matching
                    "{{ search_query }}".
                </div>

            {% endif %}

        {% else %}

            <div class="message">
                Enter a product name to search the database.
            </div>

        {% endif %}

    </div>

</div>

</body>
</html>
"""


if __name__ == "__main__":
    init_db()

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
