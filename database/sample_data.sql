-- ============================================================
-- Blood Bank Management System - SAMPLE DATA
-- 15-20+ records in major tables, varied blood groups & statuses
-- ============================================================

USE blood_bank_db;

-- Blood Banks (3)
INSERT INTO Blood_Bank (bank_name, address, city, contact_phone, contact_email, license_number, established_date) VALUES
('City Central Blood Bank', '123 Health Avenue', 'Mumbai', '022-12345678', 'central@bloodbank.in', 'BB-MH-001', '1995-06-15'),
('LifeLine Blood Centre', '45 Medical Park Road', 'Pune', '020-87654321', 'lifeline@bloodbank.in', 'BB-MH-002', '2001-03-20'),
('Hope Blood Services', '78 Charity Lane', 'Nagpur', '0712-9988776', 'hope@bloodbank.in', 'BB-MH-003', '2010-11-01');

-- Admin (default password: admin123 — hashed on first Flask login)
INSERT INTO Admin (username, password_hash, full_name, email, role) VALUES
('admin', 'admin123', 'System Administrator', 'admin@bloodbank.in', 'admin'),
('manager', 'admin123', 'Blood Bank Manager', 'manager@bloodbank.in', 'manager');

-- Hospitals (5)
INSERT INTO Hospital (hospital_name, address, city, contact_phone, contact_email, registration_no) VALUES
('Apollo General Hospital', 'Plot 12, Sector 5', 'Mumbai', '022-11112222', 'apollo@gov.in', 'HOS-MH-101'),
('Fortis Care Hospital', '88 Wellness Street', 'Pune', '020-33334444', 'fortis@care.in', 'HOS-MH-102'),
('City Medical Centre', '22 Emergency Road', 'Mumbai', '022-55556666', 'citymed@in', 'HOS-MH-103'),
('Green Valley Hospital', '5 Hill View', 'Nagpur', '0712-77778888', 'green@valley.in', 'HOS-MH-104'),
('Sunrise Multispeciality', '99 Lake Road', 'Pune', '020-99990000', 'sunrise@hosp.in', 'HOS-MH-105');

-- Initial Blood Stock (all groups x 3 banks = 24 rows)
INSERT INTO Blood_Stock (blood_bank_id, blood_group, units_available, minimum_threshold) VALUES
(1,'A+',25,5),(1,'A-',12,5),(1,'B+',30,5),(1,'B-',8,5),(1,'AB+',10,5),(1,'AB-',5,5),(1,'O+',40,5),(1,'O-',15,5),
(2,'A+',18,5),(2,'A-',6,5),(2,'B+',22,5),(2,'B-',4,5),(2,'AB+',8,5),(2,'AB-',3,5),(2,'O+',35,5),(2,'O-',10,5),
(3,'A+',15,5),(3,'A-',5,5),(3,'B+',20,5),(3,'B-',6,5),(3,'AB+',7,5),(3,'AB-',2,5),(3,'O+',28,5),(3,'O-',8,5);

