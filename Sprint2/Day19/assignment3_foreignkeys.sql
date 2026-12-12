USE library_practice;
-- Drop if the tables already exists for a fresh start
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;
CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(60) NOT NULL
);

-------------------------------------------------------------------------------------------------------
-- Recreate books with author_id INT NOT NULL and FOREIGN KEY REFERENCES authors(id) ON DELETE RESTRICT
-------------------------------------------------------------------------------------------------------
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year SMALLINT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn VARCHAR(17) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'unrated',
    CONSTRAINT fk_books_author
        FOREIGN KEY (author_id) REFERENCES authors(id)
        ON DELETE RESTRICT
);

/* --- Justification for ON DELETE RESTRICT 
In a library catalog system, books represent physical or cataloged inventory that exists
independently even if an author record is being removed or cleaned up. Using ON DELETE RESTRICT
prevents accidental deletion of an author who still has books linked to them—forcing an admin
to either reassign those books to another author or explicitly remove the books first rather
than silently wiping out library inventory.
*/

-- Seed valid authors and books
INSERT INTO authors (name, country) VALUES
    ('Robert C. Martin', 'United States'),
    ('Guido van Rossum', 'Netherlands');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Clean Code', 2008, '978-0-13-235088-4', 1),
    ('Clean Architecture', 2017, '978-0-13-449416-6', 1),
    ('Python Crash Course', 2019, '978-1-59-327928-8', 2);

---------------------------------------------------------------------
-- Attempt to insert a book with a non-existent author_id (e.g., 999)
---------------------------------------------------------------------
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Ghost Book', 2023, '978-0-00-000999-9', 999);

-- error obtained while inserting book with non_existant author_id
-- ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails 
-- (`library_practice`.`books`, CONSTRAINT `fk_books_author` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)


------------------------------------------------------------
-- Attempt to delete an author who has books (author id = 1)
------------------------------------------------------------
DELETE FROM authors WHERE id = 1;

-- error obtained while deleting an author
-- ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails (`library_practice`.`books`, 
-- CONSTRAINT `fk_books_author` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)


----------------------------------------------------------------------
-- confirming via SELECT that author 1 and their books survived intact
----------------------------------------------------------------------
SELECT * FROM authors;
-- +----+------------------+---------------+
-- | id | name             | country       |
-- +----+------------------+---------------+
-- |  1 | Robert C. Martin | United States |
-- |  2 | Guido van Rossum | Netherlands   |
-- +----+------------------+---------------+

SELECT * FROM books;
-- +----+---------------------+----------------+-------------------+-----------+---------+
-- | id | title               | published_year | isbn              | author_id | status  |
-- +----+---------------------+----------------+-------------------+-----------+---------+
-- |  1 | Clean Code          |           2008 | 978-0-13-235088-4 |         1 | unrated |
-- |  2 | Clean Architecture  |           2017 | 978-0-13-449416-6 |         1 | unrated |
-- |  3 | Python Crash Course |           2019 | 978-1-59-327928-8 |         2 | unrated |
-- +----+---------------------+----------------+-------------------+-----------+---------+