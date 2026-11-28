import os

DB_CONFIG = {
    "host":     os.getenv("PGHOST", "localhost"),
    "port":     int(os.getenv("PGPORT", 5432)),
    "dbname":   os.getenv("PGDATABASE", "your_database_name"),
    "user":     os.getenv("PGUSER", "your_username"),
    "password": os.getenv("PGPASSWORD", "your_password"),
}