-- Donors (20)
INSERT INTO Donor (full_name, age, gender, blood_group, contact_phone, email, address, last_donation_date) VALUES
('Rahul Sharma', 28, 'Male', 'O+', '9876543210', 'rahul.s@email.com', 'Andheri West, Mumbai', '2025-12-10'),
('Priya Patel', 32, 'Female', 'A+', '9876543211', 'priya.p@email.com', 'Koregaon Park, Pune', '2025-11-20'),
('Amit Kumar', 24, 'Male', 'B+', '9876543212', 'amit.k@email.com', 'Bandra, Mumbai', '2025-10-05'),
('Sneha Desai', 35, 'Female', 'AB+', '9876543213', 'sneha.d@email.com', 'Viman Nagar, Pune', NULL),
('Vikram Singh', 40, 'Male', 'O-', '9876543214', 'vikram.s@email.com', 'Civil Lines, Nagpur', '2025-09-15'),
('Anita Reddy', 29, 'Female', 'A-', '9876543215', 'anita.r@email.com', 'Hitech City, Hyderabad', '2026-01-05'),
('Mohammed Ali', 45, 'Male', 'B-', '9876543216', NULL, 'Dadar, Mumbai', '2025-08-22'),
('Kavita Nair', 27, 'Female', 'O+', '9876543217', 'kavita.n@email.com', 'Thane, Mumbai', '2025-12-28'),
('Suresh Iyer', 38, 'Male', 'AB-', '9876543218', 'suresh.i@email.com', 'Kothrud, Pune', NULL),
('Deepa Joshi', 31, 'Female', 'B+', '9876543219', 'deepa.j@email.com', 'Worli, Mumbai', '2025-11-10'),
('Rajesh Gupta', 50, 'Male', 'A+', '9876543220', 'rajesh.g@email.com', 'Sitabuldi, Nagpur', '2025-07-18'),
('Meera Krishnan', 26, 'Female', 'O+', '9876543221', 'meera.k@email.com', 'Powai, Mumbai', NULL),
('Arjun Mehta', 33, 'Male', 'B+', '9876543222', 'arjun.m@email.com', 'Camp, Pune', '2026-02-01'),
('Lakshmi Venkat', 42, 'Female', 'A+', '9876543223', NULL, 'Malad, Mumbai', '2025-06-30'),
('Harish Pillai', 36, 'Male', 'O-', '9876543224', 'harish.p@email.com', 'Dharampeth, Nagpur', '2025-10-12'),
('Nisha Kapoor', 23, 'Female', 'AB+', '9876543225', 'nisha.k@email.com', 'Juhu, Mumbai', NULL),
('Ganesh More', 41, 'Male', 'B-', '9876543226', 'ganesh.m@email.com', 'Hadapsar, Pune', '2025-09-01'),
('Pooja Shah', 30, 'Female', 'A-', '9876543227', 'pooja.s@email.com', 'Ghatkopar, Mumbai', '2025-12-15'),
('Sanjay Verma', 34, 'Male', 'O+', '9876543228', 'sanjay.v@email.com', 'Wakad, Pune', '2025-11-25'),
('Ritu Agarwal', 37, 'Female', 'B+', '9876543229', 'ritu.a@email.com', 'Nagpur East', '2025-08-08');

-- Patients (18)
INSERT INTO Patient (full_name, age, gender, blood_group, contact_phone, medical_history, hospital_id, admission_date) VALUES
('Patient One Kumar', 55, 'Male', 'O+', '9123456701', 'Surgery - hip replacement', 1, '2026-04-01'),
('Patient Two Singh', 42, 'Female', 'A+', '9123456702', 'Anemia treatment', 2, '2026-04-05'),
('Patient Three Rao', 38, 'Male', 'B+', '9123456703', 'Accident trauma', 1, '2026-04-10'),
('Patient Four Mehta', 29, 'Female', 'AB+', '9123456704', 'Childbirth complications', 3, '2026-04-12'),
('Patient Five Khan', 61, 'Male', 'O-', '9123456705', 'Cancer chemotherapy', 4, '2026-03-28'),
('Patient Six Joshi', 33, 'Female', 'A-', '9123456706', 'Kidney transplant prep', 2, '2026-04-15'),
('Patient Seven Das', 47, 'Male', 'B-', '9123456707', 'Liver disease', 5, '2026-04-08'),
('Patient Eight Roy', 25, 'Female', 'O+', '9123456708', 'Thalassemia', 1, '2026-02-20'),
('Patient Nine Bose', 52, 'Male', 'A+', '9123456709', 'Heart surgery', 3, '2026-04-18'),
('Patient Ten Pillai', 36, 'Female', 'B+', '9123456710', 'Dengue hemorrhagic fever', 2, '2026-04-20'),
('Patient Eleven Shah', 44, 'Male', 'AB-', '9123456711', 'Emergency surgery', 4, '2026-04-22'),
('Patient Twelve Nair', 58, 'Female', 'O+', '9123456712', 'Diabetes ulcer treatment', 5, '2026-03-15'),
('Patient Thirteen Gupta', 31, 'Male', 'B+', '9123456713', 'Road accident', 1, '2026-05-01'),
('Patient Fourteen Reddy', 27, 'Female', 'A+', '9123456714', 'Sickle cell crisis', 3, '2026-05-05'),
('Patient Fifteen Ali', 49, 'Male', 'O-', '9123456715', 'Gastrointestinal bleeding', 2, '2026-05-08'),
('Patient Sixteen Iyer', 34, 'Female', 'AB+', '9123456716', 'Post-operative care', 4, '2026-05-10'),
('Patient Seventeen Verma', 40, 'Male', 'A-', '9123456717', 'Burn injuries', 5, '2026-05-12'),
('Patient Eighteen Kapoor', 22, 'Female', 'B-', '9123456718', 'Blood disorder', 1, '2026-05-15');

