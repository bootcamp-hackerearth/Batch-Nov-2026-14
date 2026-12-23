
-- Day 22 - Assignment 4
-- Correlated Subqueries

USE library_practice;


-- ==========================================
-- TASK 1: CORRELATED SUBQUERY
-- ==========================================

-- Find books priced above the average price
-- of books written by the SAME author.

SELECT
    b.id,
    b.title,
    b.author_id,
    b.price
FROM books AS b
WHERE b.price > (
    SELECT AVG(b2.price)
    FROM books AS b2
    WHERE b2.author_id = b.author_id
)
ORDER BY b.id;


-- ==========================================
-- TASK 2: EQUIVALENT DERIVED-TABLE JOIN
-- ==========================================

-- Calculate average price for each author
-- and compare each book against that average.

SELECT
    b.id,
    b.title,
    b.author_id,
    b.price
FROM books AS b
INNER JOIN (
    SELECT
        author_id,
        AVG(price) AS avg_price
    FROM books
    GROUP BY author_id
) AS author_prices
    ON b.author_id = author_prices.author_id
WHERE b.price > author_prices.avg_price
ORDER BY b.id;


-- Both queries should return the same records.
-- Compare their outputs after executing them.


-- ==========================================
-- TASK 3: ANOTHER CORRELATED SUBQUERY
-- ==========================================

-- Find authors who have more books than
-- the average number of books per author.

SELECT
    a.id,
    a.name
FROM authors AS a
WHERE (
    SELECT COUNT(*)
    FROM books AS b
    WHERE b.author_id = a.id
) > (
    SELECT AVG(author_book_count)
    FROM (
        SELECT COUNT(*) AS author_book_count
        FROM books
        GROUP BY author_id
    ) AS author_counts
);


-- Reflection:
-- The inner query depends on the author_id of
-- the current book being checked.
-- Because the author_id changes for different
-- books, the inner query cannot produce one
-- fixed result independently.
-- It calculates the average for the current
-- book's own author.
