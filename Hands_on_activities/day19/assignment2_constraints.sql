CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

DROP TABLE IF EXISTS books;

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'unrated',
    price DECIMAL(8, 2) NOT NULL DEFAULT 500.00,
    discount_price DECIMAL(8, 2) DEFAULT NULL,
    CONSTRAINT books_chk_1 CHECK (published_year BETWEEN 1450 AND 2100),
    CONSTRAINT chk_discount_less_than_price CHECK (
        discount_price IS NULL OR discount_price < price
    )
);

INSERT INTO books (title, published_year, isbn, author_id, price, discount_price)
VALUES ('Fluent Python', 2022, '978-1492056355', 1, 1200.00, 950.00);

INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Designing Data-Intensive Applications', 2017, '978-1449373320', 2);

SELECT id, title, published_year, isbn, status FROM books;