-- Blood Requests (20) - varied statuses
INSERT INTO Blood_Request (patient_id, hospital_id, blood_group, units_requested, urgency, request_date, status, approved_by, approval_date, notes) VALUES
(1, 1, 'O+', 2, 'High', '2026-04-02 09:00:00', 'Approved', 1, '2026-04-02 10:00:00', 'Urgent surgery'),
(2, 2, 'A+', 1, 'Medium', '2026-04-06 11:00:00', 'Pending', NULL, NULL, 'Scheduled transfusion'),
(3, 1, 'B+', 3, 'Critical', '2026-04-11 08:30:00', 'Approved', 1, '2026-04-11 09:00:00', 'Accident case'),
(4, 3, 'AB+', 2, 'High', '2026-04-13 14:00:00', 'Pending', NULL, NULL, 'Maternity ward'),
(5, 4, 'O-', 4, 'Critical', '2026-03-29 07:00:00', 'Issued', 1, '2026-03-29 08:00:00', 'Oncology unit'),
(6, 2, 'A-', 2, 'Medium', '2026-04-16 10:00:00', 'Rejected', 1, '2026-04-16 11:00:00', 'Insufficient donor match'),
(7, 5, 'B-', 1, 'Low', '2026-04-09 16:00:00', 'Pending', NULL, NULL, 'Routine requirement'),
(8, 1, 'O+', 2, 'High', '2026-02-21 09:00:00', 'Issued', 1, '2026-02-21 10:00:00', 'Thalassemia patient'),
(9, 3, 'A+', 2, 'Medium', '2026-04-19 12:00:00', 'Pending', NULL, NULL, 'Cardiac surgery prep'),
(10, 2, 'B+', 3, 'Critical', '2026-04-21 06:00:00', 'Approved', 1, '2026-04-21 07:00:00', 'Dengue - critical'),
(11, 4, 'AB-', 1, 'High', '2026-04-23 15:00:00', 'Pending', NULL, NULL, 'Emergency OR'),
(12, 5, 'O+', 1, 'Low', '2026-03-16 11:00:00', 'Cancelled', NULL, NULL, 'Patient recovered'),
(13, 1, 'B+', 2, 'High', '2026-05-02 08:00:00', 'Pending', NULL, NULL, 'Accident trauma'),
(14, 3, 'A+', 1, 'Medium', '2026-05-06 13:00:00', 'Approved', 1, '2026-05-06 14:00:00', 'Sickle cell'),
(15, 2, 'O-', 3, 'Critical', '2026-05-09 07:30:00', 'Pending', NULL, NULL, 'GI bleeding'),
(16, 4, 'AB+', 2, 'Medium', '2026-05-11 10:00:00', 'Rejected', 1, '2026-05-11 11:00:00', 'Stock reserved'),
(17, 5, 'A-', 2, 'High', '2026-05-13 09:00:00', 'Pending', NULL, NULL, 'Burn unit'),
(18, 1, 'B-', 1, 'Low', '2026-05-16 14:00:00', 'Pending', NULL, NULL, 'Blood disorder clinic'),
(1, 1, 'O+', 1, 'Medium', '2026-05-20 10:00:00', 'Pending', NULL, NULL, 'Follow-up transfusion'),
(3, 1, 'B+', 1, 'Low', '2026-05-22 11:00:00', 'Approved', 1, '2026-05-22 12:00:00', 'Additional units');

-- Donations & Blood_Issue: import sample_historical.sql BEFORE triggers.sql

