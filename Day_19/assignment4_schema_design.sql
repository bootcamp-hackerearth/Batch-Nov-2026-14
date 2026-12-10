-- Assignment 4: ALTER, indexes, schema design
USE library_practice;

-- Task 1: change a table that already has rows
ALTER TABLE books ADD COLUMN publisher VARCHAR(100);
DESCRIBE books;
ALTER TABLE books MODIFY COLUMN publisher VARCHAR(150);
DESCRIBE books;
ALTER TABLE books DROP COLUMN publisher;
SELECT * FROM books;   -- existing rows survived every step

CREATE INDEX idx_books_author_id ON books(author_id);      -- foreign key column, used in joins
CREATE INDEX idx_books_published_year ON books(published_year);  -- often used in WHERE filters

-- Task 2: gym management schema
DROP DATABASE IF EXISTS gym_practice;
CREATE DATABASE gym_practice;
USE gym_practice;

CREATE TABLE members (
    id    INT AUTO_INCREMENT PRIMARY KEY,
    name  VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE
);
CREATE TABLE trainers (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    name      VARCHAR(100) NOT NULL,
    hourly_rate DECIMAL(6,2) NOT NULL CHECK (hourly_rate > 0)
);
CREATE TABLE bookings (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    member_id  INT NOT NULL,
    trainer_id INT NOT NULL,
    class_time DATETIME NOT NULL,
    FOREIGN KEY (member_id)  REFERENCES members(id)  ON DELETE CASCADE,
    FOREIGN KEY (trainer_id) REFERENCES trainers(id) ON DELETE RESTRICT,
    UNIQUE (member_id, trainer_id, class_time)   -- stretch: no double booking
);
CREATE INDEX idx_bookings_trainer_id ON bookings(trainer_id);

