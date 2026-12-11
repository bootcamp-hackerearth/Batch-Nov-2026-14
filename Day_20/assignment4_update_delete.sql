-- Assignment 4: UPDATE and DELETE, SELECT first every time
USE library_practice;

-- 1) single-row price change
SELECT id, title, price FROM books WHERE id = 1;             
UPDATE books SET price = 325.00 WHERE id = 1;
SELECT id, title, price FROM books WHERE id = 1;              

-- 2) multi-column update on one row
SELECT id, price, status FROM books WHERE id = 2;
UPDATE books SET price = 375.00, status = 'classic' WHERE id = 2;
SELECT id, price, status FROM books WHERE id = 2;

-- 3) batch update: every book by author 3
SELECT id, title, price FROM books WHERE author_id = 3;
UPDATE books SET price = price + 50 WHERE author_id = 3;
SELECT id, title, price FROM books WHERE author_id = 3;


CREATE TABLE books_copy AS SELECT * FROM books;
UPDATE books_copy SET price = 0;                             
SELECT id, price FROM books_copy;                             
DROP TABLE books_copy;                                       


SELECT id, title FROM books WHERE published_year < 1960;
DELETE FROM books WHERE published_year < 1960;
SELECT id, title FROM books WHERE published_year < 1960;      


SELECT id, title FROM books WHERE author_id = 2;
DELETE FROM authors WHERE id = 2;                             
SELECT id, title FROM books WHERE author_id = 2;              


UPDATE books SET status = CASE WHEN published_year < 2000 THEN 'classic' ELSE 'modern' END;

