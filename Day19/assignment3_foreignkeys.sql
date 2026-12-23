
-- Day 19 - Assignment 3
-- Foreign Keys and Referential Integrity

USE library_practice;

-- Add foreign key to connect books with authors
ALTER TABLE books
ADD CONSTRAINT fk_books_author
FOREIGN KEY (author_id)
REFERENCES authors(id)
ON DELETE RESTRICT;

-- ON DELETE RESTRICT is chosen because
-- an author should not be deleted while books
-- are still associated with that author.


-- TEST 1: Insert a book with a non-existent author

INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Invalid Author Book', 2020, '4444444444444', 9999);

-- Exact MySQL error:
-- Error Code: 1452. Cannot add or update a child row: a foreign key constraint fails (`library_practice`.`books`, CONSTRAINT `fk_books_author` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)

-- TEST 2: Delete an author who has books

-- First check the author's books
SELECT * FROM books WHERE author_id = 2;

-- Attempt to delete the author
DELETE FROM authors WHERE id = 2;

-- Exact MySQL result:
-- Error Code: 1451. Cannot delete or update a parent row: a foreign key constraint fails (`library_practice`.`books`, CONSTRAINT `fk_books_author` FOREIGN KEY (`author_id`) REFERENCES `authors` (`id`) ON DELETE RESTRICT)

-- Verify that the book still exists
SELECT * FROM books WHERE author_id = 2;

-- Verify that the author still exists
SELECT * FROM authors WHERE id = 2;


-- Reflection:
-- For author and books, RESTRICT prevents accidental
-- deletion of books when an author is removed.
--
-- For trainee and submissions, CASCADE is more suitable
-- because submissions have no meaning without their trainee.
-- Therefore, the ON DELETE choice depends on the relationship.