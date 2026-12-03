-- Library Management & Analytics System
-- data/data_insertion.sql
--
-- Load order follows the foreign-key dependencies:
-- authors -> categories -> books -> book_copies -> members -> loans -> fines
--
-- The project dataset consists of:
-- authors.csv
-- categories.csv
-- books.csv
-- book_copies.csv
-- members.csv
-- loans.csv
-- fines.csv
--
-- IMPORTANT:
-- Workbench's table-data import was used for these CSV files because
-- LOAD DATA LOCAL INFILE may be disabled by MySQL client/server settings.
--
-- Import each CSV into its corresponding table in the order above.
--
-- For loans.csv and fines.csv, empty date fields must be imported as NULL.
-- If MySQL Workbench treats an empty date field as invalid, use a staging
-- table with VARCHAR date columns and convert empty strings with NULLIF().
--
-- Example conversion pattern:
-- INSERT INTO loans (copy_id, member_id, issue_date, due_date, return_date)
-- SELECT copy_id, member_id, issue_date, due_date, NULLIF(return_date, '')
-- FROM loans_staging;
--
-- Example for fines:
-- INSERT INTO fines (loan_id, amount, paid_status, paid_date)
-- SELECT loan_id, amount, paid_status, NULLIF(paid_date, '')
-- FROM fines_staging;

USE library_management;

-- Basic verification after importing all CSV files:
SELECT COUNT(*) AS authors_count FROM authors;
SELECT COUNT(*) AS categories_count FROM categories;
SELECT COUNT(*) AS books_count FROM books;
SELECT COUNT(*) AS copies_count FROM book_copies;
SELECT COUNT(*) AS members_count FROM members;
SELECT COUNT(*) AS loans_count FROM loans;
SELECT COUNT(*) AS fines_count FROM fines;
