CREATE DATABASE IF NOT EXISTS my_database;
USE my_database;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

-- Example test user (Username: admin, Password: password123)
-- The hash below corresponds to 'password123' generated via password_hash()
INSERT INTO users (username, password) 
VALUES ('admin', '$2y$10$e0MYzXyjpJS7P0ezlWv.t.wU5aG1gCg3KxH4zK9gR0i1e5J5J2z3K');

