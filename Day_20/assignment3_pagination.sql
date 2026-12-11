-- Assignment 3: ORDER BY, LIMIT, OFFSET
USE library_practice;

SELECT id, title, published_year FROM books ORDER BY published_year DESC, title ASC;


SELECT id, title FROM books ORDER BY id LIMIT 2 OFFSET 0;

SELECT id, title FROM books ORDER BY id LIMIT 2 OFFSET 2;

SELECT id, title FROM books ORDER BY id LIMIT 2 OFFSET 4;


SELECT id, title, published_year FROM books
WHERE published_year > 2015
ORDER BY published_year DESC
LIMIT 3 OFFSET 0;

SELECT id, title, published_year FROM books ORDER BY published_year DESC, id ASC LIMIT 2 OFFSET 0;
