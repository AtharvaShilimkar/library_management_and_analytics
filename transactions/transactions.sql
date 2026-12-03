USE library_management;

-- =========================================================
-- TRANSACTION WORKFLOWS
-- =========================================================

-- 1. ISSUE A BOOK SAFELY
-- Replace <copy_id> with an AVAILABLE copy.
-- Replace <member_id> with the borrowing member.

START TRANSACTION;

INSERT INTO loans (copy_id, member_id, issue_date, due_date)
VALUES (<copy_id>, <member_id>, CURDATE(),
        DATE_ADD(CURDATE(), INTERVAL 14 DAY));

UPDATE book_copies
SET status = 'Borrowed'
WHERE copy_id = <copy_id>
  AND status = 'Available';

-- Verify before committing:
SELECT * FROM loans ORDER BY loan_id DESC LIMIT 1;
SELECT copy_id, status
FROM book_copies
WHERE copy_id = <copy_id>;

-- If correct:
COMMIT;

-- If incorrect:
-- ROLLBACK;


-- 2. RETURN A BOOK SAFELY
-- Replace <loan_id> and <copy_id> with actual values.

START TRANSACTION;

UPDATE loans
SET return_date = CURDATE()
WHERE loan_id = <loan_id>
  AND return_date IS NULL;

UPDATE book_copies
SET status = 'Available'
WHERE copy_id = <copy_id>
  AND status = 'Borrowed';

SELECT loan_id, copy_id, member_id, issue_date, due_date, return_date
FROM loans
WHERE loan_id = <loan_id>;

SELECT copy_id, status
FROM book_copies
WHERE copy_id = <copy_id>;

COMMIT;

-- If incorrect:
-- ROLLBACK;


-- 3. PAY A FINE
-- Replace <fine_id> with the actual unpaid fine.

UPDATE fines
SET paid_status = 'Paid',
    paid_date = CURDATE()
WHERE fine_id = <fine_id>
  AND paid_status = 'Unpaid';

SELECT fine_id, loan_id, amount, paid_status, paid_date
FROM fines
WHERE fine_id = <fine_id>;
