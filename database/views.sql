-- ============================================================
-- Blood Bank Management System - VIEWS
-- View 1: Available blood stock
-- View 2: Pending blood requests
-- ============================================================

USE blood_bank_db;

-- ------------------------------------------------------------
-- VIEW 1: Available blood stock with bank details and alerts
-- Shows all stock rows with low-stock warning flag
-- ------------------------------------------------------------
DROP VIEW IF EXISTS v_available_blood_stock;
CREATE VIEW v_available_blood_stock AS
SELECT
    bs.stock_id,
    bb.blood_bank_id,
    bb.bank_name,
    bb.city AS bank_city,
    bs.blood_group,
    bs.units_available,
    bs.minimum_threshold,
    CASE
        WHEN bs.units_available <= bs.minimum_threshold THEN 'LOW STOCK'
        WHEN bs.units_available = 0 THEN 'OUT OF STOCK'
        ELSE 'AVAILABLE'
    END AS stock_status,
    bs.last_updated
FROM Blood_Stock bs
INNER JOIN Blood_Bank bb ON bs.blood_bank_id = bb.blood_bank_id
ORDER BY bb.bank_name, bs.blood_group;

-- ------------------------------------------------------------
-- VIEW 2: Pending blood requests with patient and hospital info
-- ------------------------------------------------------------
DROP VIEW IF EXISTS v_pending_blood_requests;
CREATE VIEW v_pending_blood_requests AS
SELECT
    br.request_id,
    br.request_date,
    br.blood_group,
    br.units_requested,
    br.urgency,
    br.status,
    p.patient_id,
    p.full_name AS patient_name,
    p.contact_phone AS patient_phone,
    h.hospital_id,
    h.hospital_name,
    h.city AS hospital_city,
    h.contact_phone AS hospital_phone,
    br.notes
FROM Blood_Request br
INNER JOIN Patient p ON br.patient_id = p.patient_id
INNER JOIN Hospital h ON br.hospital_id = h.hospital_id
WHERE br.status = 'Pending'
ORDER BY
    FIELD(br.urgency, 'Critical', 'High', 'Medium', 'Low'),
    br.request_date ASC;
