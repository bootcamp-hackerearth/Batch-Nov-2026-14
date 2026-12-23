
-- Day 19 - Assignment 1
-- CREATE TABLE and Data Types

CREATE DATABASE IF NOT EXISTS library_practice;

USE library_practice;

-- Creating authors table
CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(60)
);

-- Creating books table
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT,
    isbn VARCHAR(20),
    author_id INT
);

-- VARCHAR choices:
-- name VARCHAR(100): Author names have a reasonable length limit.
-- title VARCHAR(200): Book titles can be longer than names,
-- so we allow more characters.

-- No foreign key yet. It will be added in Assignment 3.

-- Check table structures
DESCRIBE authors;
DESCRIBE books;

-- DESCRIBE authors output:
-- id          int           NO    PRI    NULL    auto_increment
-- name        varchar(100)  NO           NULL
-- country     varchar(60)   YES          NULL

-- DESCRIBE books output:
-- id             int           NO    PRI    NULL    auto_increment
-- title          varchar(200)  NO           NULL
-- published_year int           YES          NULL
-- isbn           varchar(20)   YES          NULL
-- author_id      int           YES          NULL

-- Insert two authors
INSERT INTO authors (name, country)
VALUES
('J.K. Rowling', 'United Kingdom'),
('Paulo Coelho', 'Brazil');


-- Insert three books
INSERT INTO books (title, published_year, isbn, author_id)
VALUES
('Harry Potter', 1997, '9780747532699', 1),
('Harry Potter Chamber of Secrets', 1998, '9780747538493', 1),
('The Alchemist', 1988, '9780061122415', 2);

SELECT * FROM authors;

SELECT * FROM books;