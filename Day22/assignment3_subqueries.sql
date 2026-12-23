
-- Day 22 - Assignment 3
-- Scalar, Table and FROM-Clause Subqueries

USE library_practice;


-- ==========================================
-- TASK 1: SCALAR SUBQUERY
-- ==========================================

-- Find books priced above the average price
-- of all books.

SELECT id, title, price
FROM books
WHERE price > (
    SELECT AVG(price)
    FROM books
);


-- ==========================================
-- TASK 2: TABLE SUBQUERY USING IN
-- ==========================================

-- Find books written by authors from
-- the United Kingdom.

SELECT b.id, b.title, b.author_id
FROM books AS b
WHERE b.author_id IN (
    SELECT a.id
    FROM authors AS a
    WHERE a.country = 'United Kingdom'
);


-- ==========================================
-- TASK 3: SUBQUERY IN SELECT
-- ==========================================

-- Display every book alongside the overall
-- average book price.

SELECT
    title,
    price,
    (SELECT AVG(price) FROM books) AS overall_avg
FROM books;


-- ==========================================
-- TASK 4: DERIVED TABLE
-- ==========================================

-- Calculate average price per author.
-- Show authors whose average price is above 0.

SELECT
    a.name AS author_name,
    author_prices.avg_price
FROM authors AS a
INNER JOIN (
    SELECT
        author_id,
        AVG(price) AS avg_price
    FROM books
    GROUP BY author_id
) AS author_prices
    ON a.id = author_prices.author_id
WHERE author_prices.avg_price > 0.00;


-- Try this query WITHOUT a derived-table alias.
-- Remove the comment markers and execute separately
-- to observe the error.

-- SELECT author_id, avg_price
-- FROM (
--     SELECT author_id, AVG(price) AS avg_price
--     FROM books
--     GROUP BY author_id
-- )
-- WHERE avg_price > 0.00;


-- Exact MySQL error:
-- Paste the actual error message here.


-- Reflection:
-- A derived table needs an alias because MySQL
-- must identify the temporary result table
-- used by the outer query.
