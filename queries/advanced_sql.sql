-- Library Management & Analytics System
-- queries/advanced_sql.sql
-- Advanced SQL techniques: CTEs, window functions, CASE, subqueries,
-- self joins, and ranking.

USE library_management;

-- ============================================================
-- 1. Rank books by borrowing frequency
-- ============================================================
WITH book_borrowing AS (
    SELECT
        b.book_id,
        b.title,
        COUNT(l.loan_id) AS total_borrowings
    FROM books b
    LEFT JOIN book_copies bc ON bc.book_id = b.book_id
    LEFT JOIN loans l ON l.copy_id = bc.copy_id
    GROUP BY b.book_id, b.title
)
SELECT
    book_id,
    title,
    total_borrowings,
    RANK() OVER (ORDER BY total_borrowings DESC) AS borrowing_rank
FROM book_borrowing
ORDER BY borrowing_rank, title;


-- ============================================================
-- 2. Rank members by total loans
-- ============================================================
WITH member_loans AS (
    SELECT
        m.member_id,
        m.name,
        COUNT(l.loan_id) AS total_loans
    FROM members m
    LEFT JOIN loans l ON l.member_id = m.member_id
    GROUP BY m.member_id, m.name
)
SELECT
    member_id,
    name,
    total_loans,
    DENSE_RANK() OVER (ORDER BY total_loans DESC) AS member_rank
FROM member_loans
ORDER BY member_rank, name;


-- ============================================================
-- 3. Category borrowing share
-- ============================================================
WITH category_loans AS (
    SELECT
        c.category_id,
        c.category_name,
        COUNT(l.loan_id) AS total_loans
    FROM categories c
    LEFT JOIN books b ON b.category_id = c.category_id
    LEFT JOIN book_copies bc ON bc.book_id = b.book_id
    LEFT JOIN loans l ON l.copy_id = bc.copy_id
    GROUP BY c.category_id, c.category_name
)
SELECT
    category_name,
    total_loans,
    ROUND(
        100 * total_loans / NULLIF(SUM(total_loans) OVER (), 0),
        2
    ) AS percentage_of_all_loans
FROM category_loans
ORDER BY total_loans DESC;


-- ============================================================
-- 4. Running monthly loan total
-- ============================================================
WITH monthly_loans AS (
    SELECT
        DATE_FORMAT(issue_date, '%Y-%m') AS loan_month,
        COUNT(*) AS monthly_loans
    FROM loans
    GROUP BY DATE_FORMAT(issue_date, '%Y-%m')
)
SELECT
    loan_month,
    monthly_loans,
    SUM(monthly_loans) OVER (
        ORDER BY loan_month
    ) AS cumulative_loans
FROM monthly_loans
ORDER BY loan_month;


-- ============================================================
-- 5. Month-over-month borrowing change
-- ============================================================
WITH monthly_loans AS (
    SELECT
        DATE_FORMAT(issue_date, '%Y-%m') AS loan_month,
        COUNT(*) AS monthly_loans
    FROM loans
    GROUP BY DATE_FORMAT(issue_date, '%Y-%m')
),
comparison AS (
    SELECT
        loan_month,
        monthly_loans,
        LAG(monthly_loans) OVER (ORDER BY loan_month) AS previous_month_loans
    FROM monthly_loans
)
SELECT
    loan_month,
    monthly_loans,
    previous_month_loans,
    monthly_loans - previous_month_loans AS change_in_loans,
    ROUND(
        100 * (monthly_loans - previous_month_loans)
        / NULLIF(previous_month_loans, 0),
        2
    ) AS percentage_change
FROM comparison
ORDER BY loan_month;


-- ============================================================
-- 6. Most borrowed book within each category
-- ============================================================
WITH book_loans AS (
    SELECT
        c.category_name,
        b.book_id,
        b.title,
        COUNT(l.loan_id) AS total_borrowings
    FROM categories c
    JOIN books b ON b.category_id = c.category_id
    LEFT JOIN book_copies bc ON bc.book_id = b.book_id
    LEFT JOIN loans l ON l.copy_id = bc.copy_id
    GROUP BY c.category_id, c.category_name, b.book_id, b.title
),
ranked_books AS (
    SELECT
        category_name,
        book_id,
        title,
        total_borrowings,
        RANK() OVER (
            PARTITION BY category_name
            ORDER BY total_borrowings DESC
        ) AS category_rank
    FROM book_loans
)
SELECT
    category_name,
    book_id,
    title,
    total_borrowings
FROM ranked_books
WHERE category_rank = 1
ORDER BY category_name;


-- ============================================================
-- 7. Members with their first and latest loan
-- ============================================================
SELECT
    m.member_id,
    m.name,
    MIN(l.issue_date) AS first_loan_date,
    MAX(l.issue_date) AS latest_loan_date,
    COUNT(l.loan_id) AS total_loans
FROM members m
LEFT JOIN loans l ON l.member_id = m.member_id
GROUP BY m.member_id, m.name
ORDER BY latest_loan_date DESC;


-- ============================================================
-- 8. Categorize members by borrowing activity
-- ============================================================
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS total_loans,
    CASE
        WHEN COUNT(l.loan_id) = 0 THEN 'No borrowing'
        WHEN COUNT(l.loan_id) BETWEEN 1 AND 5 THEN 'Low activity'
        WHEN COUNT(l.loan_id) BETWEEN 6 AND 15 THEN 'Medium activity'
        ELSE 'High activity'
    END AS activity_level
