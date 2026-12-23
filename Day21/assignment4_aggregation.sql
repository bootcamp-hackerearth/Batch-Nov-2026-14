
-- Day 21 - Assignment 4
-- Aggregation, GROUP BY and HAVING

USE library_practice;


-- ==========================================
-- TASK 1: AGGREGATE FUNCTIONS
-- ==========================================


-- 1. Total number of books

SELECT COUNT(*) AS total_books
FROM books;


-- 2. Average rating across all reviews

SELECT AVG(rating) AS average_rating
FROM reviews;


-- 3. Earliest and latest published year

SELECT
    MIN(published_year) AS earliest_year,
    MAX(published_year) AS latest_year
FROM books;


-- 4. Add a NULL rating for testing

INSERT INTO reviews (book_id, rating)
SELECT id, NULL
FROM books
ORDER BY id
LIMIT 1;


-- Compare COUNT(*) and COUNT(rating)

SELECT
    COUNT(*) AS total_reviews,
    COUNT(rating) AS rated_reviews
FROM reviews;


-- COUNT(*) counts all rows.
-- COUNT(rating) counts only non-NULL ratings.
-- Therefore, the counts differ when NULL ratings exist.


-- ==========================================
-- TASK 2: GROUP BY AND HAVING
-- ==========================================


-- 1. Book count and average publication year
-- for each author

SELECT
    a.name AS author_name,
    COUNT(b.id) AS book_count,
    AVG(b.published_year) AS avg_published_year
FROM authors AS a
INNER JOIN books AS b
    ON a.id = b.author_id
GROUP BY a.id, a.name;


-- 2. Authors with more than one book


-- Incorrect approach: WHERE with aggregate

-- Run separately to observe the error:

-- SELECT
--     a.name,
--     COUNT(b.id) AS book_count
-- FROM authors AS a
-- INNER JOIN books AS b
--     ON a.id = b.author_id
-- WHERE COUNT(b.id) > 1
-- GROUP BY a.id, a.name;

-- Paste the actual MySQL error here:
-- Error: [Add actual error message]


-- Correct approach: HAVING

SELECT
    a.name AS author_name,
    COUNT(b.id) AS book_count
FROM authors AS a
INNER JOIN books AS b
    ON a.id = b.author_id
GROUP BY a.id, a.name
HAVING COUNT(b.id) > 1;


-- 3. Combine WHERE, GROUP BY, HAVING and ORDER BY

SELECT
    a.name AS author_name,
    COUNT(b.id) AS book_count
FROM authors AS a
INNER JOIN books AS b
    ON a.id = b.author_id
WHERE b.published_year > 2000
GROUP BY a.id, a.name
HAVING COUNT(b.id) >= 2
ORDER BY book_count DESC;


-- Reflection:
-- WHERE filters individual books before grouping.
-- GROUP BY groups books according to their authors.
-- HAVING filters authors based on their book count.
-- ORDER BY sorts the final results by book count
-- in descending order.
