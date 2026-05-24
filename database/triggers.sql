-- ============================================================
-- Blood Bank Management System - TRIGGERS
-- Trigger 1: Increase stock after donation
-- Trigger 2: Decrease stock after blood issue
-- ============================================================

USE blood_bank_db;

DELIMITER //

-- ------------------------------------------------------------
-- TRIGGER 1: Auto INCREASE blood stock when a donation is recorded
-- Fires AFTER INSERT on Donation table
-- Updates Blood_Stock.units_available for matching bank + blood group
-- If no stock row exists, creates one with the donated units
-- ------------------------------------------------------------
DROP TRIGGER IF EXISTS trg_after_donation_increase_stock//
CREATE TRIGGER trg_after_donation_increase_stock
AFTER INSERT ON Donation
FOR EACH ROW
BEGIN
  DECLARE v_stock_exists INT DEFAULT 0;

  SELECT COUNT(*) INTO v_stock_exists
  FROM Blood_Stock
  WHERE blood_bank_id = NEW.blood_bank_id
    AND blood_group = NEW.blood_group;

  IF v_stock_exists > 0 THEN
    UPDATE Blood_Stock
    SET units_available = units_available + NEW.units_donated,
        last_updated = CURRENT_TIMESTAMP
    WHERE blood_bank_id = NEW.blood_bank_id
      AND blood_group = NEW.blood_group;
  ELSE
    INSERT INTO Blood_Stock (blood_bank_id, blood_group, units_available)
    VALUES (NEW.blood_bank_id, NEW.blood_group, NEW.units_donated);
  END IF;

  UPDATE Donor
  SET last_donation_date = DATE(NEW.donation_date)
  WHERE donor_id = NEW.donor_id;
END//

-- ------------------------------------------------------------
-- TRIGGER 2: Auto DECREASE blood stock when blood is issued
-- Fires AFTER INSERT on Blood_Issue table
-- Prevents negative stock by checking availability first
-- ------------------------------------------------------------
DROP TRIGGER IF EXISTS trg_before_issue_check_stock//
CREATE TRIGGER trg_before_issue_check_stock
BEFORE INSERT ON Blood_Issue
FOR EACH ROW
BEGIN
  DECLARE v_available INT DEFAULT 0;

  SELECT COALESCE(units_available, 0) INTO v_available
  FROM Blood_Stock
  WHERE blood_bank_id = NEW.blood_bank_id
    AND blood_group = NEW.blood_group;

  IF v_available < NEW.units_issued THEN
    SIGNAL SQLSTATE '45000'
    SET MESSAGE_TEXT = 'Insufficient blood stock for this issue.';
  END IF;
END//

DROP TRIGGER IF EXISTS trg_after_issue_decrease_stock//
CREATE TRIGGER trg_after_issue_decrease_stock
AFTER INSERT ON Blood_Issue
FOR EACH ROW
BEGIN
  UPDATE Blood_Stock
  SET units_available = units_available - NEW.units_issued,
      last_updated = CURRENT_TIMESTAMP
  WHERE blood_bank_id = NEW.blood_bank_id
    AND blood_group = NEW.blood_group;

  IF NEW.request_id IS NOT NULL THEN
    UPDATE Blood_Request
    SET status = 'Issued'
    WHERE request_id = NEW.request_id;
  END IF;
END//

DELIMITER ;
