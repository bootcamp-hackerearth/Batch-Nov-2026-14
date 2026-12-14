-- Assignment 2: LEFT JOIN
USE library_practice;

-- 1) every book, reviewed or not
SELECT b.title, r.rating FROM books b LEFT JOIN reviews r ON r.book_id = b.id;


-- 2) ONLY books with zero reviews
SELECT b.title FROM books b LEFT JOIN reviews r ON r.book_id = b.id WHERE r.id IS NULL;

-- 3) RIGHT JOIN, then the same thing as a LEFT JOIN with the tables swapped
SELECT b.title, r.rating FROM reviews r RIGHT JOIN books b ON r.book_id = b.id;
SELECT b.title, r.rating FROM books b LEFT JOIN reviews r ON r.book_id = b.id; 


SELECT a.name, b.title, r.rating
FROM authors a
LEFT JOIN books b ON b.author_id = a.id
LEFT JOIN reviews r ON r.book_id = b.id;   -
