
-- Day 19 - Assignment 4
-- ALTER TABLE, Indexes and Schema Design


-- ==========================================
-- TASK 1: ALTER TABLE AND INDEXES
-- ==========================================

USE library_practice;

-- 1. Add publisher column
ALTER TABLE books
ADD COLUMN publisher VARCHAR(100);

DESCRIBE books;

-- 2. Modify ISBN column length
ALTER TABLE books
MODIFY COLUMN isbn VARCHAR(30);

DESCRIBE books;

-- 3. Add a temporary column
ALTER TABLE books
ADD COLUMN practice_note VARCHAR(100);

DESCRIBE books;

-- 4. Drop the temporary column
ALTER TABLE books
DROP COLUMN practice_note;

DESCRIBE books;

-- Verify existing records are still present
SELECT * FROM books;


-- 5. Create indexes

-- Index on foreign key column
CREATE INDEX idx_books_author_id
ON books(author_id);

-- Index on frequently searched column
CREATE INDEX idx_books_title
ON books(title);

-- author_id index helps when joining books with authors.
-- title index helps when searching or filtering by title.


-- ==========================================
-- TASK 2: GYM MANAGEMENT DATABASE
-- ==========================================

CREATE DATABASE IF NOT EXISTS gym_management;

USE gym_management;


-- 1. Members table
CREATE TABLE members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE
);


-- 2. Trainers table
CREATE TABLE trainers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    specialization VARCHAR(100) NOT NULL
);


-- 3. Class bookings table
CREATE TABLE class_bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    trainer_id INT NOT NULL,
    booking_datetime DATETIME NOT NULL,

    CONSTRAINT fk_booking_member
    FOREIGN KEY (member_id)
    REFERENCES members(id)
    ON DELETE RESTRICT,

    CONSTRAINT fk_booking_trainer
    FOREIGN KEY (trainer_id)
    REFERENCES trainers(id)
    ON DELETE RESTRICT
);


-- Index on booking date and time
CREATE INDEX idx_booking_datetime
ON class_bookings(booking_datetime);


-- Verify gym tables
DESCRIBE members;
DESCRIBE trainers;
DESCRIBE class_bookings;

SHOW INDEX FROM class_bookings;

-- ==========================================
-- DESIGN NOTE AND REFLECTION
-- ==========================================

/*
Design Note:

Each table uses an AUTO_INCREMENT primary key to uniquely
identify its records.

The class_bookings table connects members and trainers
using foreign keys.

ON DELETE RESTRICT is used for both relationships to
prevent accidental deletion of members or trainers
who have existing bookings.

Reflection:

The gym schema is similar to the trainee schema because
both use separate tables connected through foreign keys.

The hardest decision was choosing ON DELETE RESTRICT.
I considered whether booking history should remain
available even after a member or trainer is removed.

Preserving booking history makes RESTRICT a suitable choice.
*/