-- Import order respects foreign keys. Run from the folder containing the CSVs.
-- Needs: SET GLOBAL local_infile = 1;  and client started with --local-infile=1
-- (If the CSVs were saved with Windows CRLF endings, change '\n' to '\r\n'.)

LOAD DATA LOCAL INFILE 'authors.csv'
INTO TABLE authors
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(author_id, author_name);

LOAD DATA LOCAL INFILE 'categories.csv'
INTO TABLE categories
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(category_id, category_name);

LOAD DATA LOCAL INFILE 'books.csv'
INTO TABLE books
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(book_id, title, author_id, category_id, publication_year, isbn);

LOAD DATA LOCAL INFILE 'book_copies.csv'
INTO TABLE book_copies
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(copy_id, book_id, status);

LOAD DATA LOCAL INFILE 'members.csv'
INTO TABLE members
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(member_id, name, email, phone, join_date);

LOAD DATA LOCAL INFILE 'loans.csv'
INTO TABLE loans
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(loan_id, copy_id, member_id, issue_date, due_date, @return_date)
SET return_date = NULLIF(@return_date, '');

LOAD DATA LOCAL INFILE 'fines.csv'
INTO TABLE fines
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(fine_id, loan_id, amount, paid_status, @paid_date)
SET paid_date = NULLIF(@paid_date, '');

-- Sanity check
SELECT 'authors' t, COUNT(*) n FROM authors UNION ALL SELECT 'categories', COUNT(*) FROM categories
UNION ALL SELECT 'books', COUNT(*) FROM books UNION ALL SELECT 'book_copies', COUNT(*) FROM book_copies
UNION ALL SELECT 'members', COUNT(*) FROM members UNION ALL SELECT 'loans', COUNT(*) FROM loans
UNION ALL SELECT 'fines', COUNT(*) FROM fines;
