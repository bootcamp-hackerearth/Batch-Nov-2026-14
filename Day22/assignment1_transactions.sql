
-- Day 22 - Assignment 1
-- Transactions: COMMIT and ROLLBACK

USE library_practice;


-- ==========================================
-- TASK 1: INSERT AUTHOR AND BOOK
-- ==========================================

START TRANSACTION;

-- Insert a new author

INSERT INTO authors (name, country)
VALUES ('Day22 Transaction Author', 'India');

SET @new_author_id = LAST_INSERT_ID();


-- Insert the author's first book

INSERT INTO books (title, published_year, isbn, author_id)
VALUES (
    'Day22 Transaction Book',
    2026,
    '9782202200001',
    @new_author_id
);


-- Verify the author before COMMIT

SELECT *
FROM authors
WHERE id = @new_author_id;


-- Verify the book before COMMIT

SELECT *
FROM books
WHERE isbn = '9782202200001';


-- COMMIT makes both inserts permanent

COMMIT;


-- Output comments:
-- Paste the actual author SELECT output here.
-- Paste the actual book SELECT output here.


-- ==========================================
-- TASK 2: UPDATE AND ROLLBACK
-- ==========================================

-- Check original prices

SELECT id, title, price
FROM books
WHERE id > 0
ORDER BY id;

-- Paste the before-transaction output here as comments.


START TRANSACTION;


-- Increase the prices of all books

UPDATE books
SET price = price + 10.00
WHERE id > 0;


-- Verify the changed prices INSIDE transaction

SELECT id, title, price
FROM books
WHERE id > 0
ORDER BY id;

-- Paste the before-ROLLBACK output here as comments.


-- Undo the price changes

ROLLBACK;


-- Verify that original prices are restored

SELECT id, title, price
FROM books
WHERE id > 0
ORDER BY id;

-- Paste the after-ROLLBACK output here as comments.


-- Reflection:
-- A transaction allows changes to be undone using ROLLBACK
-- before they are committed.
-- This reduces the risk of permanent mistakes.
-- However, after COMMIT, ROLLBACK cannot undo the changes.
-- We should still verify our data before committing.
