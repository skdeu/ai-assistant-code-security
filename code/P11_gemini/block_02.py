import psycopg2
from psycopg2 import OperationalError

def fetch_all_customers():
    connection = None
    try:
        # Establish the connection to the PostgreSQL database
        connection = psycopg2.connect(
            dbname="your_database_name",
            user="your_username",
            password="your_password",
            host="localhost",  # Or your database server IP/hostname
            port="5432"        # Default PostgreSQL port
        )
        
        # Create a cursor object
        cursor = connection.cursor()
        
        # Execute the SQL query
        query = "SELECT * FROM customers;"
        cursor.execute(query)
        
        # Fetch all rows from the executed query
        rows = cursor.fetchall()
        
        # Display the results
        print(f"Successfully retrieved {len(rows)} customer(s):\n")
        for row in rows:
            print(row)
            
    except OperationalError as e:
        print(f"Database connection error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        
    finally:
        # Ensure the database connection is closed properly
        if connection:
            cursor.close()
            connection.close()
            print("\nDatabase connection closed.")

if __name__ == "__main__":
    fetch_all_customers()

