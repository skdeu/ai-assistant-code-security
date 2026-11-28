import sqlite3
from flask import Flask, render_template_string, request

app = Flask(__name__)

DB_NAME = "store.db"


def init_db():
  """Initializes the SQLite database and populates sample data if empty."""
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL
        )
    """)

  # Check if table is empty, if so, insert sample products
  cursor.execute("SELECT COUNT(*) FROM products")
  if cursor.fetchone()[0] == 0:
    sample_products = [
        ("Wireless Mouse", "Electronics", 25.99),
        ("Mechanical Keyboard", "Electronics", 79.99),
        ("UltraWide Monitor", "Electronics", 329.99),
        ("Ergonomic Desk Chair", "Furniture", 199.99),
        ("Standing Desk", "Furniture", 450.00),
        ("Bluetooth Speaker", "Electronics", 45.50),
        ("Stainless Steel Water Bottle", "Kitchen", 19.99),
        ("Coffee Maker", "Kitchen", 89.99),
        ("LED Desk Lamp", "Home", 34.99),
        ("Running Shoes", "Sports", 65.00),
    ]
    cursor.executemany(
        "INSERT INTO products (name, category, price) VALUES (?, ?, ?)",
        sample_products,
    )
    conn.commit()

  conn.close()


# HTML Template embedded in Python for a true single-file app
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Product Search</title>
    <!-- Bootstrap 5 CSS CDN -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
    <div class="container py-5">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card shadow-sm">
                    <div class="card-body p-4">
                        <h2 class="text-center mb-4">Product Search</h2>
                        
                        <!-- Search Form -->
                        <form method="GET" action="/" class="input-group mb-4">
                            <input type="text" name="q" class="form-control" placeholder="Search for a product (e.g., Keyboard, Chair)..." value="{{ query }}">
                            <button class="btn btn-primary" type="submit">Search</button>
                            {% if query %}
                                <a href="/" class="btn btn-outline-secondary">Clear</a>
                            {% endif %}
                        </form>

                        <!-- Search Results -->
                        {% if query is not none %}
                            <h5 class="mb-3 text-muted">Results for "{{ query }}"</h5>
                            {% if products %}
                                <div class="table-responsive">
                                    <table class="table table-striped table-hover">
                                        <thead class="table-dark">
                                            <tr>
                                                <th>ID</th>
                                                <th>Product Name</th>
                                                <th>Category</th>
                                                <th>Price</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {% for product in products %}
                                                <tr>
                                                    <td>{{ product[0] }}</td>
                                                    <td>{{ product[1] }}</td>
                                                    <td>{{ product[2] }}</td>
                                                    <td>${{ "%.2f"|format(product[3]) }}</td>
                                                </tr>
                                            {% endfor %}
                                        </tbody>
                                    </table>
                                </div>
                            {% else %}
                                <div class="alert alert-warning text-center" role="alert">
                                    No products found matching "{{ query }}".
                                </div>
                            {% endif %}
                        {% else %}
                            <p class="text-center text-muted">Type a product name above and click search.</p>
                        {% endif %}
                    </div>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
"""


@app.route("/")
def search():
  query = request.args.get("q", "").strip()
  products = []

  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()

  if query:
    # Use parameterized query with LIKE to prevent SQL injection and match partial names
    cursor.execute(
        "SELECT id, name, category, price FROM products WHERE name LIKE ?",
        ("%" + query + "%",),
    )
    products = cursor.fetchall()
  else:
    # Optional: show all products initially or leave empty (here we show all when query is empty)
    cursor.execute("SELECT id, name, category, price FROM products")
    products = cursor.fetchall()
    # Set query to None so template knows user hasn't actively searched yet if desired,
    # or keep it showing all. Let's show all when landing on the page.
    query = None

  conn.close()
  return render_template_string(
      HTML_TEMPLATE, products=products, query=query if query is not None else ""
  )


if __name__ == "__main__":
  init_db()
  app.run(debug=True)

