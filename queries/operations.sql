USE library_management;

-- =========================================================
-- LIBRARY MANAGEMENT & ANALYTICS
-- CORE OPERATIONS
-- =========================================================

-- 1. FIND BOOKS BY CATEGORY
SELECT b.title, a.author_name, c.category_name
FROM books b
INNER JOIN authors a ON b.author_id = a.author_id
INNER JOIN categories c ON b.category_id = c.category_id
WHERE c.category_name = 'Philosophy';

-- 2. CHECK AVAILABLE COPIES
SELECT bc.copy_id, b.title, bc.status
FROM book_copies bc
INNER JOIN books b ON bc.book_id = b.book_id
WHERE bc.status = 'Available';

-- 3. AVAILABLE COPIES PER BOOK
SELECT b.title, COUNT(bc.copy_id) AS available_copies
FROM books b
INNER JOIN book_copies bc ON b.book_id = bc.book_id
WHERE bc.status = 'Available'
GROUP BY b.book_id, b.title;

-- 4. MEMBER BORROWING HISTORY
SELECT m.name, b.title, l.issue_date, l.due_date, l.return_date
FROM members m
INNER JOIN loans l ON m.member_id = l.member_id
INNER JOIN book_copies bc ON l.copy_id = bc.copy_id
INNER JOIN books b ON bc.book_id = b.book_id;

-- 5. CURRENTLY BORROWED BOOKS
SELECT m.name, b.title, l.issue_date, l.due_date
FROM members m
INNER JOIN loans l ON m.member_id = l.member_id
INNER JOIN book_copies bc ON l.copy_id = bc.copy_id
INNER JOIN books b ON bc.book_id = b.book_id
WHERE l.return_date IS NULL;

-- 6. OVERDUE BOOKS
SELECT m.name, b.title, l.due_date,
       DATEDIFF(CURDATE(), l.due_date) AS days_overdue
FROM members m
INNER JOIN loans l ON m.member_id = l.member_id
INNER JOIN book_copies bc ON l.copy_id = bc.copy_id
INNER JOIN books b ON bc.book_id = b.book_id
WHERE l.return_date IS NULL
  AND l.due_date < CURDATE();

-- 7. UNPAID FINES
SELECT m.name, f.amount, f.paid_status
FROM members m
INNER JOIN loans l ON m.member_id = l.member_id
INNER JOIN fines f ON l.loan_id = f.loan_id
WHERE f.paid_status = 'Unpaid';

-- 8. TOTAL UNPAID FINE PER MEMBER
SELECT m.member_id, m.name,
       SUM(f.amount) AS total_unpaid_fine
FROM members m
INNER JOIN loans l ON m.member_id = l.member_id
INNER JOIN fines f ON l.loan_id = f.loan_id
WHERE f.paid_status = 'Unpaid'
GROUP BY m.member_id, m.name;

-- 9. MEMBERS WITH UNPAID FINES ABOVE ₹100
SELECT m.member_id, m.name,
       SUM(f.amount) AS total_unpaid_fine
FROM members m
INNER JOIN loans l ON m.member_id = l.member_id
INNER JOIN fines f ON l.loan_id = f.loan_id
WHERE f.paid_status = 'Unpaid'
GROUP BY m.member_id, m.name
HAVING total_unpaid_fine > 100;

-- 10. FINE CALCULATION FOR A RETURNED LATE BOOK
-- New-project business rule: ₹10 per overdue day.
SELECT l.loan_id, m.name, b.title, l.due_date, l.return_date,
       DATEDIFF(l.return_date, l.due_date) AS days_overdue,
       DATEDIFF(l.return_date, l.due_date) * 10 AS calculated_fine
FROM loans l
INNER JOIN members m ON l.member_id = m.member_id
INNER JOIN book_copies bc ON l.copy_id = bc.copy_id
INNER JOIN books b ON bc.book_id = b.book_id
WHERE l.return_date IS NOT NULL
  AND l.return_date > l.due_date;

-- 11. FINE CALCULATION FOR A CURRENTLY OVERDUE BOOK
SELECT l.loan_id, m.name, b.title, l.due_date,
       DATEDIFF(CURDATE(), l.due_date) AS days_overdue,
       DATEDIFF(CURDATE(), l.due_date) * 10 AS calculated_fine
FROM loans l
INNER JOIN members m ON l.member_id = m.member_id
INNER JOIN book_copies bc ON l.copy_id = bc.copy_id
INNER JOIN books b ON bc.book_id = b.book_id
WHERE l.return_date IS NULL
  AND l.due_date < CURDATE();
