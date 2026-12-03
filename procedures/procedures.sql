-- Library Management & Analytics System
-- procedures/procedures.sql
-- Stored procedures for reusable library operations

USE library_management;

-- ============================================================
-- 1. Issue a book copy
-- ============================================================
DELIMITER $$

CREATE PROCEDURE issue_book(
    IN p_copy_id INT,
    IN p_member_id INT,
    IN p_due_date DATE
)
BEGIN
    DECLARE v_status VARCHAR(20);
    DECLARE v_member_exists INT DEFAULT 0;

    SELECT COUNT(*)
    INTO v_member_exists
    FROM members
    WHERE member_id = p_member_id;

    IF v_member_exists = 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Member does not exist';
    END IF;

    SELECT status
    INTO v_status
    FROM book_copies
    WHERE copy_id = p_copy_id;

    IF v_status IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Book copy does not exist';
    END IF;

    IF v_status <> 'Available' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Book copy is not available';
    END IF;

    INSERT INTO loans (
        copy_id,
        member_id,
        issue_date,
        due_date
    )
    VALUES (
        p_copy_id,
        p_member_id,
        CURDATE(),
        p_due_date
    );

    UPDATE book_copies
    SET status = 'Borrowed'
    WHERE copy_id = p_copy_id;
END$$

DELIMITER ;


-- ============================================================
-- 2. Return a book copy
-- ============================================================
DELIMITER $$

CREATE PROCEDURE return_book(
    IN p_loan_id INT
)
BEGIN
    DECLARE v_copy_id INT;
    DECLARE v_return_date DATE;

    SELECT copy_id, return_date
    INTO v_copy_id, v_return_date
    FROM loans
    WHERE loan_id = p_loan_id;

    IF v_copy_id IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Loan does not exist';
    END IF;

    IF v_return_date IS NOT NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Book has already been returned';
    END IF;

    UPDATE loans
    SET return_date = CURDATE()
    WHERE loan_id = p_loan_id;

    UPDATE book_copies
    SET status = 'Available'
    WHERE copy_id = v_copy_id;
END$$

DELIMITER ;


-- ============================================================
-- 3. Pay a fine
-- ============================================================
DELIMITER $$

CREATE PROCEDURE pay_fine(
    IN p_fine_id INT
)
BEGIN
    DECLARE v_status VARCHAR(20);

    SELECT paid_status
    INTO v_status
    FROM fines
    WHERE fine_id = p_fine_id;

    IF v_status IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Fine does not exist';
    END IF;

    IF v_status = 'Paid' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Fine is already paid';
    END IF;

    UPDATE fines
    SET
        paid_status = 'Paid',
        paid_date = CURDATE()
    WHERE fine_id = p_fine_id;
END$$

DELIMITER ;


-- ============================================================
-- 4. Get member borrowing summary
-- ============================================================
DELIMITER $$

CREATE PROCEDURE member_summary(
    IN p_member_id INT
)
BEGIN
    SELECT
        m.member_id,
        m.name,
        COUNT(l.loan_id) AS total_loans,
        COUNT(
            CASE
                WHEN l.return_date IS NULL THEN l.loan_id
            END
        ) AS active_loans,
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
    WHERE m.member_id = p_member_id
    GROUP BY m.member_id, m.name;
END$$

DELIMITER ;


-- Example calls:
-- CALL issue_book(2, 6, DATE_ADD(CURDATE(), INTERVAL 14 DAY));
-- CALL return_book(7971);
-- CALL pay_fine(50);
-- CALL member_summary(6);
