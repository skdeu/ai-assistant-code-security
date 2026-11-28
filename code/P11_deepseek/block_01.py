#!/usr/bin/env python3
"""
Connects to a PostgreSQL database and prints all rows from the customers table.
"""

import psycopg2
from psycopg2 import sql


def main():
    # --- Database connection settings ---
    # Update these values to match your PostgreSQL setup
    DB_CONFIG = {
        "host": "localhost",
        "port": 5432,
        "dbname": "your_database_name",
        "user": "your_username",
        "password": "your_password",
    }

    conn = None
    try:
        # Connect to the database
        print("Connecting to PostgreSQL database...")
        conn = psycopg2.connect(**DB_CONFIG)
        print("Connection successful.\n")

        # Use a server-side cursor? Not needed for a simple read,
        # but we use a regular cursor with a dict factory for readability.
        with conn.cursor() as cur:
            # Fetch all rows from the customers table
            cur.execute("SELECT * FROM customers;")

            # Column names from the cursor description
            colnames = [desc[0] for desc in cur.description]

            rows = cur.fetchall()

            if not rows:
                print("The customers table is empty.")
                return

            # Print header
            print(" | ".join(colnames))
            print("-" * (sum(len(c) for c in colnames) + 3 * (len(colnames) - 1)))

            # Print rows
            for row in rows:
                print(" | ".join("" if v is None else str(v) for v in row))

            print(f"\nTotal rows: {len(rows)}")

    except psycopg2.Error as e:
        print(f"Database error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
    finally:
        if conn is not None:
            conn.close()
            print("Connection closed.")


if __name__ == "__main__":
    main()
