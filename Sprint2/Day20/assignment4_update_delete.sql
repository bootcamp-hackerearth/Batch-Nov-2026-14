-- task1 
USE library_practice;

-- add a price column to books so we can perform single row, multi row and batch updates
ALTER TABLE books
ADD COLUMN price DECIMAL(8, 2) NOT NULL DEFAULT 500.00;
UPDATE books SET price = 650.00 WHERE id = 1;
UPDATE books SET price = 700.00 WHERE id = 2;
UPDATE books SET price = 850.00 WHERE id = 3;
UPDATE books SET price = 900.00 WHERE id = 4;
UPDATE books SET price = 600.00 WHERE id = 5;


-------------------------------------------------------------------
-- three separate updates (select before -> update -> select after)
-------------------------------------------------------------------

-- a. single-row price change --
-- before : 
SELECT id, title, price FROM books WHERE id = 1;
-- output before :
-- +----+------------+--------+
-- | id | title      | price  |
-- +----+------------+--------+
-- |  1 | Clean Code | 650.00 |
-- +----+------------+--------+

UPDATE books
SET price = 725.00
WHERE id = 1;

-- after : 
SELECT id, title, price FROM books WHERE id = 1;
-- +----+------------+--------+
-- | id | title      | price  |
-- +----+------------+--------+
-- |  1 | Clean Code | 725.00 |
-- +----+------------+--------+

-- b. multi-column update on one row --
-- before :
SELECT id, title, price FROM books WHERE id = 2;
-- +----+--------------------+--------+
-- | id | title              | price  |
-- +----+--------------------+--------+
-- |  2 | Clean Architecture | 700.00 |
-- +----+--------------------+--------+

UPDATE books
SET title = 'Clean Architecture (Updated)', 
    price = 750.00
WHERE id = 2;

-- after
SELECT id, title, price FROM books WHERE id = 2;
-- +----+------------------------------+--------+
-- | id | title                        | price  |
-- +----+------------------------------+--------+
-- |  2 | Clean Architecture (Updated) | 750.00 |
-- +----+------------------------------+--------+

-- c. batch update affecting several rows via WHERE
-- before :
SELECT id, title, published_year, price FROM books WHERE published_year > 2020;
-- +----+---------------------------------------+----------------+--------+
-- | id | title                                 | published_year | price  |
-- +----+---------------------------------------+----------------+--------+
-- |  3 | Designing Data-Intensive Applications |           2021 | 850.00 |
-- |  4 | Fluent Python (2nd Edition)           |           2022 | 900.00 |
-- |  5 | Modern Software Engineering           |           2023 | 600.00 |
-- +----+---------------------------------------+----------------+--------+

UPDATE books
SET price = price + 50.00
WHERE published_year > 2020;

-- after :
SELECT id, title, published_year, price FROM books WHERE published_year > 2020;
-- +----+---------------------------------------+----------------+--------+
-- | id | title                                 | published_year | price  |
-- +----+---------------------------------------+----------------+--------+
-- |  3 | Designing Data-Intensive Applications |           2021 | 900.00 |
-- |  4 | Fluent Python (2nd Edition)           |           2022 | 950.00 |
-- |  5 | Modern Software Engineering           |           2023 | 650.00 |
-- +----+---------------------------------------+----------------+--------+


---------------------------------------------------------
-- dangerous update on a copy table (books_practice_copy)
---------------------------------------------------------

DROP TABLE IF EXISTS books_practice_copy;
CREATE TABLE books_practice_copy AS SELECT * FROM books;

-- checking before dangerous update
SELECT id, title, price FROM books_practice_copy;
-- +----+---------------------------------------+--------+
-- | id | title                                 | price  |
-- +----+---------------------------------------+--------+
-- |  1 | Clean Code                            | 725.00 |
-- |  2 | Clean Architecture (Updated)          | 750.00 |
-- |  3 | Designing Data-Intensive Applications | 900.00 |
-- |  4 | Fluent Python (2nd Edition)           | 950.00 |
-- |  5 | Modern Software Engineering           | 650.00 |
-- +----+---------------------------------------+--------+


