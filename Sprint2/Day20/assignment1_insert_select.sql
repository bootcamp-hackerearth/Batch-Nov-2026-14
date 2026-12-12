CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

-- recreate all the tables from start (for a fresh beginning of primary keys)
DROP TABLE IF EXISTS books_shortlist;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(60) NOT NULL
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year SMALLINT NOT NULL,
    isbn VARCHAR(17) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    CONSTRAINT fk_books_author
        FOREIGN KEY (author_id) REFERENCES authors(id)
        ON DELETE RESTRICT
);


-----------------------------------------------------------------------------------------------
-- Insert 3 authors individually, and 5 books in ONE multi-row INSERT referencing those authors
-----------------------------------------------------------------------------------------------

INSERT INTO authors (name, country) VALUES ('Robert C. Martin', 'United States');
INSERT INTO authors (name, country) VALUES ('Martin Kleppmann', 'United Kingdom');
INSERT INTO authors (name, country) VALUES ('Luciano Ramalho', 'Brazil');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Clean Code', 2008, '978-0-13-235088-4', 1),
    ('Clean Architecture', 2017, '978-0-13-449416-6', 1),
    ('Designing Data-Intensive Applications', 2021, '978-1-44-937332-0', 2),
    ('Fluent Python (2nd Edition)', 2022, '978-1-49-205635-5', 3),
    ('Modern Software Engineering', 2023, '978-0-13-731491-1', 1);


-----------------------------
-- write three select queries
-----------------------------

-- a. All columns explicitly named (not *)
SELECT id, title, published_year, isbn, author_id
FROM books;
-- +----+---------------------------------------+----------------+-------------------+-----------+
-- | id | title                                 | published_year | isbn              | author_id |
-- +----+---------------------------------------+----------------+-------------------+-----------+
-- |  1 | Clean Code                            |           2008 | 978-0-13-235088-4 |         1 |
-- |  2 | Clean Architecture                    |           2017 | 978-0-13-449416-6 |         1 |
-- |  3 | Designing Data-Intensive Applications |           2021 | 978-1-44-937332-0 |         2 |
-- |  4 | Fluent Python (2nd Edition)           |           2022 | 978-1-49-205635-5 |         3 |
-- |  5 | Modern Software Engineering           |           2023 | 978-0-13-731491-1 |         1 |
-- +----+---------------------------------------+----------------+-------------------+-----------+


-- b. With a computed/aliased column (is_recent based on published_year)
SELECT
    id,
    title,
    published_year,
    (published_year > 2020) AS is_recent
FROM books;
-- +----+---------------------------------------+----------------+-----------+
-- | id | title                                 | published_year | is_recent |
-- +----+---------------------------------------+----------------+-----------+
-- |  1 | Clean Code                            |           2008 |         0 |
-- |  2 | Clean Architecture                    |           2017 |         0 |
-- |  3 | Designing Data-Intensive Applications |           2021 |         1 |
-- |  4 | Fluent Python (2nd Edition)           |           2022 |         1 |
-- |  5 | Modern Software Engineering           |           2023 |         1 |
-- +----+---------------------------------------+----------------+-----------+


-- c. Using DISTINCT on a column with repeated values (author_id)
SELECT DISTINCT author_id
FROM books;
-- +-----------+
-- | author_id |
-- +-----------+
-- |         1 |
-- |         2 |
-- |         3 |
-- +-----------+



------------------------------------------------------------------------------------------------------------
-- Create books_shortlist (same structure) and populate via INSERT ... SELECT for books published after 2020
------------------------------------------------------------------------------------------------------------
CREATE TABLE books_shortlist (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year SMALLINT NOT NULL,
    isbn VARCHAR(17) NOT NULL UNIQUE,
    author_id INT NOT NULL
);

INSERT INTO books_shortlist (id, title, published_year, isbn, author_id)
SELECT id, title, published_year, isbn, author_id
FROM books
WHERE published_year > 2020;

-- Verify books_shortlist contains only the 3 books published after 2020
SELECT id, title, published_year, isbn, author_id
FROM books_shortlist;
-- +----+---------------------------------------+----------------+-------------------+-----------+
-- | id | title                                 | published_year | isbn              | author_id |
-- +----+---------------------------------------+----------------+-------------------+-----------+
-- |  3 | Designing Data-Intensive Applications |           2021 | 978-1-44-937332-0 |         2 |
-- |  4 | Fluent Python (2nd Edition)           |           2022 | 978-1-49-205635-5 |         3 |
-- |  5 | Modern Software Engineering           |           2023 | 978-0-13-731491-1 |         1 |
-- +----+---------------------------------------+----------------+-------------------+-----------+