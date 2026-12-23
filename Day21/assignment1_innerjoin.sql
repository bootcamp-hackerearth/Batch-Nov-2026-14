
-- Day 21 - Assignment 1
-- INNER JOIN

USE library_practice;


-- 1. Join books and authors

SELECT
    b.title AS book_title,
    a.name AS author_name
FROM books AS b
INNER JOIN authors AS a
    ON b.author_id = a.id;


-- 2. Create reviews table

CREATE TABLE IF NOT EXISTS reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT,
    rating INT,
    FOREIGN KEY (book_id) REFERENCES books(id)
);


-- Insert three reviews for existing books
-- Some books will intentionally have no reviews

INSERT INTO reviews (book_id, rating)
SELECT id, 5 FROM books ORDER BY id LIMIT 1;

INSERT INTO reviews (book_id, rating)
SELECT id, 4 FROM books ORDER BY id LIMIT 1 OFFSET 1;

INSERT INTO reviews (book_id, rating)
SELECT id, 3 FROM books ORDER BY id LIMIT 1 OFFSET 2;


-- Check inserted reviews

SELECT * FROM reviews;


-- 3. Three-table INNER JOIN
-- Authors -> Books -> Reviews

SELECT
    a.name AS author_name,
    b.title AS book_title,
    r.rating
FROM authors AS a
INNER JOIN books AS b
    ON a.id = b.author_id
INNER JOIN reviews AS r
    ON b.id = r.book_id;


-- 4. Compare row counts

-- Number of rows in the three-table JOIN

SELECT COUNT(*) AS joined_row_count
FROM authors AS a
INNER JOIN books AS b
    ON a.id = b.author_id
INNER JOIN reviews AS r
    ON b.id = r.book_id;


-- Total number of books

SELECT COUNT(*) AS total_books
FROM books;


-- Reflection:
-- INNER JOIN returns only records that have matching
-- records in all joined tables.
-- Books without reviews are excluded from the result.
-- Therefore, the JOIN row count may be smaller than
-- the total book count.
-- Multiple reviews for one book can also increase
-- the JOIN row count.
