-- Assignment 4: Correlated subqueries
USE library_practice;

-- 1) Books priced above the average of the SAME author's books
SELECT b.title, b.price
FROM books b
WHERE b.price > (SELECT AVG(b2.price) FROM books b2 WHERE b2.author_id = b.author_id);

-- 2) The same question as a derived-table JOIN (same rows)
SELECT b.title, b.price
FROM books b
INNER JOIN (SELECT author_id, AVG(price) AS avg_price FROM books GROUP BY author_id) AS t
        ON t.author_id = b.author_id
WHERE b.price > t.avg_price;

-- 3) My own: authors with more books than the average author has
SELECT a.name
FROM authors a
WHERE (SELECT COUNT(*) FROM books b WHERE b.author_id = a.id)
    > (SELECT AVG(c) FROM (SELECT COUNT(*) AS c FROM books GROUP BY author_id) AS counts);

EXPLAIN SELECT b.title FROM books b WHERE b.price > (SELECT AVG(b2.price) FROM books b2 WHERE b2.author_id = b.author_id);
EXPLAIN SELECT b.title FROM books b JOIN (SELECT author_id, AVG(price) AS avg_price FROM books GROUP BY author_id) t ON t.author_id = b.author_id WHERE b.price > t.avg_price;

