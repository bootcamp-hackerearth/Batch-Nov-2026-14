-- Assignment 3: Foreign keys
USE library_practice;
DROP TABLE IF EXISTS books;

CREATE TABLE books (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    title          VARCHAR(200) NOT NULL,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn           VARCHAR(20) NOT NULL UNIQUE,
    author_id      INT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(id) ON DELETE RESTRICT
);
-- Why RESTRICT: books should not silently vanish if an author is deleted.
-- Someone must delete or reassign the books first, on purpose.

INSERT INTO books (title, published_year, isbn, author_id) VALUES ('1984', 1949, 'ISBN-1', 1);

-- Non-existent author -> foreign key error (paste the exact message here)
INSERT INTO books (title, published_year, isbn, author_id) VALUES ('Ghost', 2000, 'ISBN-2', 99);

-- Delete an author who has books -> RESTRICT blocks it (paste the error)
DELETE FROM authors WHERE id = 1;
SELECT * FROM books;   -- the book is still there

