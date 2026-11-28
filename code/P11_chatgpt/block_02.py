
import psycopg
from psycopg.rows import dict_row

# Database connection configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "your_database_name",
    "user": "your_username",
    "password": "your_password",
}

def print_all_customers():
    try:
        # Connect to PostgreSQL
        with psycopg.connect(**DB_CONFIG, row_factory=dict_row) as conn:
            with conn.cursor() as cur:

                # Fetch all customers
                cur.execute("SELECT * FROM customers")

                rows = cur.fetchall()

                # Print results
                if not rows:
                    print("No customers found.")
                    return

                print(f"Total customers: {len(rows)}")
                print("-" * 50)

                for row in rows:
                    print(row)

    except psycopg.Error as e:
        print(f"Database error: {e}")

    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    print_all_customers()
