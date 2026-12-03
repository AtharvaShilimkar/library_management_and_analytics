-- Library Management & Analytics System
-- queries/analytics.sql
-- Business and analytical SQL questions

USE library_management;

-- ============================================================
-- 1. Most borrowed books
-- ============================================================
SELECT
    b.book_id,
    b.title,
    COUNT(l.loan_id) AS times_borrowed
FROM books b
JOIN book_copies bc ON bc.book_id = b.book_id
JOIN loans l ON l.copy_id = bc.copy_id
GROUP BY b.book_id, b.title
ORDER BY times_borrowed DESC
LIMIT 10;


-- ============================================================
-- 2. Books that have never been borrowed
-- ============================================================
SELECT
    b.book_id,
    b.title
FROM books b
LEFT JOIN book_copies bc ON bc.book_id = b.book_id
LEFT JOIN loans l ON l.copy_id = bc.copy_id
WHERE l.loan_id IS NULL
ORDER BY b.title;


-- ============================================================
-- 3. Most popular categories
-- ============================================================
SELECT
    c.category_name,
    COUNT(l.loan_id) AS total_borrowings
FROM categories c
JOIN books b ON b.category_id = c.category_id
JOIN book_copies bc ON bc.book_id = b.book_id
JOIN loans l ON l.copy_id = bc.copy_id
GROUP BY c.category_id, c.category_name
ORDER BY total_borrowings DESC;


-- ============================================================
-- 4. Most borrowed authors
-- ============================================================
SELECT
    a.author_name,
    COUNT(l.loan_id) AS total_borrowings
FROM authors a
JOIN books b ON b.author_id = a.author_id
JOIN book_copies bc ON bc.book_id = b.book_id
JOIN loans l ON l.copy_id = bc.copy_id
GROUP BY a.author_id, a.author_name
ORDER BY total_borrowings DESC
LIMIT 10;


-- ============================================================
-- 5. Most active members
-- ============================================================
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS total_loans
FROM members m
JOIN loans l ON l.member_id = m.member_id
GROUP BY m.member_id, m.name
ORDER BY total_loans DESC
LIMIT 10;


-- ============================================================
-- 6. Members with more than 20 loans
-- ============================================================
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS total_loans
FROM members m
JOIN loans l ON l.member_id = m.member_id
GROUP BY m.member_id, m.name
HAVING COUNT(l.loan_id) > 20
ORDER BY total_loans DESC;


-- ============================================================
-- 7. Average loan duration for returned books
-- ============================================================
SELECT
    ROUND(AVG(DATEDIFF(return_date, issue_date)), 2) AS avg_loan_days
FROM loans
WHERE return_date IS NOT NULL;


-- ============================================================
-- 8. Average loan duration by category
-- ============================================================
SELECT
    c.category_name,
    ROUND(AVG(DATEDIFF(l.return_date, l.issue_date)), 2) AS avg_loan_days
FROM categories c
JOIN books b ON b.category_id = c.category_id
JOIN book_copies bc ON bc.book_id = b.book_id
JOIN loans l ON l.copy_id = bc.copy_id
WHERE l.return_date IS NOT NULL
GROUP BY c.category_id, c.category_name
ORDER BY avg_loan_days DESC;


-- ============================================================
-- 9. Monthly borrowing trend
-- ============================================================
SELECT
    YEAR(issue_date) AS loan_year,
    MONTH(issue_date) AS loan_month,
    COUNT(*) AS total_loans
FROM loans
GROUP BY YEAR(issue_date), MONTH(issue_date)
ORDER BY loan_year, loan_month;


-- ============================================================
-- 10. Current inventory by status
-- ============================================================
SELECT
    status,
    COUNT(*) AS copy_count
FROM book_copies
GROUP BY status
ORDER BY copy_count DESC;


-- ============================================================
-- 11. Books with the highest number of physical copies
-- ============================================================
SELECT
    b.book_id,
    b.title,
    COUNT(bc.copy_id) AS total_copies
