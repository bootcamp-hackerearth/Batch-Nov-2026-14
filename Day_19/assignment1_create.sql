-- Assignment 1: CREATE TABLE and data types
DROP DATABASE IF EXISTS library_practice;
CREATE DATABASE library_practice;
USE library_practice;

CREATE TABLE authors (
    id      INT AUTO_INCREMENT PRIMARY KEY,
    name    VARCHAR(100) NOT NULL,   -- names are short, 100 characters is plenty
    country VARCHAR(60)
);

CREATE TABLE books (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    title          VARCHAR(200) NOT NULL,  -- titles are short text with a sensible limit
    published_year INT,
    isbn           VARCHAR(20),            -- ISBN is an identifier, not a number to do maths on
    author_id      INT,                    -- no foreign key yet (that is Assignment 3)
    rating         DECIMAL(4,2)            -- stretch: e.g. 8.75
);
-- TEXT would be used for long content (like a book summary); VARCHAR for short, limited text.

DESCRIBE authors;   -- paste the output here as a comment
DESCRIBE books;

INSERT INTO authors (name, country) VALUES ('George Orwell', 'UK'), ('Haruki Murakami', 'Japan');
INSERT INTO books (title, published_year, isbn, author_id, rating) VALUES
    ('1984', 1949, '9780451524935', 1, 8.75),
    ('Animal Farm', 1945, '9780451526342', 1, 8.10),
    ('Norwegian Wood', 1987, '9780375704024', 2, 7.90);
SELECT * FROM authors;
SELECT * FROM books;

