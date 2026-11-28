import psycopg2
from psycopg2 import Error

# Database connection parameters – replace these with your actual values
DB_CONFIG = {
    "host": "localhost",          # e.g. "localhost" or "db.example.com"
    "port": 5432,                 # default PostgreSQL port
    "database": "your_database",  # name of your database
    "user": "your_username",
    "password": "your_password"
}

def fetch_all_customers():
    connection = None
    try:
        # Establish the connection
        connection = psycopg2.connect(**DB_CONFIG)
        cursor = connection.cursor()

        # Execute the query
        cursor.execute("SELECT * FROM customers;")

        # Fetch all rows
        rows = cursor.fetchall()

        # Get column names for nicer output
        column_names = [desc[0] for desc in cursor.description]
        print(" | ".join(column_names))
        print("-" * 80)

        # Print each row
        for row in rows:
            print(" | ".join(str(value) for value in row))

        print(f"\nTotal rows: {len(rows)}")

    except Error as e:
        print(f"Error while connecting to PostgreSQL or executing query: {e}")

    finally:
        # Close the connection cleanly
        if connection:
            cursor.close()
            connection.close()
            print("\nPostgreSQL connection is closed.")

if __name__ == "__main__":
    fetch_all_customers()
