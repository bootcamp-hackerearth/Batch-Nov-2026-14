-- Assignment 3: Subqueries
USE library_practice;

-- 1) Scalar subquery: books priced above the overall average
SELECT title, price FROM books WHERE price > (SELECT AVG(price) FROM books);

-- 2) Table subquery with IN: books by UK authors
SELECT title FROM books WHERE author_id IN (SELECT id FROM authors WHERE country = 'UK');

-- 3) SELECT-list subquery: every price next to the overall average
SELECT title, price, (SELECT AVG(price) FROM books) AS overall_avg FROM books;

-- 4) Derived table (FROM subquery): average price per author, then filter above 300
SELECT t.author_id, t.avg_price
FROM (SELECT author_id, AVG(price) AS avg_price FROM books GROUP BY author_id) AS t
WHERE t.avg_price > 300;


SELECT avg_price FROM (SELECT AVG(price) AS avg_price FROM books); 

SELECT b.title FROM books b INNER JOIN authors a ON b.author_id = a.id WHERE a.country = 'UK';
