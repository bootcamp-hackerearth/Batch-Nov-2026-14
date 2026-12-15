USE library_practice;

ALTER TABLE books ADD COLUMN publisher VARCHAR(100) DEFAULT NULL;
DESCRIBE books;

ALTER TABLE books MODIFY COLUMN title VARCHAR(255) NOT NULL;
DESCRIBE books;

ALTER TABLE books DROP COLUMN status;
DESCRIBE books;

SELECT id, title, published_year, publisher, author_id FROM books;

CREATE INDEX idx_books_author_id ON books (author_id);
CREATE INDEX idx_books_published_year ON books (published_year);

CREATE DATABASE IF NOT EXISTS gym_management;
USE gym_management;

DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS trainers;
DROP TABLE IF EXISTS members;

CREATE TABLE members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    membership_status VARCHAR(20) NOT NULL DEFAULT 'active'
        CHECK (membership_status IN ('active', 'paused', 'cancelled')),
    joined_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE trainers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    specialty VARCHAR(80) NOT NULL,
    hourly_rate DECIMAL(7, 2) NOT NULL CHECK (hourly_rate >= 0)
);

CREATE TABLE bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    trainer_id INT NOT NULL,
    class_title VARCHAR(120) NOT NULL,
    scheduled_at TIMESTAMP NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'confirmed'
        CHECK (status IN ('confirmed', 'cancelled', 'completed')),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_bookings_member
        FOREIGN KEY (member_id) REFERENCES members(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_bookings_trainer
        FOREIGN KEY (trainer_id) REFERENCES trainers(id)
        ON DELETE RESTRICT,
    CONSTRAINT uq_member_timeslot UNIQUE (member_id, scheduled_at)
);

CREATE INDEX idx_bookings_member_id ON bookings (member_id);
CREATE INDEX idx_bookings_trainer_scheduled ON bookings (trainer_id, scheduled_at);

INSERT INTO members (full_name, email, phone) VALUES
    ('Aarav Nair', 'aarav@gym.local', '9876543210'),
    ('Meera Menon', 'meera@gym.local', '9876543211');

INSERT INTO trainers (full_name, email, specialty, hourly_rate) VALUES
    ('Vikram Das', 'vikram@gym.local', 'Strength & Conditioning', 800.00),
    ('Sneha Pillai', 'sneha@gym.local', 'HIIT & Mobility', 750.00);

INSERT INTO bookings (member_id, trainer_id, class_title, scheduled_at) VALUES
    (1, 1, 'Morning Barbell', '2026-12-15 07:00:00'),
    (1, 2, 'Evening Mobility', '2026-12-15 18:00:00'),
    (2, 1, 'Morning Barbell', '2026-12-15 07:00:00');