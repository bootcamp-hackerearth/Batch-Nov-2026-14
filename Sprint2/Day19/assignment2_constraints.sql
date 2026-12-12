-- Drop books if already 
DROP TABLE IF EXISTS books;
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year SMALLINT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn VARCHAR(17) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'unrated'
);

-- Inserting a single row into books (for triggering duplicates)
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Clean Code', 2008, '978-0-13-235088-4', 1);

---------------------------------------------------------------------
-- FOUR deliberate inserts that each violate ONE specific constraint
---------------------------------------------------------------------

-- violation 1: UNIQUE constraint on isbn (inserting same isbn value twice) 
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Clean Code 2nd Ed', 2020, '978-0-13-235088-4', 1);

-- violation 2: NOT NULL constraint on title (passing null for title)
INSERT INTO books (title, published_year, isbn, author_id)
VALUES (NULL, 2017, '978-0-13-449416-6', 1);

-- violation 3: CHECK constraint on published_year (providing value outside the range)
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Ancient Scroll', 1200, '978-0-00-000001-0', 1);

-- violation 4: NOT NULL constraint on author (omitting author_id)
INSERT INTO books (title, published_year, isbn)
VALUES ('Orphan Book', 2022, '978-0-00-000002-7');

-- mysql error messages 
-- violation 1: UNIQUE constraint (isbn) :
-- ERROR 1062 (23000): Duplicate entry '978-0-13-235088-4' for key 'books.isbn'

-- violation 2: NOT NULL constraint (title) :
-- ERROR 1048 (23000): Column 'title' cannot be null

-- violation 3: CHECK constraint (published_year between 1450 and 2100) :
-- ERROR 3819 (HY000): Check constraint 'books_chk_1' is violated.

-- violation 4: NOT NULL / missing DEFAULT constraint (author_id) :
-- ERROR 1364 (HY000): Field 'author_id' doesn't have a default value


------------------------------------------------------------------------------------------------------------
-- Insert one fully valid row omitting status, and confirm via SELECT that it received DEFAULT 'unrated'
------------------------------------------------------------------------------------------------------------

INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Python Crash Course', 2019, '978-1-59-327928-8', 2);

SELECT * FROM books;
-- +----+---------------------+----------------+-------------------+-----------+---------+
-- | id | title               | published_year | isbn              | author_id | status  |
-- +----+---------------------+----------------+-------------------+-----------+---------+
-- |  1 | Python Crash Course |           2019 | 978-1-59-327928-8 |         2 | unrated |
-- +----+---------------------+----------------+-------------------+-----------+---------+