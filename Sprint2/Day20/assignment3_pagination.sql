USE library_practice;
-----------------------------------------------------------------------
-- Sort books by published_year DESC, then by title ASC as a tiebreaker
-----------------------------------------------------------------------

SELECT id, title, published_year, isbn, author_id
FROM books
ORDER BY published_year DESC, title ASC;

-- +----+---------------------------------------+----------------+-------------------+-----------+
-- | id | title                                 | published_year | isbn              | author_id |
-- +----+---------------------------------------+----------------+-------------------+-----------+
-- |  5 | Modern Software Engineering           |           2023 | 978-0-13-731491-1 |         1 |
-- |  4 | Fluent Python (2nd Edition)           |           2022 | 978-1-49-205635-5 |         3 |
-- |  3 | Designing Data-Intensive Applications |           2021 | 978-1-44-937332-0 |         2 |
-- |  2 | Clean Architecture                    |           2017 | 978-0-13-449416-6 |         1 |
-- |  1 | Clean Code                            |           2008 | 978-0-13-235088-4 |         1 |
-- +----+---------------------------------------+----------------+-------------------+-----------+



--------------------------------------------------------------------------------
-- Implement page 1, page 2, and page 3 of a per_page=2 listing ordered by id
--------------------------------------------------------------------------------

-- Formula: OFFSET = (page - 1) * per_page

-- Page 1: page=1, per_page=2 --> OFFSET = (1 - 1) * 2 = 0 --> LIMIT 2 OFFSET 0
SELECT id, title, published_year, author_id
FROM books
ORDER BY id ASC
LIMIT 2 OFFSET 0;
-- +----+--------------------+----------------+-----------+
-- | id | title              | published_year | author_id |
-- +----+--------------------+----------------+-----------+
-- |  1 | Clean Code         |           2008 |         1 |
-- |  2 | Clean Architecture |           2017 |         1 |
-- +----+--------------------+----------------+-----------+


-- Page 2: page=2, per_page=2 --> OFFSET = (2 - 1) * 2 = 2 --> LIMIT 2 OFFSET 2
SELECT id, title, published_year, author_id
FROM books
ORDER BY id ASC
LIMIT 2 OFFSET 2;
-- +----+---------------------------------------+----------------+-----------+
-- | id | title                                 | published_year | author_id |
-- +----+---------------------------------------+----------------+-----------+
-- |  3 | Designing Data-Intensive Applications |           2021 |         2 |
-- |  4 | Fluent Python (2nd Edition)           |           2022 |         3 |
-- +----+---------------------------------------+----------------+-----------+

-- Page 3: page=3, per_page=2 --> OFFSET = (3 - 1) * 2 = 4 --> LIMIT 2 OFFSET 4
SELECT id, title, published_year, author_id
FROM books
ORDER BY id ASC
LIMIT 2 OFFSET 4;
-- +----+-----------------------------+----------------+-----------+
-- | id | title                       | published_year | author_id |
-- +----+-----------------------------+----------------+-----------+
-- |  5 | Modern Software Engineering |           2023 |         1 |
-- +----+-----------------------------+----------------+-----------+


-----------------------------------------------------------
-- Combine filtering, sorting, and pagination in ONE query:
-----------------------------------------------------------

-- Books published after 2015, ordered by published_year DESC, page 1 of 3 per page
-- page=1, per_page=3 --> OFFSET = (1 - 1) * 3 = 0 --> LIMIT 3 OFFSET 0
SELECT id, title, published_year, isbn, author_id
FROM books
WHERE published_year > 2015
ORDER BY published_year DESC, id ASC
LIMIT 3 OFFSET 0;
-- +----+---------------------------------------+----------------+-------------------+-----------+
-- | id | title                                 | published_year | isbn              | author_id |
-- +----+---------------------------------------+----------------+-------------------+-----------+
-- |  5 | Modern Software Engineering           |           2023 | 978-0-13-731491-1 |         1 |
-- |  4 | Fluent Python (2nd Edition)           |           2022 | 978-1-49-205635-5 |         3 |
-- |  3 | Designing Data-Intensive Applications |           2021 | 978-1-44-937332-0 |         2 |
-- +----+---------------------------------------+----------------+-------------------+-----------+