
-- Day 20 - Assignment 1
-- INSERT and SELECT Basics

USE library_practice;


-- 1. Insert three authors individually

INSERT INTO authors (name, country)
VALUES ('George Orwell', 'United Kingdom');

SET @author1 = LAST_INSERT_ID();

INSERT INTO authors (name, country)
VALUES ('Jane Austen', 'United Kingdom');

SET @author2 = LAST_INSERT_ID();

INSERT INTO authors (name, country)
VALUES ('Mark Twain', 'United States');

SET @author3 = LAST_INSERT_ID();


-- 2. Insert five books in one statement

INSERT INTO books (title, published_year, isbn, author_id, status, publisher)
VALUES
('Animal Farm', 1945, '9781000000001', @author1, 'unrated', 'Practice Press'),
('1984', 1949, '9781000000002', @author1, 'unrated', 'Practice Press'),
('Pride and Prejudice', 2021, '9781000000003', @author2, 'unrated', 'Practice Press'),
('Emma', 2022, '9781000000004', @author2, 'unrated', 'Practice Press'),
('Adventures of Tom Sawyer', 1876, '9781000000005', @author3, 'unrated', 'Practice Press');


-- 3. SELECT with explicitly named columns

SELECT id, title, published_year, isbn, author_id
FROM books;


-- SELECT with a computed and aliased column

SELECT title, published_year,
       published_year >= 2020 AS is_recent
FROM books;


-- DISTINCT on repeated author IDs

SELECT DISTINCT author_id
FROM books;


-- 4. Create shortlist table and copy recent books

DROP TABLE IF EXISTS books_shortlist;

CREATE TABLE books_shortlist LIKE books;

INSERT INTO books_shortlist
SELECT *
FROM books
WHERE published_year > 2020;


-- Verify shortlist

SELECT * FROM books_shortlist;


-- Reflection:
-- Five books in one INSERT statement reduce the number
-- of database requests compared with five separate INSERTs.
-- This saves communication overhead between the application
-- and database.
