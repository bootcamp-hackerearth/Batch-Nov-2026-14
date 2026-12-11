-- Assignment 1: INSERT and SELECT (this file also sets up the practice schema)
DROP DATABASE IF EXISTS library_practice;
CREATE DATABASE library_practice;
USE library_practice;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(60)
);
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    price DECIMAL(6,2),
    status VARCHAR(20),  
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);

-- 3 authors inserted one by one
INSERT INTO authors (name, country) VALUES ('George Orwell', 'UK');
INSERT INTO authors (name, country) VALUES ('Haruki Murakami', 'Japan');
INSERT INTO authors (name, country) VALUES ('J.K. Rowling', 'UK');

-- 5 books in ONE statement
INSERT INTO books (title, published_year, isbn, author_id, price, status) VALUES
    ('1984', 1949, 'I1', 1, 299.00, 'classic'),
    ('Norwegian Wood', 1987, 'I2', 2, 350.00, NULL),
    ('Killing Commendatore', 2017, 'I3', 2, 420.00, 'modern'),
    ('Harry Potter', 1997, 'I4', 3, 499.00, NULL),
    ('The Ink Black Heart', 2022, 'I5', 3, 550.00, NULL);

-- Three SELECTs
SELECT id, title, published_year FROM books;                                     -- explicit columns
SELECT title, published_year > 2015 AS is_recent FROM books;                     -- computed + aliased
SELECT DISTINCT author_id FROM books;                                            -- no repeats

-- INSERT ... SELECT: copy books published after 2020
CREATE TABLE books_shortlist LIKE books;
INSERT INTO books_shortlist SELECT * FROM books WHERE published_year > 2020;
SELECT id, title FROM books_shortlist;