--------------------------------------------------------
-- attempt UPDATE with WHERE 1=1 on the copy table only!
--------------------------------------------------------

UPDATE books_practice_copy
SET price = 0.00
WHERE 1 = 1;

SELECT id, title, price FROM books_practice_copy;
-- +----+---------------------------------------+-------+
-- | id | title                                 | price |
-- +----+---------------------------------------+-------+
-- |  1 | Clean Code                            |  0.00 |
-- |  2 | Clean Architecture (Updated)          |  0.00 |
-- |  3 | Designing Data-Intensive Applications |  0.00 |
-- |  4 | Fluent Python (2nd Edition)           |  0.00 |
-- |  5 | Modern Software Engineering           |  0.00 |
-- +----+---------------------------------------+-------+

DROP TABLE IF EXISTS books_practice_copy;


-- Cautionary Comment (Task 1.2) 
/* 
What happened when running 'UPDATE books_practice_copy SET price = 0.00 WHERE 1=1' :
  MySQL executed the update across ALL 5 ROWS because `1=1` is always TRUE, wiping out every book's distinct price to `0.00` with
  no built-in undo! Always verify targets with `SELECT` first and wrap risky changes in a transaction.
*/



-- task2
----------------------------------------------
-- select and then delete a small set of rows
----------------------------------------------

-- before :
SELECT id, title, published_year, author_id
FROM books
WHERE published_year < 2015;
-- +----+------------+----------------+-----------+
-- | id | title      | published_year | author_id |
-- +----+------------+----------------+-----------+
-- |  1 | Clean Code |           2008 |         1 |
-- +----+------------+----------------+-----------+

DELETE FROM books
WHERE published_year < 2015;

-- after :
SELECT id, title, published_year, author_id
FROM books
WHERE published_year < 2015;
-- Empty set (0.00 sec)

-- Confirm remaining books in the table:
SELECT id, title, published_year, author_id
FROM books;
-- +----+---------------------------------------+----------------+-----------+
-- | id | title                                 | published_year | author_id |
-- +----+---------------------------------------+----------------+-----------+
-- |  2 | Clean Architecture (Updated)          |           2017 |         1 |
-- |  3 | Designing Data-Intensive Applications |           2021 |         2 |
-- |  4 | Fluent Python (2nd Edition)           |           2022 |         3 |
-- |  5 | Modern Software Engineering           |           2023 |         1 |
-- +----+---------------------------------------+----------------+-----------+


------------------------------------------------------------------------------
-- attempting to delete a parent row that still has child books referencing it
------------------------------------------------------------------------------

DELETE FROM authors
WHERE id = 1;
/*
ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails 
(`library_practice`.`books`, CONSTRAINT `fk_books_author` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)
*/

-- confirm via SELECT what happened to the parent author and child books
SELECT * FROM authors WHERE id = 1;
-- +----+------------------+---------------+
-- | id | name             | country       |
-- +----+------------------+---------------+
-- |  1 | Robert C. Martin | United States |
-- +----+------------------+---------------+

SELECT * FROM books WHERE author_id = 1;
-- +----+------------------------------+----------------+-------------------+-----------+------------------------------------------+--------+
-- | id | title                        | published_year | isbn              | author_id | notes                                    | price  |
-- +----+------------------------------+----------------+-------------------+-----------+------------------------------------------+--------+
-- |  2 | Clean Architecture (Updated) |           2017 | 978-0-13-449416-6 |         1 | Essential reading for clean architecture | 750.00 |
-- |  5 | Modern Software Engineering  |           2023 | 978-0-13-731491-1 |         1 | NULL                                     | 650.00 |
-- +----+------------------------------+----------------+-------------------+-----------+------------------------------------------+--------+