USE library_practice;
SELECT * FROM books;
-- +----+---------------------+----------------+-------------------+-----------+---------+
-- | id | title               | published_year | isbn              | author_id | status  |
-- +----+---------------------+----------------+-------------------+-----------+---------+
-- |  1 | Clean Code          |           2008 | 978-0-13-235088-4 |         1 | unrated |
-- |  2 | Clean Architecture  |           2017 | 978-0-13-449416-6 |         1 | unrated |
-- |  3 | Python Crash Course |           2019 | 978-1-59-327928-8 |         2 | unrated |
-- +----+---------------------+----------------+-------------------+-----------+---------+

-----------------------------------------------------------------------------
-- 1a. ADD a 'publisher VARCHAR(100)' column while 'books' already has rows
-- 1b. MODIFY an existing columns type or length
-- 1c. DROP a column and confirm via DESCRIBE
-----------------------------------------------------------------------------

-- 1a. 
ALTER TABLE books
ADD COLUMN publisher VARCHAR(100) NULL AFTER title;

DESCRIBE books;
-- +----------------+--------------+------+-----+---------+----------------+
-- | Field          | Type         | Null | Key | Default | Extra          |
-- +----------------+--------------+------+-----+---------+----------------+
-- | id             | int          | NO   | PRI | NULL    | auto_increment |
-- | title          | varchar(200) | NO   |     | NULL    |                |
-- | publisher      | varchar(100) | YES  |     | NULL    |                |
-- | published_year | smallint     | NO   |     | NULL    |                |
-- | isbn           | varchar(17)  | NO   | UNI | NULL    |                |
-- | author_id      | int          | NO   | MUL | NULL    |                |
-- | status         | varchar(20)  | NO   |     | unrated |                |
-- +----------------+--------------+------+-----+---------+----------------+

SELECT * FROM books;
-- +----+---------------------+-----------+----------------+-------------------+-----------+---------+
-- | id | title               | publisher | published_year | isbn              | author_id | status  |
-- +----+---------------------+-----------+----------------+-------------------+-----------+---------+
-- |  1 | Clean Code          | NULL      |           2008 | 978-0-13-235088-4 |         1 | unrated |
-- |  2 | Clean Architecture  | NULL      |           2017 | 978-0-13-449416-6 |         1 | unrated |
-- |  3 | Python Crash Course | NULL      |           2019 | 978-1-59-327928-8 |         2 | unrated |
-- +----+---------------------+-----------+----------------+-------------------+-----------+---------+

-- 1b.
ALTER TABLE books
MODIFY COLUMN title VARCHAR(255) NOT NULL;

DESCRIBE books;
-- +----------------+--------------+------+-----+---------+----------------+
-- | Field          | Type         | Null | Key | Default | Extra          |
-- +----------------+--------------+------+-----+---------+----------------+
-- | id             | int          | NO   | PRI | NULL    | auto_increment |
-- | title          | varchar(255) | NO   |     | NULL    |                |
-- | publisher      | varchar(100) | YES  |     | NULL    |                |
-- | published_year | smallint     | NO   |     | NULL    |                |
-- | isbn           | varchar(17)  | NO   | UNI | NULL    |                |
-- | author_id      | int          | NO   | MUL | NULL    |                |
-- | status         | varchar(20)  | NO   |     | unrated |                |
-- +----------------+--------------+------+-----+---------+----------------+

SELECT * FROM books;
-- +----+---------------------+-----------+----------------+-------------------+-----------+---------+
-- | id | title               | publisher | published_year | isbn              | author_id | status  |
-- +----+---------------------+-----------+----------------+-------------------+-----------+---------+
-- |  1 | Clean Code          | NULL      |           2008 | 978-0-13-235088-4 |         1 | unrated |
-- |  2 | Clean Architecture  | NULL      |           2017 | 978-0-13-449416-6 |         1 | unrated |
-- |  3 | Python Crash Course | NULL      |           2019 | 978-1-59-327928-8 |         2 | unrated |
-- +----+---------------------+-----------+----------------+-------------------+-----------+---------+

-- 1c. 
ALTER TABLE books
DROP COLUMN status;

DESCRIBE books;
-- +----------------+--------------+------+-----+---------+----------------+
-- | Field          | Type         | Null | Key | Default | Extra          |
-- +----------------+--------------+------+-----+---------+----------------+
-- | id             | int          | NO   | PRI | NULL    | auto_increment |
-- | title          | varchar(255) | NO   |     | NULL    |                |
-- | publisher      | varchar(100) | YES  |     | NULL    |                |
-- | published_year | smallint     | NO   |     | NULL    |                |
-- | isbn           | varchar(17)  | NO   | UNI | NULL    |                |
-- | author_id      | int          | NO   | MUL | NULL    |                |
-- +----------------+--------------+------+-----+---------+----------------+

SELECT * FROM books;
-- +----+---------------------+-----------+----------------+-------------------+-----------+
-- | id | title               | publisher | published_year | isbn              | author_id |
-- +----+---------------------+-----------+----------------+-------------------+-----------+
-- |  1 | Clean Code          | NULL      |           2008 | 978-0-13-235088-4 |         1 |
-- |  2 | Clean Architecture  | NULL      |           2017 | 978-0-13-449416-6 |         1 |
-- |  3 | Python Crash Course | NULL      |           2019 | 978-1-59-327928-8 |         2 |
-- +----+---------------------+-----------+----------------+-------------------+-----------+


------------------------------------------------------------------------------------------------------------------------
-- CREATE two indexes: one on a foreign key column (`author_id`), one on a frequently filtered column (`published_year`)
------------------------------------------------------------------------------------------------------------------------

