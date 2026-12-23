
-- Day 20 - Assignment 2
-- WHERE: Filtering Precisely

USE library_practice;


-- Add a nullable column for NULL testing

ALTER TABLE books
ADD COLUMN notes VARCHAR(100) NULL;


-- 1. Comparison filter
-- Books published after 2015

SELECT *
FROM books
WHERE published_year > 2015;


-- 2. BETWEEN filter
-- Books published between 1980 and 2020

SELECT *
FROM books
WHERE published_year BETWEEN 1980 AND 2020;


-- 3. IN filter
-- Books belonging to three author IDs

SELECT *
FROM books
WHERE author_id IN (1, 2, 3);


-- 4. LIKE filter
-- Books whose titles start with A

SELECT *
FROM books
WHERE title LIKE 'A%';


-- 5. NULL comparison

-- Incorrect query: returns zero rows

SELECT *
FROM books
WHERE notes = NULL;

-- Result: 0 rows returned.


-- Correct query

SELECT *
FROM books
WHERE notes IS NULL;

-- Result: rows with NULL notes are returned.


-- 6. Combined AND / OR filter

SELECT *
FROM books
WHERE (published_year > 2015 AND author_id IN (1, 2, 3))
OR title LIKE 'A%';


-- Reflection:
-- In Python, I could filter books using a list comprehension
-- with conditions such as book.published_year > 2015.
-- SQL WHERE performs the same filtering directly in the database.
-- SQL is clearer when working with database records.
