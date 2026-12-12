USE library_practice;
-- Adding a nullable column 'notes' so we can have NULL and non-NULL rowa to test IS NULL
ALTER TABLE books
ADD COLUMN notes VARCHAR(255) NULL;

-- Populate notes on two books while leaving the rest as NULL
UPDATE books
SET notes = 'Essential reading for clean architecture'
WHERE id IN (1,2);

--------------------------------
-- Testing six distinct filters
--------------------------------

-- a. comparison filter (published_year > 2015) : 
SELECT id, title, published_year, author_id
FROM books
WHERE published_year > 2015
-- +----+---------------------------------------+----------------+-----------+
-- | id | title                                 | published_year | author_id |
-- +----+---------------------------------------+----------------+-----------+
-- |  2 | Clean Architecture                    |           2017 |         1 |
-- |  3 | Designing Data-Intensive Applications |           2021 |         2 |
-- |  4 | Fluent Python (2nd Edition)           |           2022 |         3 |
-- |  5 | Modern Software Engineering           |           2023 |         1 |
-- +----+---------------------------------------+----------------+-----------+

--b. BETWEEN filter (year range 2015 to 2022 inclusive) :
SELECT id, title, published_year, author_id
FROM books
WHERE published_year BETWEEN 2015 AND 2022;
-- +----+---------------------------------------+----------------+-----------+
-- | id | title                                 | published_year | author_id |
-- +----+---------------------------------------+----------------+-----------+
-- |  2 | Clean Architecture                    |           2017 |         1 |
-- |  3 | Designing Data-Intensive Applications |           2021 |         2 |
-- |  4 | Fluent Python (2nd Edition)           |           2022 |         3 |
-- +----+---------------------------------------+----------------+-----------+

-- c. IN filter (three specific author_id) :
SELECT id, title, published_year, author_id
FROM books
WHERE author_id IN (1, 2, 3);
-- +----+---------------------------------------+----------------+-----------+
-- | id | title                                 | published_year | author_id |
-- +----+---------------------------------------+----------------+-----------+
-- |  1 | Clean Code                            |           2008 |         1 |
-- |  2 | Clean Architecture                    |           2017 |         1 |
-- |  5 | Modern Software Engineering           |           2023 |         1 |
-- |  3 | Designing Data-Intensive Applications |           2021 |         2 |
-- |  4 | Fluent Python (2nd Edition)           |           2022 |         3 |
-- +----+---------------------------------------+----------------+-----------+

-- d. LIKE filter (title starting with 'C) : 
SELECT id, title, published_year, author_id
FROM books
WHERE title LIKE 'c%';
-- +----+--------------------+----------------+-----------+
-- | id | title              | published_year | author_id |
-- +----+--------------------+----------------+-----------+
-- |  1 | Clean Code         |           2008 |         1 |
-- |  2 | Clean Architecture |           2017 |         1 |
-- +----+--------------------+----------------+-----------+

-- e. IS NULL filter (books where notes is NULL) :
SELECT id, title, notes
FROM books
WHERE notes IS NULL;
-- +----+---------------------------------------+-------+
-- | id | title                                 | notes |
-- +----+---------------------------------------+-------+
-- |  3 | Designing Data-Intensive Applications | NULL  |
-- |  4 | Fluent Python (2nd Edition)           | NULL  |
-- |  5 | Modern Software Engineering           | NULL  |
-- +----+---------------------------------------+-------+

-- f. combined AND/OR filter with parentheses :
SELECT id, title, published_year, author_id
FROM books
WHERE (author_id = 1 OR author_id = 2) AND published_year > 2015;
-- +----+---------------------------------------+----------------+-----------+
-- | id | title                                 | published_year | author_id |
-- +----+---------------------------------------+----------------+-----------+
-- |  2 | Clean Architecture                    |           2017 |         1 |
-- |  5 | Modern Software Engineering           |           2023 |         1 |
-- |  3 | Designing Data-Intensive Applications |           2021 |         2 |
-- +----+---------------------------------------+----------------+-----------+


-----------------------------
-- IS NULL vd NULL comparison
-----------------------------

-- wrong : using = 'NULL'
SELECT id, title, notes
FROM books
WHERE notes = NULL;
-- output : Empty set (0.00 sec)

-- correct : using 'IS NULL'
SELECT id, title, notes
FROM books
WHERE notes IS NULL;
-- +----+---------------------------------------+-------+
-- | id | title                                 | notes |
-- +----+---------------------------------------+-------+
-- |  3 | Designing Data-Intensive Applications | NULL  |
-- |  4 | Fluent Python (2nd Edition)           | NULL  |
-- |  5 | Modern Software Engineering           | NULL  |
-- +----+---------------------------------------+-------+