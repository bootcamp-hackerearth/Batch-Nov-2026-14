
-- Day 20 - Assignment 3
-- ORDER BY, LIMIT and OFFSET

USE library_practice;


-- 1. Sort by published year DESC
-- Title ASC is used as a tiebreaker

SELECT id, title, published_year
FROM books
ORDER BY published_year DESC, title ASC;


-- 2. Pagination
-- Two books per page


-- PAGE 1
-- OFFSET = (1 - 1) * 2 = 0

SELECT id, title, published_year
FROM books
ORDER BY id
LIMIT 2 OFFSET 0;


-- PAGE 2
-- OFFSET = (2 - 1) * 2 = 2

SELECT id, title, published_year
FROM books
ORDER BY id
LIMIT 2 OFFSET 2;


-- PAGE 3
-- OFFSET = (3 - 1) * 2 = 4

SELECT id, title, published_year
FROM books
ORDER BY id
LIMIT 2 OFFSET 4;


-- 3. Filtering, sorting and pagination together

-- Books published after 2015
-- Ordered by year descending
-- Page 1 with 3 books

SELECT id, title, published_year
FROM books
WHERE published_year > 2015
ORDER BY published_year DESC, id ASC
LIMIT 3 OFFSET 0;


-- Reflection:
-- OFFSET means the number of records to skip before
-- retrieving the required page.
--
-- Formula:
-- OFFSET = (page - 1) * per_page
--
-- For page 3 and per_page 4:
-- OFFSET = (3 - 1) * 4 = 8