FROM books b
JOIN book_copies bc ON bc.book_id = b.book_id
GROUP BY b.book_id, b.title
ORDER BY total_copies DESC
LIMIT 10;


-- ============================================================
-- 12. Books with available copies
-- ============================================================
SELECT
    b.book_id,
    b.title,
    COUNT(bc.copy_id) AS available_copies
FROM books b
JOIN book_copies bc ON bc.book_id = b.book_id
WHERE bc.status = 'Available'
GROUP BY b.book_id, b.title
ORDER BY available_copies DESC;


-- ============================================================
-- 13. Category utilization
-- Number of loans compared with number of titles
-- ============================================================
SELECT
    c.category_name,
    COUNT(DISTINCT b.book_id) AS total_books,
    COUNT(l.loan_id) AS total_loans,
    ROUND(
        COUNT(l.loan_id) / NULLIF(COUNT(DISTINCT b.book_id), 0),
        2
    ) AS loans_per_book
FROM categories c
LEFT JOIN books b ON b.category_id = c.category_id
LEFT JOIN book_copies bc ON bc.book_id = b.book_id
LEFT JOIN loans l ON l.copy_id = bc.copy_id
GROUP BY c.category_id, c.category_name
ORDER BY loans_per_book DESC;


-- ============================================================
-- 14. Members with overdue books
-- ============================================================
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS overdue_books
FROM members m
JOIN loans l ON l.member_id = m.member_id
WHERE l.return_date IS NULL
  AND l.due_date < CURDATE()
GROUP BY m.member_id, m.name
ORDER BY overdue_books DESC;


-- ============================================================
-- 15. Members with high unpaid fines
-- ============================================================
SELECT
    m.member_id,
    m.name,
    SUM(f.amount) AS unpaid_fine
FROM members m
JOIN loans l ON l.member_id = m.member_id
JOIN fines f ON f.loan_id = l.loan_id
WHERE f.paid_status = 'Unpaid'
GROUP BY m.member_id, m.name
HAVING SUM(f.amount) > 100
ORDER BY unpaid_fine DESC;


-- ============================================================
-- 16. Fine collection summary
-- ============================================================
SELECT
    paid_status,
    COUNT(*) AS fine_count,
    SUM(amount) AS total_amount
FROM fines
GROUP BY paid_status;


-- ============================================================
-- 17. Overall fine statistics
-- ============================================================
SELECT
    COUNT(*) AS total_fines,
    ROUND(SUM(amount), 2) AS total_fine_amount,
    ROUND(AVG(amount), 2) AS average_fine,
    ROUND(MIN(amount), 2) AS minimum_fine,
    ROUND(MAX(amount), 2) AS maximum_fine
FROM fines;


-- ============================================================
-- 18. Authors with books but no borrowing activity
-- ============================================================
SELECT
    a.author_id,
    a.author_name
FROM authors a
JOIN books b ON b.author_id = a.author_id
LEFT JOIN book_copies bc ON bc.book_id = b.book_id
LEFT JOIN loans l ON l.copy_id = bc.copy_id
GROUP BY a.author_id, a.author_name
HAVING COUNT(l.loan_id) = 0
ORDER BY a.author_name;


-- ============================================================
-- 19. Books currently borrowed
-- ============================================================
SELECT
    b.title,
    m.name AS member_name,
    l.issue_date,
    l.due_date
FROM loans l
JOIN book_copies bc ON bc.copy_id = l.copy_id
JOIN books b ON b.book_id = bc.book_id
JOIN members m ON m.member_id = l.member_id
WHERE l.return_date IS NULL
ORDER BY l.due_date;


-- ============================================================
-- 20. Books borrowed more than the average book
-- ============================================================
SELECT
    b.book_id,
    b.title,
    COUNT(l.loan_id) AS total_borrowings
