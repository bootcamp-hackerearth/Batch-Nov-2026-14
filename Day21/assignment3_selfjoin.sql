
-- Day 21 - Assignment 3
-- Self-Join

USE library_practice;


-- 1. Add mentor_id column

ALTER TABLE authors
ADD COLUMN mentor_id INT NULL;


-- Add self-referencing foreign key

ALTER TABLE authors
ADD CONSTRAINT fk_author_mentor
FOREIGN KEY (mentor_id)
REFERENCES authors(id)
ON DELETE SET NULL;


-- 2. Assign mentor relationships

-- George Orwell will be the mentor

SET @mentor_id = (
    SELECT id
    FROM authors
    WHERE name = 'George Orwell'
    LIMIT 1
);


-- Jane Austen and Mark Twain will have George Orwell
-- as their mentor

UPDATE authors
SET mentor_id = @mentor_id
WHERE name IN ('Jane Austen', 'Mark Twain');


-- Check the updated records

SELECT * FROM authors;


-- 3. Self-join with two aliases

SELECT
    mentee.name AS author,
    mentor.name AS mentor
FROM authors AS mentee
LEFT JOIN authors AS mentor
    ON mentee.mentor_id = mentor.id;


-- 4. Attempt WITHOUT aliases

-- Run this query separately to observe the error:

-- SELECT name, name
-- FROM authors
-- JOIN authors
-- ON mentor_id = id;

-- Paste the exact MySQL error received here:
-- Error: [Add the actual error message after execution]


-- Reflection:
-- A self-join uses the same table twice to represent
-- two different roles.
-- Aliases distinguish the author from the mentor.
-- LEFT JOIN is used because some authors may not have
-- a mentor, so their mentor_id will be NULL.
-- INNER JOIN would remove those authors from the result.
