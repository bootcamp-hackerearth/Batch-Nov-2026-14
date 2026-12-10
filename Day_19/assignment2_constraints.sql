-- Assignment 2: Constraints
USE library_practice;
DROP TABLE IF EXISTS books;

CREATE TABLE books (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    title          VARCHAR(200) NOT NULL,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn           VARCHAR(20) NOT NULL UNIQUE,
    status         VARCHAR(20) DEFAULT 'unrated',
    pages          INT CHECK (pages > 0)
);

INSERT INTO books (title, published_year, isbn) VALUES ('1984', 1949, 'ISBN-1');

-- Four bad inserts. Run them one at a time and paste each real error as a comment.
INSERT INTO books (title, published_year, isbn) VALUES ('Copy', 1950, 'ISBN-1');  -- UNIQUE fires (duplicate isbn)
INSERT INTO books (published_year, isbn) VALUES (1950, 'ISBN-2');                 -- NOT NULL fires (missing title)
INSERT INTO books (title, published_year, isbn) VALUES ('Old', 1200, 'ISBN-3');   -- CHECK fires (year 1200)
INSERT INTO books (title, published_year, isbn, pages) VALUES ('Zero', 2000, 'ISBN-4', 0);  -- CHECK fires (pages must be > 0)

-- One valid row without status -> it gets the DEFAULT
INSERT INTO books (title, published_year, isbn) VALUES ('Emma', 1815, 'ISBN-5');
SELECT title, status FROM books;   -- status = 'unrated'

