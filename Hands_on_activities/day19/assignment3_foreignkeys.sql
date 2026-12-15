CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    country VARCHAR(80) NOT NULL
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn VARCHAR(20) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'unrated',
    CONSTRAINT fk_books_author
        FOREIGN KEY (author_id) REFERENCES authors(id)
        ON DELETE RESTRICT
);

INSERT INTO authors (name, country) VALUES
    ('Luciano Ramalho', 'Brazil'),
    ('Martin Kleppmann', 'United Kingdom');

INSERT INTO books (title, published_year, isbn, author_id) VALUES
    ('Fluent Python', 2022, '978-1492056355', 1),
    ('Designing Data-Intensive Applications', 2017, '978-1449373320', 2);

SELECT * FROM books WHERE author_id = 1;

DROP TABLE IF EXISTS mentors;

CREATE TABLE mentors (
    id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    mentor_id INT NULL,
    CONSTRAINT fk_mentor_supervisor
        FOREIGN KEY (mentor_id) REFERENCES mentors(id)
        ON DELETE SET NULL
);

INSERT INTO mentors (id, name, mentor_id) VALUES
    (1, 'Priya (Lead Architect)', NULL),
    (2, 'Rahul (Senior Engineer)', 1),
    (3, 'Ananya (Junior Mentor)', 2);

SELECT
    m.id,
    m.name AS mentor,
    sup.name AS reports_to
FROM mentors m
LEFT JOIN mentors sup ON m.mentor_id = sup.id;