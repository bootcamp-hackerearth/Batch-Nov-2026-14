-- Assignment 2: SAVEPOINT
USE library_practice;

START TRANSACTION;
INSERT INTO books (title, isbn, price, author_id) VALUES ('Book One', 'S1', 100, 1);
SAVEPOINT after_book1;
INSERT INTO books (title, isbn, price, author_id) VALUES ('Book Two', 'S2', 110, 1);
SAVEPOINT after_book2;
INSERT INTO books (title, isbn, price, author_id) VALUES ('Book Three', 'S1', 120, 1);   -- ERROR: 'S1' already used

ROLLBACK TO SAVEPOINT after_book2;      -- go back to just after book two; books 1 and 2 are kept
INSERT INTO books (title, isbn, price, author_id) VALUES ('Book Three', 'S3', 120, 1);   -- corrected retry
COMMIT;
SELECT title, isbn FROM books WHERE isbn IN ('S1', 'S2', 'S3');   -- all three present

START TRANSACTION;
SAVEPOINT first_point;
INSERT INTO books (title, isbn, price, author_id) VALUES ('Temp A', 'T1', 50, 1);
SAVEPOINT second_point;
INSERT INTO books (title, isbn, price, author_id) VALUES ('Temp B', 'T2', 50, 1);
ROLLBACK TO SAVEPOINT first_point;      
COMMIT;
SELECT title FROM books WHERE title LIKE 'Temp %'; 

