CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;
CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL
);
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    published_year SMALLINT NOT NULL,
    isbn VARCHAR(17) NOT NULL,
    author_id INT NOT NULL,
    rating DECIMAL(4,2)
);
 -- Datatype justifications :
 -- 1. title VARCHAR(100) : Book titles commomly comes between 50-100 characters, 
--  but they barely exceed 100. VARCHAR(100) avoids truncation while only storing actual string bytes.
--  plus a 1-2 byte length prefix, and allows fast indexing unlike TEXT.

--  2. isbn VARCHAR(17) : Standars ISBN-13 identifiers contain 13 digits plus 4 hyphens
--  making exact maximum length of 17 characters. Using VARCHAR(17) also preserves loading zeros and hyphens


---------------------------------------
-- Table Structure of authors and books
---------------------------------------

DESCRIBE authors;
-- +---------+--------------+------+-----+---------+----------------+
-- | Field   | Type         | Null | Key | Default | Extra          |
-- +---------+--------------+------+-----+---------+----------------+
-- | id      | int          | NO   | PRI | NULL    | auto_increment |
-- | name    | varchar(100) | NO   |     | NULL    |                |
-- | country | varchar(100) | NO   |     | NULL    |                |
-- +---------+--------------+------+-----+---------+----------------+

DESCRIBE books;
-- +----------------+--------------+------+-----+---------+----------------+
-- | Field          | Type         | Null | Key | Default | Extra          |
-- +----------------+--------------+------+-----+---------+----------------+
-- | id             | int          | NO   | PRI | NULL    | auto_increment |
-- | title          | varchar(100) | NO   |     | NULL    |                |
-- | published_year | smallint     | NO   |     | NULL    |                |
-- | isbn           | varchar(17)  | NO   |     | NULL    |                |
-- | author_id      | int          | NO   |     | NULL    |                |
-- | rating         | decimal(4,2) | YES  |     | NULL    |                |
-- +----------------+--------------+------+-----+---------+----------------+


---------------------------------------------------------------------------
-- INSERT two authors and three books and confirm the data landed correctly
---------------------------------------------------------------------------
INSERT INTO authors (name, country) VALUES
    ('Robert C. Martin', 'United States'),
    ('Guido van Rossum', 'Netherlands');

INSERT INTO books (title, published_year, isbn, author_id, rating) VALUES
    ('Clean Code', 2008, '978-0-13-235088-4', 1, 8.75),
    ('Clean Architecture', 2017, '978-0-13-449416-6', 1, 8.50),
    ('Python Tutorial & Reference', 1995, '978-0-20-161622-4', 2, 9.10);

SELECT * FROM authors;
-- +----+--------+---------+
-- | id | name   | country |
-- +----+--------+---------+
-- |  1 | Robert | Canada  |
-- |  2 | Adam   | London  |
-- +----+--------+---------+

SELECT * FROM books;
-- +----+-----------------------------+----------------+-------------------+-----------+--------+
-- | id | title                       | published_year | isbn              | author_id | rating |
-- +----+-----------------------------+----------------+-------------------+-----------+--------+
-- |  1 | Clean Code                  |           2008 | 978-0-13-235088-4 |         1 |   8.75 |
-- |  2 | Clean Architecture          |           2017 | 978-0-13-449416-6 |         1 |   8.50 |
-- |  3 | Python Tutorial & Reference |           1995 | 978-0-20-161622-4 |         2 |   9.10 |
-- +----+-----------------------------+----------------+-------------------+-----------+--------+