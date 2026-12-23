
-- Day 21 - Assignment 2
-- LEFT JOIN and RIGHT JOIN

USE library_practice;


-- 1. LEFT JOIN
-- Every book appears, whether reviewed or not

SELECT
    b.title AS book_title,
    r.rating
FROM books AS b
LEFT JOIN reviews AS r
    ON b.id = r.book_id;


-- Compare row count with Assignment 1

SELECT COUNT(*) AS left_join_count
FROM books AS b
LEFT JOIN reviews AS r
    ON b.id = r.book_id;


-- 2. Find books with ZERO reviews

SELECT
    b.id,
    b.title AS book_title
FROM books AS b
LEFT JOIN reviews AS r
    ON b.id = r.book_id
WHERE r.id IS NULL;


-- 3. RIGHT JOIN version

SELECT
    b.title AS book_title,
    r.rating
FROM reviews AS r
RIGHT JOIN books AS b
    ON r.book_id = b.id;


-- Equivalent LEFT JOIN version
-- Tables are swapped

SELECT
    b.title AS book_title,
    r.rating
FROM books AS b
LEFT JOIN reviews AS r
    ON b.id = r.book_id;


-- Reflection:
-- INNER JOIN cannot show books without reviews because
-- unmatched records are removed.
-- LEFT JOIN keeps every book and fills review columns
-- with NULL when no review exists.
-- RIGHT JOIN produces the same result as LEFT JOIN
-- when the table order is swapped.
