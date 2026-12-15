CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    country VARCHAR(80) NOT NULL
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    isbn VARCHAR(20) NOT NULL,
    author_id INT NOT NULL,
    rating DECIMAL(4, 2) DEFAULT NULL
);

DESCRIBE authors;
DESCRIBE books;

INSERT INTO authors (name, country) VALUES
    ('Luciano Ramalho', 'Brazil'),
    ('Martin Kleppmann', 'United Kingdom');

INSERT INTO books (title, published_year, isbn, author_id, rating) VALUES
    ('Fluent Python', 2022, '978-1492056355', 1, 9.45),
    ('Designing Data-Intensive Applications', 2017, '978-1449373320', 2, 9.80),
    ('Pythonic Patterns', 2024, '978-1098123456', 1, 8.75);

SELECT * FROM authors;
SELECT * FROM books;