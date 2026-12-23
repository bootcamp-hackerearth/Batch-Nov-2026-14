
-- Day 22 - Assignment 2
-- SAVEPOINT: Partial Rollback

USE library_practice;


-- Get an existing author ID

SET @savepoint_author_id = (
    SELECT MIN(id) FROM authors
);


-- Start transaction

START TRANSACTION;


-- Insert first book

INSERT INTO books (title, published_year, isbn, author_id)
VALUES (
    'Savepoint Book One',
    2023,
    '9782202200002',
    @savepoint_author_id
);

SAVEPOINT after_book_1;


-- Insert second book

INSERT INTO books (title, published_year, isbn, author_id)
VALUES (
    'Savepoint Book Two',
    2024,
    '9782202200003',
    @savepoint_author_id
);

SAVEPOINT after_book_2;


-- Third insert: deliberately use duplicate ISBN
-- This should fail because Book One already has this ISBN.

INSERT INTO books (title, published_year, isbn, author_id)
VALUES (
    'Savepoint Book Three',
    2025,
    '9782202200002',
    @savepoint_author_id
);

-- Expected: Duplicate ISBN error.
-- Record the actual MySQL error here.


-- Return to the checkpoint after Book Two

ROLLBACK TO SAVEPOINT after_book_2;


-- Retry the third insert with a corrected ISBN

INSERT INTO books (title, published_year, isbn, author_id)
VALUES (
    'Savepoint Book Three',
    2025,
    '9782202200004',
    @savepoint_author_id
);

SAVEPOINT after_book_3;


-- Verify all three books before COMMIT

SELECT id, title, isbn, author_id
FROM books
WHERE isbn IN (
    '9782202200002',
    '9782202200003',
    '9782202200004'
);


-- Paste the actual three-row output here as comments.


-- Save all three books

COMMIT;


-- Verify after COMMIT

SELECT id, title, isbn
FROM books
WHERE isbn IN (
    '9782202200002',
    '9782202200003',
    '9782202200004'
);


-- Reflection:
-- ROLLBACK removes all changes made in a transaction.
-- ROLLBACK TO SAVEPOINT only removes changes made
-- after the selected savepoint.
-- The first and second books survive, while the third
-- failed attempt is discarded and can be retried.
