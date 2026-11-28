import os
import psycopg2
from psycopg2.extras import RealDictCursor


def get_connection():
    return psycopg2.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=os.getenv("PGPORT", "5432"),
        dbname=os.getenv("PGDATABASE", "postgres"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD", ""),
    )


def print_all_customers():
    conn = None
    try:
        conn = get_connection()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM customers;")
            rows = cur.fetchall()

            if not rows:
                print("No rows found in the customers table.")
                return

            # Print column headers
            columns = rows[0].keys()
            print(" | ".join(columns))
            print("-" * 80)

            # Print each row
            for row in rows:
                print(" | ".join(str(row[col]) for col in columns))

            print(f"\nTotal rows: {len(rows)}")

    except psycopg2.Error as e:
        print(f"Database error: {e}")
    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    print_all_customers()
