-- ============================================================
-- Blood Bank Management System - STORED PROCEDURES & TRANSACTIONS
-- Procedure 1: Register new donor safely
-- Procedure 2: Process blood request safely
-- Transaction 1: Blood donation process
-- Transaction 2: Blood issue process
-- ============================================================

USE blood_bank_db;

DELIMITER //

-- ------------------------------------------------------------
-- STORED PROCEDURE 1: Register a new donor with validation
-- ------------------------------------------------------------
DROP PROCEDURE IF EXISTS sp_register_donor//
CREATE PROCEDURE sp_register_donor(
    IN p_full_name VARCHAR(100),
    IN p_age INT,
    IN p_gender VARCHAR(10),
    IN p_blood_group VARCHAR(5),
    IN p_contact_phone VARCHAR(20),
    IN p_email VARCHAR(100),
    IN p_address VARCHAR(255),
    OUT p_donor_id INT,
    OUT p_message VARCHAR(255)
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_donor_id = 0;
        SET p_message = 'Error: Failed to register donor. Check input data.';
    END;

    IF p_full_name IS NULL OR TRIM(p_full_name) = '' THEN
        SET p_donor_id = 0;
        SET p_message = 'Error: Donor name is required.';
    ELSEIF p_age < 18 OR p_age > 65 THEN
        SET p_donor_id = 0;
        SET p_message = 'Error: Donor age must be between 18 and 65.';
    ELSEIF p_contact_phone IS NULL OR TRIM(p_contact_phone) = '' THEN
        SET p_donor_id = 0;
        SET p_message = 'Error: Contact phone is required.';
    ELSE
        START TRANSACTION;

        INSERT INTO Donor (full_name, age, gender, blood_group, contact_phone, email, address)
        VALUES (p_full_name, p_age, p_gender, p_blood_group, p_contact_phone, p_email, p_address);

        SET p_donor_id = LAST_INSERT_ID();
        COMMIT;
        SET p_message = CONCAT('Success: Donor registered with ID ', p_donor_id);
    END IF;
END//

-- ------------------------------------------------------------
-- STORED PROCEDURE 2: Process blood request (approve/reject)
-- Validates stock before approval
-- ------------------------------------------------------------
DROP PROCEDURE IF EXISTS sp_process_blood_request//
CREATE PROCEDURE sp_process_blood_request(
    IN p_request_id INT,
    IN p_action VARCHAR(20),
    IN p_admin_id INT,
    IN p_blood_bank_id INT,
    OUT p_message VARCHAR(255)
)
BEGIN
    DECLARE v_status VARCHAR(20);
    DECLARE v_blood_group VARCHAR(5);
    DECLARE v_units INT;
    DECLARE v_available INT DEFAULT 0;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_message = 'Error: Failed to process blood request.';
    END;

    SELECT status, blood_group, units_requested
    INTO v_status, v_blood_group, v_units
    FROM Blood_Request
    WHERE request_id = p_request_id;

    IF v_status IS NULL THEN
        SET p_message = 'Error: Request not found.';
    ELSEIF v_status != 'Pending' THEN
        SET p_message = CONCAT('Error: Request is already ', v_status, '.');
    ELSEIF UPPER(p_action) = 'REJECT' THEN
        START TRANSACTION;
        UPDATE Blood_Request
        SET status = 'Rejected',
            approved_by = p_admin_id,
            approval_date = NOW()
        WHERE request_id = p_request_id;
        COMMIT;
        SET p_message = 'Success: Request rejected.';
    ELSEIF UPPER(p_action) = 'APPROVE' THEN
        SELECT COALESCE(SUM(units_available), 0) INTO v_available
        FROM Blood_Stock
        WHERE blood_bank_id = p_blood_bank_id
          AND blood_group = v_blood_group;

        IF v_available < v_units THEN
            SET p_message = CONCAT('Error: Insufficient stock. Available: ', v_available, ', Required: ', v_units);
        ELSE
            START TRANSACTION;
            UPDATE Blood_Request
            SET status = 'Approved',
                approved_by = p_admin_id,
                approval_date = NOW()
            WHERE request_id = p_request_id;
            COMMIT;
            SET p_message = 'Success: Request approved. Ready for blood issue.';
        END IF;
    ELSE
        SET p_message = 'Error: Invalid action. Use APPROVE or REJECT.';
    END IF;
END//

-- ------------------------------------------------------------
-- TRANSACTION 1: Complete blood donation process
-- Inserts donation record; trigger updates stock automatically
-- ------------------------------------------------------------
DROP PROCEDURE IF EXISTS sp_transaction_donation//
CREATE PROCEDURE sp_transaction_donation(
    IN p_donor_id INT,
    IN p_blood_bank_id INT,
    IN p_blood_group VARCHAR(5),
    IN p_units INT,
    IN p_hemoglobin DECIMAL(4,1),
    OUT p_donation_id INT,
    OUT p_message VARCHAR(255)
)
BEGIN
    DECLARE v_donor_exists INT DEFAULT 0;
    DECLARE v_donor_group VARCHAR(5);

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_donation_id = 0;
        SET p_message = 'Transaction rolled back: Donation failed.';
    END;

    SELECT COUNT(*), MAX(blood_group) INTO v_donor_exists, v_donor_group
    FROM Donor WHERE donor_id = p_donor_id AND is_active = 1;

    IF v_donor_exists = 0 THEN
        SET p_donation_id = 0;
        SET p_message = 'Error: Donor not found or inactive.';
    ELSEIF v_donor_group != p_blood_group THEN
        SET p_donation_id = 0;
        SET p_message = 'Error: Blood group does not match donor record.';
    ELSEIF p_units < 1 THEN
        SET p_donation_id = 0;
        SET p_message = 'Error: Units must be at least 1.';
    ELSE
        START TRANSACTION;

        INSERT INTO Donation (donor_id, blood_bank_id, blood_group, units_donated, hemoglobin_level)
        VALUES (p_donor_id, p_blood_bank_id, p_blood_group, p_units, p_hemoglobin);

        SET p_donation_id = LAST_INSERT_ID();

        COMMIT;
        SET p_message = CONCAT('Success: Donation recorded. ID=', p_donation_id, '. Stock updated by trigger.');
    END IF;
END//

-- ------------------------------------------------------------
-- TRANSACTION 2: Complete blood issue process
-- Inserts issue record; triggers decrease stock
-- ------------------------------------------------------------
DROP PROCEDURE IF EXISTS sp_transaction_blood_issue//
CREATE PROCEDURE sp_transaction_blood_issue(
    IN p_patient_id INT,
    IN p_blood_bank_id INT,
    IN p_request_id INT,
    IN p_blood_group VARCHAR(5),
    IN p_units INT,
    IN p_admin_id INT,
    OUT p_issue_id INT,
    OUT p_message VARCHAR(255)
)
BEGIN
    DECLARE v_available INT DEFAULT 0;
    DECLARE v_patient_exists INT DEFAULT 0;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_issue_id = 0;
        SET p_message = 'Transaction rolled back: Blood issue failed.';
    END;

    SELECT COUNT(*) INTO v_patient_exists FROM Patient WHERE patient_id = p_patient_id;

    IF v_patient_exists = 0 THEN
        SET p_issue_id = 0;
        SET p_message = 'Error: Patient not found.';
    ELSE
        SELECT COALESCE(units_available, 0) INTO v_available
        FROM Blood_Stock
        WHERE blood_bank_id = p_blood_bank_id AND blood_group = p_blood_group;

        IF v_available < p_units THEN
            SET p_issue_id = 0;
            SET p_message = CONCAT('Error: Insufficient stock (', v_available, ' units available).');
        ELSE
            START TRANSACTION;

            INSERT INTO Blood_Issue (patient_id, blood_bank_id, request_id, blood_group, units_issued, issued_by)
            VALUES (p_patient_id, p_blood_bank_id, p_request_id, p_blood_group, p_units, p_admin_id);

            SET p_issue_id = LAST_INSERT_ID();

            COMMIT;
            SET p_message = CONCAT('Success: Blood issued. Issue ID=', p_issue_id);
        END IF;
    END IF;
END//

DELIMITER ;
