-- Assignment 1: Transactions (this file also builds the practice data)
DROP DATABASE IF EXISTS library_practice;
CREATE DATABASE library_practice;
USE library_practice;
CREATE TABLE authors (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL, country VARCHAR(50));
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    price DECIMAL(6,2) NOT NULL,
    author_id INT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(id)
);
INSERT INTO authors (name, country) VALUES ('George Orwell', 'UK'), ('Haruki Murakami', 'Japan'), ('J.K. Rowling', 'UK');
INSERT INTO books (title, isbn, price, author_id) VALUES
    ('1984', 'I1', 299, 1), ('Animal Farm', 'I2', 199, 1),
    ('Norwegian Wood', 'I3', 350, 2), ('Kafka on the Shore', 'I4', 420, 2),
    ('Harry Potter', 'I5', 499, 3), ('The Ink Black Heart', 'I6', 550, 3);

-- 1) New author AND first book together: both saved, or neither
START TRANSACTION;
INSERT INTO authors (name, country) VALUES ('Douglas Adams', 'UK');
INSERT INTO books (title, isbn, price, author_id) VALUES ('Hitchhiker''s Guide', 'I7', 250, LAST_INSERT_ID());
SELECT a.name, b.title FROM authors a JOIN books b ON b.author_id = a.id WHERE a.name = 'Douglas Adams';  -- verify, paste output
COMMIT;

-- 2) A batch UPDATE we change our mind about
SELECT id, title, price FROM books;               
START TRANSACTION;
UPDATE books SET price = price + 100;               
SELECT id, title, price FROM books;                  
ROLLBACK;                                            
SELECT id, title, price FROM books;                  

-- Stretch: third insert breaks a rule (duplicate isbn)
START TRANSACTION;
INSERT INTO books (title, isbn, price, author_id) VALUES ('Book A', 'I8', 100, 1);
INSERT INTO books (title, isbn, price, author_id) VALUES ('Book B', 'I9', 100, 1);
INSERT INTO books (title, isbn, price, author_id) VALUES ('Book C', 'I1', 100, 1);   
ROLLBACK;
SELECT title FROM books WHERE title LIKE 'Book %';  
