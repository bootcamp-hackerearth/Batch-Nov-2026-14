-- Assignment 4: Aggregates, GROUP BY, HAVING
USE library_practice;

-- Task 1: whole-table aggregates
SELECT COUNT(*) AS total_books FROM books;
SELECT AVG(rating) AS avg_rating FROM reviews;
SELECT MIN(published_year) AS earliest, MAX(published_year) AS latest FROM books;
SELECT COUNT(*) AS all_rows, COUNT(rating) AS rated_rows FROM reviews;

-- Task 2: per-author summary
SELECT a.name, COUNT(*) AS book_count, AVG(b.published_year) AS avg_published_year
FROM authors a INNER JOIN books b ON b.author_id = a.id
GROUP BY a.id, a.name;

SELECT a.name, COUNT(*) AS book_count 
FROM authors a 
INNER JOIN books b ON b.author_id = a.id
WHERE COUNT(*) > 1 GROUP BY a.id, a.name;


SELECT a.name, COUNT(*) AS book_count 
FROM authors a 
INNER JOIN books b ON b.author_id = a.id
GROUP BY a.id, a.name HAVING COUNT(*) > 1;


SELECT a.name, COUNT(*) AS book_count
FROM authors a INNER JOIN books b ON b.author_id = a.id
WHERE b.published_year > 2000
GROUP BY a.id, a.name
HAVING COUNT(*) >= 2
ORDER BY book_count DESC;


SELECT a.name, COUNT(*) AS review_count
FROM authors a JOIN books b ON b.author_id = a.id JOIN reviews r ON r.book_id = b.id
GROUP BY a.id, a.name HAVING AVG(r.rating) > 4;
