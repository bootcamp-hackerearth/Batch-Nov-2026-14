
-- Day 20 - Assignment 4
-- UPDATE and DELETE Safely

USE library_practice;


-- Add price column for the price update task

ALTER TABLE books
ADD COLUMN price DECIMAL(8,2) DEFAULT 0.00;


-- ==========================================
-- TASK 1: UPDATE
-- ==========================================


-- UPDATE 1: Single-row price change

-- STEP 1: SELECT before UPDATE

SELECT * FROM books
WHERE isbn = '9781000000001';

-- STEP 2: UPDATE

UPDATE books
SET price = 499.00
WHERE isbn = '9781000000001';

-- STEP 3: SELECT after UPDATE

SELECT * FROM books
WHERE isbn = '9781000000001';

-- Output comments:
-- Before: Record with original price.
-- After: Price updated to 499.00.


-- UPDATE 2: Multiple columns on one row

-- STEP 1: SELECT before UPDATE

SELECT * FROM books
WHERE isbn = '9781000000002';

-- STEP 2: UPDATE

UPDATE books
SET title = '1984 - Revised Edition',
    publisher = 'Updated Press'
WHERE isbn = '9781000000002';

-- STEP 3: SELECT after UPDATE

SELECT * FROM books
WHERE isbn = '9781000000002';

-- Output comments:
-- Before: Original title and publisher.
-- After: Updated title and publisher.


-- UPDATE 3: Update multiple rows

-- STEP 1: SELECT before UPDATE

SELECT * FROM books
WHERE published_year < 2000;

-- STEP 2: UPDATE

UPDATE books
SET status = 'classic'
WHERE published_year < 2000;

-- STEP 3: SELECT after UPDATE

SELECT * FROM books
WHERE published_year < 2000;

-- Output comments:
-- Before: Books published before 2000.
-- After: Their status is classic.


-- TEST: Unsafe UPDATE on a practice copy only

-- Create a separate copy

DROP TABLE IF EXISTS books_safety_copy;

CREATE TABLE books_safety_copy LIKE books;

INSERT INTO books_safety_copy
SELECT * FROM books;

-- Check copied records

SELECT * FROM books_safety_copy;

-- Deliberately update every row in the COPY

UPDATE books_safety_copy
SET price = 0
WHERE 1 = 1;

-- Verify the result

SELECT * FROM books_safety_copy;

-- Restore by dropping the practice copy

DROP TABLE books_safety_copy;


-- ==========================================
-- TASK 2: DELETE
-- ==========================================


-- DELETE 1: Delete one book

-- STEP 1: SELECT before DELETE

SELECT * FROM books
WHERE isbn = '9781000000005';

-- STEP 2: DELETE

DELETE FROM books
WHERE isbn = '9781000000005';

-- STEP 3: SELECT after DELETE

SELECT * FROM books
WHERE isbn = '9781000000005';

-- Output comments:
-- Before: One matching book exists.
-- After: 0 rows returned.


-- DELETE 2: Test foreign key RESTRICT

-- Check the author first

SELECT * FROM authors
WHERE name = 'J.K. Rowling';

-- Check the associated books

SELECT * FROM books
WHERE author_id = (
    SELECT id FROM authors
    WHERE name = 'J.K. Rowling'
);

-- Attempt to delete the author

DELETE FROM authors
WHERE name = 'J.K. Rowling';

-- Expected result:
-- Error Code 1451.
-- Cannot delete parent row because books reference the author.
-- ON DELETE RESTRICT blocks the deletion.


-- Verify author still exists

SELECT * FROM authors
WHERE name = 'J.K. Rowling';

-- Verify associated books still exist

SELECT * FROM books
WHERE author_id = (
    SELECT id FROM authors
    WHERE name = 'J.K. Rowling'
);


-- Reflection:
-- Before every UPDATE or DELETE, I will run a SELECT
-- using exactly the same WHERE condition.
-- I will verify that only the intended records are selected.
-- Then I will execute the UPDATE or DELETE and run SELECT
-- again to confirm the result.
