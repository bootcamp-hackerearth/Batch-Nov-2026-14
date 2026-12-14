-- Assignment 1: INNER JOIN (this file also builds the practice data)
DROP DATABASE IF EXISTS library_practice;
CREATE DATABASE library_practice;
USE library_practice;

CREATE TABLE authors (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL);
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    author_id INT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(id)
);
CREATE TABLE reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    rating INT,                          -- can be NULL (used in Assignment 4)
    FOREIGN KEY (book_id) REFERENCES books(id)
);

INSERT INTO authors (name) VALUES ('George Orwell'), ('Haruki Murakami'), ('J.K. Rowling'), ('Douglas Adams');
INSERT INTO books (title, published_year, author_id) VALUES
    ('1984', 1949, 1), ('Animal Farm', 1945, 1),
    ('Norwegian Wood', 1987, 2), ('Kafka on the Shore', 2002, 2), ('1Q84', 2009, 2),
    ('Harry Potter', 1997, 3), ('The Casual Vacancy', 2012, 3), ('The Ink Black Heart', 2022, 3);
INSERT INTO reviews (book_id, rating) VALUES (1, 5), (1, 4), (3, NULL), (4, 3), (6, 5), (6, 4);

-- 1) two-table join: book title beside author name
SELECT b.title, a.name AS author FROM books b INNER JOIN authors a ON b.author_id = a.id;

-- 2) three-table join: authors -> books -> reviews
SELECT a.name AS author, b.title, r.rating
FROM authors a
INNER JOIN books b ON b.author_id = a.id
INNER JOIN reviews r ON r.book_id = b.id;

-- 3) compare row counts
SELECT COUNT(*) FROM books;   -- 8 books



SELECT b.title, EXISTS (SELECT 1 FROM reviews r WHERE r.book_id = b.id) AS has_reviews FROM books b;
