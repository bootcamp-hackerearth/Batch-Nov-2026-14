-- Assignment 3: Self Join
USE library_practice;


ALTER TABLE authors ADD COLUMN mentor_id INT NULL;

ALTER TABLE authors
ADD FOREIGN KEY (mentor_id) REFERENCES authors(id) ON DELETE SET NULL;

-- Set mentors for some authors
UPDATE authors SET mentor_id = 1 WHERE id = 2;
UPDATE authors SET mentor_id = 2 WHERE id = 3;


SELECT a.name AS author, m.name AS mentor
FROM authors a
LEFT JOIN authors m ON a.mentor_id = m.id;


SELECT a.name AS author,
       m.name AS mentor,
       mm.name AS mentors_mentor
FROM authors a
LEFT JOIN authors m ON a.mentor_id = m.id
LEFT JOIN authors mm ON m.mentor_id = mm.id;