CREATE INDEX idx_books_author_id ON books (author_id);
-- Justification: `author_id` is a foreign key used constantly in JOINs and lookups (e.g., finding all books by an author); indexing it prevents full table scans.

CREATE INDEX idx_books_published_year ON books (published_year);
-- Justification: `published_year` is frequently used in WHERE range/equality filters and ORDER BY sorting (e.g., filtering books published after 2015).

SHOW INDEX FROM books;
-- +-------+------------+--------------------------+--------------+----------------+-----------+-------------+----------+--------+------+------------+---------+---------------+---------+------------+
-- | Table | Non_unique | Key_name                 | Seq_in_index | Column_name    | Collation | Cardinality | Sub_part | Packed | Null | Index_type | Comment | Index_comment | Visible | Expression |
-- +-------+------------+--------------------------+--------------+----------------+-----------+-------------+----------+--------+------+------------+---------+---------------+---------+------------+
-- | books |          0 | PRIMARY                  |            1 | id             | A         |           3 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL       |
-- | books |          0 | isbn                     |            1 | isbn           | A         |           3 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL       |
-- | books |          1 | idx_books_author_id      |            1 | author_id      | A         |           2 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL       |
-- | books |          1 | idx_books_published_year |            1 | published_year | A         |           3 |     NULL |   NULL |      | BTREE      |         |               | YES     | NULL       |
-- +-------+------------+--------------------------+--------------+----------------+-----------+-------------+----------+--------+------+------------+---------+---------------+---------+------------+




-- ============================================================================
-- TASK 2: Gym Management System Schema
-- ============================================================================

CREATE DATABASE IF NOT EXISTS gym_management;
USE gym_management;

-- Drop child table first so parent tables can be recreated cleanly
DROP TABLE IF EXISTS class_bookings;
DROP TABLE IF EXISTS members;
DROP TABLE IF EXISTS trainers;

-- 1. Members table
CREATE TABLE members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    membership_status VARCHAR(20) NOT NULL DEFAULT 'active'
        CHECK (membership_status IN ('active', 'paused', 'expired')),
    joined_date DATE NOT NULL
);

-- 2. Trainers table
CREATE TABLE trainers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    specialty VARCHAR(80) NOT NULL,
    hourly_rate DECIMAL(6, 2) NOT NULL CHECK (hourly_rate > 0),
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- 3. Class Bookings junction/event table (links one member + one trainer at a specific date & time)
CREATE TABLE class_bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    trainer_id INT NOT NULL,
    class_name VARCHAR(100) NOT NULL,
    scheduled_at DATETIME NOT NULL,
    duration_minutes SMALLINT NOT NULL DEFAULT 60
        CHECK (duration_minutes BETWEEN 15 AND 180),
    booking_status VARCHAR(20) NOT NULL DEFAULT 'confirmed'
        CHECK (booking_status IN ('confirmed', 'cancelled', 'completed')),

    -- Foreign Key 1: Deleting a member cascades to delete their personal bookings
    CONSTRAINT fk_bookings_member
        FOREIGN KEY (member_id) REFERENCES members(id)
        ON DELETE CASCADE,

    -- Foreign Key 2: Deleting a trainer is restricted if they still have scheduled/historical bookings
    CONSTRAINT fk_bookings_trainer
        FOREIGN KEY (trainer_id) REFERENCES trainers(id)
        ON DELETE RESTRICT
);

-- Index on scheduled_at for fast daily/weekly schedule queries and trainer lookups
CREATE INDEX idx_bookings_scheduled_at ON class_bookings (scheduled_at);
CREATE INDEX idx_bookings_trainer_id ON class_bookings (trainer_id);

-- Quick verification inserts & SELECTs
INSERT INTO members (full_name, email, phone, joined_date) VALUES
    ('Parvathy Menon', 'parvathy@example.com', '9876543210', '2026-01-15'),
    ('Athira Menon', 'athira@example.com', '9876543211', '2026-02-01');

INSERT INTO trainers (full_name, specialty, hourly_rate) VALUES
    ('Arjun Nair', 'Strength & Conditioning', 750.00),
    ('Meera Krishnan', 'Yoga & Mobility', 650.00);

INSERT INTO class_bookings (member_id, trainer_id, class_name, scheduled_at, duration_minutes) VALUES
    (1, 1, 'HIIT Strength', '2026-12-15 07:00:00', 60),
    (2, 2, 'Morning Vinyasa', '2026-12-15 08:30:00', 45);

SELECT * FROM members;
SELECT * FROM trainers;
SELECT * FROM class_bookings;


--------------------------------------------------------------------
--- Design Note (Primary Key Strategy & Riskiest ON DELETE Decision)
--------------------------------------------------------------------
/* 
Primary Key Strategy:
All three tables use surrogate `INT AUTO_INCREMENT PRIMARY KEY` columns (`id`) rather than natural
keys like `email` or `(member_id, trainer_id, scheduled_at)`. People change email addresses, and a
composite primary key on `class_bookings` would become wide and awkward to reference if future tables
(like payments or attendance logs) need to link to a booking. Surrogate integer keys stay compact,
immutable, and fast to index.

Riskiest ON DELETE Decision:
The riskiest decision was choosing `ON DELETE CASCADE` on `class_bookings.member_id` versus
`ON DELETE RESTRICT` on `class_bookings.trainer_id`. While cascading deletes when a member is
removed cleanly purges personal booking clutter, the risk is that accidentally deleting a member
record also silently wipes out historical attendance and trainer payout records tied to those
bookings. Conversely, `ON DELETE RESTRICT` on `trainer_id` prevents deleting a trainer who has
assigned classes, protecting schedule integrity and forcing the gym to reassign upcoming sessions first.
*/