FROM books b
JOIN book_copies bc ON bc.book_id = b.book_id
JOIN loans l ON l.copy_id = bc.copy_id
GROUP BY b.book_id, b.title
HAVING COUNT(l.loan_id) > (
    SELECT AVG(book_loans)
    FROM (
        SELECT COUNT(l2.loan_id) AS book_loans
        FROM books b2
        LEFT JOIN book_copies bc2 ON bc2.book_id = b2.book_id
        LEFT JOIN loans l2 ON l2.copy_id = bc2.copy_id
        GROUP BY b2.book_id
    ) AS borrowing_summary
)
ORDER BY total_borrowings DESC;


-- ============================================================
-- 21. Members whose borrowing count is above the average
-- ============================================================
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS total_loans
FROM members m
JOIN loans l ON l.member_id = m.member_id
GROUP BY m.member_id, m.name
HAVING COUNT(l.loan_id) > (
    SELECT AVG(member_loans)
    FROM (
        SELECT COUNT(l2.loan_id) AS member_loans
        FROM members m2
        LEFT JOIN loans l2 ON l2.member_id = m2.member_id
        GROUP BY m2.member_id
    ) AS member_summary
)
ORDER BY total_loans DESC;


-- ============================================================
-- 22. Borrowing activity by publication period
-- ============================================================
SELECT
    CASE
        WHEN b.publication_year < 1950 THEN 'Before 1950'
        WHEN b.publication_year BETWEEN 1950 AND 1999 THEN '1950-1999'
        WHEN b.publication_year BETWEEN 2000 AND 2009 THEN '2000-2009'
        WHEN b.publication_year BETWEEN 2010 AND 2019 THEN '2010-2019'
        WHEN b.publication_year >= 2020 THEN '2020 onwards'
        ELSE 'Unknown'
    END AS publication_period,
    COUNT(l.loan_id) AS total_borrowings
FROM books b
LEFT JOIN book_copies bc ON bc.book_id = b.book_id
LEFT JOIN loans l ON l.copy_id = bc.copy_id
GROUP BY publication_period
ORDER BY total_borrowings DESC;


-- ============================================================
-- 23. Books with unusually high overdue activity
-- ============================================================
SELECT
    b.book_id,
    b.title,
    COUNT(l.loan_id) AS total_loans,
    SUM(
        CASE
            WHEN l.return_date IS NULL AND l.due_date < CURDATE() THEN 1
            WHEN l.return_date IS NOT NULL AND l.return_date > l.due_date THEN 1
            ELSE 0
        END
    ) AS overdue_loans
FROM books b
JOIN book_copies bc ON bc.book_id = b.book_id
JOIN loans l ON l.copy_id = bc.copy_id
GROUP BY b.book_id, b.title
HAVING overdue_loans > 0
ORDER BY overdue_loans DESC, total_loans DESC;


-- ============================================================
-- 24. Top categories by number of available copies
-- ============================================================
SELECT
    c.category_name,
    COUNT(bc.copy_id) AS available_copies
FROM categories c
JOIN books b ON b.category_id = c.category_id
JOIN book_copies bc ON bc.book_id = b.book_id
WHERE bc.status = 'Available'
GROUP BY c.category_id, c.category_name
ORDER BY available_copies DESC
LIMIT 10;


-- ============================================================
-- 25. Member borrowing and fine profile
-- ============================================================
SELECT
    m.member_id,
    m.name,
    COUNT(DISTINCT l.loan_id) AS total_loans,
    COUNT(DISTINCT f.fine_id) AS total_fines,
    COALESCE(SUM(CASE WHEN f.paid_status = 'Unpaid' THEN f.amount ELSE 0 END), 0) AS unpaid_amount
FROM members m
LEFT JOIN loans l ON l.member_id = m.member_id
LEFT JOIN fines f ON f.loan_id = l.loan_id
GROUP BY m.member_id, m.name
ORDER BY total_loans DESC, unpaid_amount DESC;