FROM members m
LEFT JOIN loans l ON l.member_id = m.member_id
GROUP BY m.member_id, m.name
ORDER BY total_loans DESC;


-- ============================================================
-- 9. Overdue severity
-- ============================================================
SELECT
    l.loan_id,
    m.name,
    b.title,
    l.due_date,
    CASE
        WHEN l.return_date IS NULL AND DATEDIFF(CURDATE(), l.due_date) > 30
            THEN 'Severely overdue'
        WHEN l.return_date IS NULL AND DATEDIFF(CURDATE(), l.due_date) > 7
            THEN 'Moderately overdue'
        WHEN l.return_date IS NULL AND l.due_date < CURDATE()
            THEN 'Slightly overdue'
        ELSE 'Not overdue'
    END AS overdue_status,
    CASE
        WHEN l.return_date IS NULL AND l.due_date < CURDATE()
            THEN DATEDIFF(CURDATE(), l.due_date)
        ELSE 0
    END AS days_overdue
FROM loans l
JOIN members m ON m.member_id = l.member_id
JOIN book_copies bc ON bc.copy_id = l.copy_id
JOIN books b ON b.book_id = bc.book_id
WHERE l.return_date IS NULL
  AND l.due_date < CURDATE()
ORDER BY days_overdue DESC;


-- ============================================================
-- 10. Find members who borrowed from multiple categories
-- ============================================================
SELECT
    m.member_id,
    m.name,
    COUNT(DISTINCT b.category_id) AS distinct_categories_borrowed
FROM members m
JOIN loans l ON l.member_id = m.member_id
JOIN book_copies bc ON bc.copy_id = l.copy_id
JOIN books b ON b.book_id = bc.book_id
GROUP BY m.member_id, m.name
HAVING COUNT(DISTINCT b.category_id) >= 5
ORDER BY distinct_categories_borrowed DESC;


-- ============================================================
-- 11. Books borrowed by the same member more than once
-- ============================================================
SELECT
    m.name,
    b.title,
    COUNT(*) AS times_borrowed
FROM loans l
JOIN members m ON m.member_id = l.member_id
JOIN book_copies bc ON bc.copy_id = l.copy_id
JOIN books b ON b.book_id = bc.book_id
GROUP BY m.member_id, m.name, b.book_id, b.title
HAVING COUNT(*) > 1
ORDER BY times_borrowed DESC;


-- ============================================================
-- 12. Books commonly borrowed by the same members
-- Counts distinct members who borrowed both books
-- ============================================================
SELECT
    b1.title AS book_1,
    b2.title AS book_2,
    COUNT(DISTINCT l1.member_id) AS members_who_borrowed_both
FROM loans l1
JOIN loans l2
    ON l1.member_id = l2.member_id
   AND l1.loan_id < l2.loan_id
JOIN book_copies bc1 ON bc1.copy_id = l1.copy_id
JOIN book_copies bc2 ON bc2.copy_id = l2.copy_id
JOIN books b1 ON b1.book_id = bc1.book_id
JOIN books b2 ON b2.book_id = bc2.book_id
WHERE b1.book_id <> b2.book_id
GROUP BY b1.book_id, b1.title, b2.book_id, b2.title
ORDER BY members_who_borrowed_both DESC
LIMIT 20;


-- ============================================================
-- 13. Compare each author's borrowing total with the overall average
-- ============================================================
WITH author_loans AS (
    SELECT
        a.author_id,
        a.author_name,
        COUNT(l.loan_id) AS total_loans
    FROM authors a
    LEFT JOIN books b ON b.author_id = a.author_id
    LEFT JOIN book_copies bc ON bc.book_id = b.book_id
    LEFT JOIN loans l ON l.copy_id = bc.copy_id
    GROUP BY a.author_id, a.author_name
)
SELECT
    author_name,
    total_loans,
    ROUND(AVG(total_loans) OVER (), 2) AS average_author_loans,
    CASE
        WHEN total_loans > AVG(total_loans) OVER ()
            THEN 'Above average'
        WHEN total_loans < AVG(total_loans) OVER ()
            THEN 'Below average'
        ELSE 'Average'
    END AS comparison
FROM author_loans
ORDER BY total_loans DESC;


-- ============================================================
-- 14. Find the latest loan for every member using ROW_NUMBER
-- ============================================================
WITH ranked_loans AS (
    SELECT
        l.loan_id,
        l.member_id,
        l.issue_date,
        l.due_date,
        l.return_date,
        ROW_NUMBER() OVER (
            PARTITION BY l.member_id
            ORDER BY l.issue_date DESC, l.loan_id DESC
        ) AS rn
    FROM loans l
)
SELECT
    m.member_id,
    m.name,
    rl.loan_id,
    rl.issue_date,
    rl.due_date,
    rl.return_date
FROM ranked_loans rl
JOIN members m ON m.member_id = rl.member_id
WHERE rl.rn = 1
ORDER BY rl.issue_date DESC;


-- ============================================================
-- 15. Fine payment rate
-- ============================================================
SELECT
    COUNT(*) AS total_fines,
    SUM(CASE WHEN paid_status = 'Paid' THEN 1 ELSE 0 END) AS paid_fines,
    SUM(CASE WHEN paid_status = 'Unpaid' THEN 1 ELSE 0 END) AS unpaid_fines,
    ROUND(
        100 * SUM(CASE WHEN paid_status = 'Paid' THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0),
        2
    ) AS paid_rate_percentage
FROM fines;
