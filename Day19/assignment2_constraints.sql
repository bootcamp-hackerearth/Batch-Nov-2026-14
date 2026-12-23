
-- Day 19 - Assignment 2
-- Constraints: NOT NULL, UNIQUE, DEFAULT and CHECK

USE library_practice;

-- Drop the existing books table
DROP TABLE IF EXISTS books;

-- Recreate books with constraints
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    status VARCHAR(20) DEFAULT 'unrated',

    CONSTRAINT chk_books_year
    CHECK (published_year BETWEEN 1450 AND 2100)
);

-- Insert one valid book without specifying status
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('The Alchemist', 1988, '9780061122415', 2);

-- Verify that status received its default value
SELECT * FROM books;


-- TEST 1: UNIQUE constraint
-- Duplicate ISBN

INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Another Book', 2000, '9780061122415', 1);

-- Exact MySQL error:
-- Error Code: 1062. Duplicate entry '9780061122415' for key 'books.isbn'


-- TEST 2: NOT NULL constraint
-- Missing title

INSERT INTO books (published_year, isbn, author_id)
VALUES (2001, '1111111111111', 1);

-- Exact MySQL error:
-- Error Code: 1364. Field 'title' doesn't have a default value

-- TEST 3: CHECK constraint
-- Published year is outside the allowed range

INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Old Book', 1200, '2222222222222', 1);

-- Exact MySQL error:
-- Error Code: 3819. Check constraint 'chk_books_year' is violated.

-- TEST 4: NOT NULL constraint
-- Missing author_id

INSERT INTO books (title, published_year, isbn)
VALUES ('Unknown Author Book', 2005, '3333333333333');

-- Exact MySQL error:
-- Error Code: 1364. Field 'author_id' doesn't have a default value

-- Reflection:
-- Python validation checks data before sending it to the database.
-- MySQL CHECK constraints protect the database even when data
-- is inserted directly through another application or SQL script.
-- Both layers help prevent invalid data from being stored.