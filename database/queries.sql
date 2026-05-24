-- ============================================================
-- Blood Bank Management System - DEMONSTRATION SQL QUERIES
-- JOIN, GROUP BY, HAVING, ORDER BY, aggregates, subqueries
-- ============================================================

USE blood_bank_db;

-- ------------------------------------------------------------
-- Query 1: Total blood units by blood group (GROUP BY + SUM)
-- ------------------------------------------------------------
SELECT blood_group, SUM(units_available) AS total_units
FROM Blood_Stock
GROUP BY blood_group
ORDER BY total_units DESC;

-- ------------------------------------------------------------
-- Query 2: Hospital-wise blood requests (INNER JOIN + COUNT)
-- ------------------------------------------------------------
SELECT h.hospital_name, h.city,
       COUNT(br.request_id) AS total_requests,
       SUM(CASE WHEN br.status = 'Pending' THEN 1 ELSE 0 END) AS pending_count
FROM Hospital h
INNER JOIN Blood_Request br ON h.hospital_id = br.hospital_id
GROUP BY h.hospital_id, h.hospital_name, h.city
ORDER BY total_requests DESC;

-- ------------------------------------------------------------
-- Query 3: Top donors by donation count (JOIN + GROUP BY + HAVING)
-- ------------------------------------------------------------
SELECT d.donor_id, d.full_name, d.blood_group,
       COUNT(dn.donation_id) AS donation_count,
       SUM(dn.units_donated) AS total_units_donated
FROM Donor d
INNER JOIN Donation dn ON d.donor_id = dn.donor_id
GROUP BY d.donor_id, d.full_name, d.blood_group
HAVING donation_count >= 1
ORDER BY donation_count DESC, total_units_donated DESC
LIMIT 10;

-- ------------------------------------------------------------
-- Query 4: Pending requests (uses view + ORDER BY urgency)
-- ------------------------------------------------------------
SELECT * FROM v_pending_blood_requests;

-- ------------------------------------------------------------
-- Query 5: Blood issued summary by month (aggregate + DATE)
-- ------------------------------------------------------------
SELECT DATE_FORMAT(issue_date, '%Y-%m') AS issue_month,
       blood_group,
       SUM(units_issued) AS units_issued,
       COUNT(*) AS issue_count
FROM Blood_Issue
GROUP BY DATE_FORMAT(issue_date, '%Y-%m'), blood_group
ORDER BY issue_month DESC, blood_group;

-- ------------------------------------------------------------
-- Query 6: Available stock with bank names (JOIN)
-- ------------------------------------------------------------
SELECT bb.bank_name, bs.blood_group, bs.units_available
FROM Blood_Stock bs
JOIN Blood_Bank bb ON bs.blood_bank_id = bb.blood_bank_id
WHERE bs.units_available > 0
ORDER BY bb.bank_name, bs.blood_group;

-- ------------------------------------------------------------
-- Query 7: Patients with more than one request (nested subquery)
-- ------------------------------------------------------------
SELECT p.patient_id, p.full_name, p.blood_group,
       (SELECT COUNT(*) FROM Blood_Request br WHERE br.patient_id = p.patient_id) AS request_count
FROM Patient p
WHERE p.patient_id IN (
    SELECT patient_id FROM Blood_Request GROUP BY patient_id HAVING COUNT(*) > 1
);

-- ------------------------------------------------------------
-- Query 8: Blood groups below threshold (subquery in WHERE)
-- ------------------------------------------------------------
SELECT blood_group, units_available
FROM Blood_Stock
WHERE units_available <= (
    SELECT AVG(minimum_threshold) FROM Blood_Stock
)
ORDER BY units_available ASC;

-- ------------------------------------------------------------
-- Query 9: Donors who never donated (LEFT JOIN + IS NULL)
-- ------------------------------------------------------------
SELECT d.donor_id, d.full_name, d.blood_group, d.contact_phone
FROM Donor d
LEFT JOIN Donation dn ON d.donor_id = dn.donor_id
WHERE dn.donation_id IS NULL AND d.is_active = 1;

-- ------------------------------------------------------------
-- Query 10: Average units issued per patient (nested aggregate)
-- ------------------------------------------------------------
SELECT AVG(patient_total) AS avg_units_per_patient
FROM (
    SELECT patient_id, SUM(units_issued) AS patient_total
    FROM Blood_Issue
    GROUP BY patient_id
) AS patient_issues;
