-- Library Management & Analytics System
-- views/analytical_views.sql

USE library_management;

-- ============================================================
-- 1. Member activity view
-- ============================================================
CREATE OR REPLACE VIEW member_activity AS
SELECT
    m.member_id,
    m.name,
    m.email,
    m.join_date,
    COUNT(DISTINCT l.loan_id) AS total_loans,
    COUNT(
        DISTINCT CASE
            WHEN l.return_date IS NULL THEN l.loan_id
        END
    ) AS currently_borrowed,
    COUNT(
        DISTINCT CASE
            WHEN l.return_date IS NULL
             AND l.due_date < CURDATE()
            THEN l.loan_id
        END
    ) AS overdue_loans,
    COALESCE(
        SUM(
            CASE
                WHEN f.paid_status = 'Unpaid' THEN f.amount
                ELSE 0
            END
        ),
        0
    ) AS unpaid_fine
FROM members m
LEFT JOIN loans l ON l.member_id = m.member_id
LEFT JOIN fines f ON f.loan_id = l.loan_id
GROUP BY m.member_id, m.name, m.email, m.join_date;


-- ============================================================
-- 2. Popular books view
-- ============================================================
CREATE OR REPLACE VIEW popular_books AS
SELECT
    b.book_id,
    b.title,
    a.author_name,
    c.category_name,
    COUNT(l.loan_id) AS total_borrowings,
    COUNT(DISTINCT bc.copy_id) AS total_copies,
    COUNT(
        DISTINCT CASE
            WHEN bc.status = 'Available' THEN bc.copy_id
        END
    ) AS available_copies
FROM books b
JOIN authors a ON a.author_id = b.author_id
JOIN categories c ON c.category_id = b.category_id
LEFT JOIN book_copies bc ON bc.book_id = b.book_id
LEFT JOIN loans l ON l.copy_id = bc.copy_id
GROUP BY
    b.book_id,
    b.title,
    a.author_name,
    c.category_name;


-- ============================================================
-- 3. Category performance view
-- ============================================================
CREATE OR REPLACE VIEW category_performance AS
SELECT
    c.category_id,
    c.category_name,
    COUNT(DISTINCT b.book_id) AS total_books,
    COUNT(DISTINCT bc.copy_id) AS total_copies,
    COUNT(l.loan_id) AS total_loans,
    COUNT(
        CASE
            WHEN bc.status = 'Available' THEN bc.copy_id
        END
    ) AS available_copies
FROM categories c
LEFT JOIN books b ON b.category_id = c.category_id
LEFT JOIN book_copies bc ON bc.book_id = b.book_id
LEFT JOIN loans l ON l.copy_id = bc.copy_id
GROUP BY c.category_id, c.category_name;


-- ============================================================
-- 4. Monthly library activity view
-- ============================================================
CREATE OR REPLACE VIEW monthly_library_activity AS
SELECT
    YEAR(issue_date) AS loan_year,
    MONTH(issue_date) AS loan_month,
    DATE_FORMAT(issue_date, '%Y-%m') AS `year_month`,
    COUNT(*) AS total_loans,
    SUM(return_date IS NOT NULL) AS returned_loans,
    SUM(return_date IS NULL) AS active_loans
FROM loans
GROUP BY
    YEAR(issue_date),
    MONTH(issue_date),
    DATE_FORMAT(issue_date, '%Y-%m');


-- ============================================================
-- 5. Fine summary view
-- ============================================================
CREATE OR REPLACE VIEW fine_summary AS
SELECT
    m.member_id,
    m.name,
    COUNT(f.fine_id) AS total_fines,
    COALESCE(SUM(f.amount), 0) AS total_fine_amount,
    COALESCE(
        SUM(
            CASE
                WHEN f.paid_status = 'Paid' THEN f.amount
                ELSE 0
            END
        ),
        0
    ) AS paid_amount,
    COALESCE(
        SUM(
            CASE
                WHEN f.paid_status = 'Unpaid' THEN f.amount
                ELSE 0
            END
        ),
        0
    ) AS unpaid_amount
FROM members m
LEFT JOIN loans l ON l.member_id = m.member_id
LEFT JOIN fines f ON f.loan_id = l.loan_id
GROUP BY m.member_id, m.name;

-- Example usage:
-- SELECT * FROM member_activity ORDER BY total_loans DESC;
-- SELECT * FROM popular_books ORDER BY total_borrowings DESC LIMIT 10;
-- SELECT * FROM category_performance ORDER BY total_loans DESC;
-- SELECT * FROM monthly_library_activity ORDER BY year_month;
-- SELECT * FROM fine_summary ORDER BY unpaid_amount DESC;

