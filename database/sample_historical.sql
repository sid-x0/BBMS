-- ============================================================
-- Historical Donations & Blood Issues (import BEFORE triggers.sql)
-- These records are for display/reporting; stock is set in sample_data.sql
-- ============================================================

USE blood_bank_db;

INSERT INTO Donation (donor_id, blood_bank_id, blood_group, units_donated, donation_date, hemoglobin_level, notes) VALUES
(1, 1, 'O+', 1, '2025-12-10 10:00:00', 14.2, 'Regular donor'),
(2, 2, 'A+', 1, '2025-11-20 11:00:00', 13.8, NULL),
(3, 1, 'B+', 1, '2025-10-05 09:30:00', 14.5, NULL),
(5, 3, 'O-', 1, '2025-09-15 14:00:00', 13.5, 'Rare blood group'),
(6, 1, 'A-', 1, '2026-01-05 10:00:00', 14.0, NULL),
(7, 1, 'B-', 1, '2025-08-22 11:30:00', 13.9, NULL),
(8, 1, 'O+', 1, '2025-12-28 15:00:00', 14.3, NULL),
(10, 1, 'B+', 1, '2025-11-10 09:00:00', 14.1, NULL),
(11, 3, 'A+', 1, '2025-07-18 10:30:00', 13.7, NULL),
(13, 2, 'B+', 1, '2026-02-01 11:00:00', 14.4, NULL),
(14, 1, 'A+', 1, '2025-06-30 13:00:00', 13.6, NULL),
(15, 3, 'O-', 1, '2025-10-12 10:00:00', 14.0, NULL),
(17, 2, 'B-', 1, '2025-09-01 12:00:00', 13.8, NULL),
(18, 1, 'A-', 1, '2025-12-15 09:00:00', 14.2, NULL),
(19, 2, 'O+', 1, '2025-11-25 14:30:00', 14.5, NULL);

INSERT INTO Blood_Issue (patient_id, blood_bank_id, request_id, blood_group, units_issued, issue_date, issued_by, notes) VALUES
(5, 3, 5, 'O-', 4, '2026-03-29 09:00:00', 1, 'Issued to oncology'),
(8, 1, 8, 'O+', 2, '2026-02-21 11:00:00', 1, 'Thalassemia treatment'),
(1, 1, 1, 'O+', 2, '2026-04-03 08:00:00', 1, 'Hip surgery'),
(3, 1, 3, 'B+', 2, '2026-04-12 07:00:00', 1, 'Trauma - partial issue'),
(10, 2, 10, 'B+', 2, '2026-04-22 08:00:00', 1, 'Dengue critical care'),
(14, 3, 14, 'A+', 1, '2026-05-07 10:00:00', 1, 'Sickle cell transfusion'),
(2, 2, NULL, 'A+', 1, '2026-03-10 14:00:00', 1, 'Direct issue'),
(4, 3, NULL, 'AB+', 1, '2026-04-14 11:00:00', 1, 'Maternity direct'),
(9, 3, NULL, 'A+', 1, '2026-04-20 09:00:00', 1, 'Pre-surgery'),
(12, 5, NULL, 'O+', 1, '2026-03-20 15:00:00', 1, 'Diabetes care'),
(7, 5, NULL, 'B-', 1, '2026-04-10 10:00:00', 1, 'Liver patient'),
(11, 4, NULL, 'AB-', 1, '2026-04-24 16:00:00', 1, 'Emergency OR');
