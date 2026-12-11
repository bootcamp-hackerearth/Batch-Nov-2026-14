-- Assignment 2: WHERE
USE library_practice;

SELECT title FROM books WHERE published_year > 2015;                  
SELECT title FROM books WHERE published_year BETWEEN 1980 AND 2000;   
SELECT title FROM books WHERE author_id IN (1, 2, 3);                 
SELECT title FROM books WHERE title LIKE 'N%';                        

-- The NULL trap: status is NULL for some books
SELECT title FROM books WHERE status = NULL;     
SELECT title FROM books WHERE status IS NULL;    

-- AND / OR with parentheses
SELECT title FROM books WHERE (author_id = 2 OR author_id = 3) AND published_year > 2000;

-- Stretch: BETWEEN + IN + LIKE together
SELECT title FROM books
WHERE published_year BETWEEN 1980 AND 2025 AND (author_id IN (2, 3) OR title LIKE 'H%');
