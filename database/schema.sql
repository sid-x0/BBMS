-- ============================================================
-- Blood Bank Management System - Database Schema
-- Normalized MySQL database with PKs, FKs, and constraints
-- ============================================================

DROP DATABASE IF EXISTS blood_bank_db;
CREATE DATABASE blood_bank_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE blood_bank_db;

-- ------------------------------------------------------------
-- Table 1: Blood_Bank (parent - referenced by stock, donations)
-- ------------------------------------------------------------
CREATE TABLE Blood_Bank (
    blood_bank_id   INT AUTO_INCREMENT PRIMARY KEY,
    bank_name       VARCHAR(100) NOT NULL,
    address         VARCHAR(255) NOT NULL,
    city            VARCHAR(80) NOT NULL,
    contact_phone   VARCHAR(20) NOT NULL,
    contact_email   VARCHAR(100),
    license_number  VARCHAR(50) NOT NULL UNIQUE,
    established_date DATE,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table 2: Admin (authentication)
-- ------------------------------------------------------------
CREATE TABLE Admin (
    admin_id        INT AUTO_INCREMENT PRIMARY KEY,
    username        VARCHAR(50) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    full_name       VARCHAR(100) NOT NULL,
    email           VARCHAR(100) NOT NULL UNIQUE,
    role            VARCHAR(30) DEFAULT 'admin',
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table 3: Donor
-- ------------------------------------------------------------
CREATE TABLE Donor (
    donor_id        INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(100) NOT NULL,
    age             INT NOT NULL CHECK (age >= 18 AND age <= 65),
    gender          ENUM('Male', 'Female', 'Other') NOT NULL,
    blood_group     ENUM('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-') NOT NULL,
    contact_phone   VARCHAR(20) NOT NULL,
    email           VARCHAR(100),
    address         VARCHAR(255),
    last_donation_date DATE,
    is_active       TINYINT(1) DEFAULT 1,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table 4: Blood_Stock (units per blood group per bank)
-- ------------------------------------------------------------
CREATE TABLE Blood_Stock (
    stock_id        INT AUTO_INCREMENT PRIMARY KEY,
    blood_bank_id   INT NOT NULL,
    blood_group     ENUM('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-') NOT NULL,
    units_available INT NOT NULL DEFAULT 0 CHECK (units_available >= 0),
    minimum_threshold INT DEFAULT 5,
    last_updated    TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (blood_bank_id) REFERENCES Blood_Bank(blood_bank_id) ON DELETE CASCADE,
    UNIQUE KEY uk_bank_blood_group (blood_bank_id, blood_group)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table 5: Hospital
-- ------------------------------------------------------------
CREATE TABLE Hospital (
    hospital_id     INT AUTO_INCREMENT PRIMARY KEY,
    hospital_name   VARCHAR(150) NOT NULL,
    address         VARCHAR(255) NOT NULL,
    city            VARCHAR(80) NOT NULL,
    contact_phone   VARCHAR(20) NOT NULL,
    contact_email   VARCHAR(100),
    registration_no VARCHAR(50) UNIQUE,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table 6: Patient
-- ------------------------------------------------------------
CREATE TABLE Patient (
    patient_id      INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(100) NOT NULL,
    age             INT NOT NULL CHECK (age > 0),
    gender          ENUM('Male', 'Female', 'Other') NOT NULL,
    blood_group     ENUM('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-') NOT NULL,
    contact_phone   VARCHAR(20) NOT NULL,
    medical_history TEXT,
    hospital_id     INT,
    admission_date  DATE,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (hospital_id) REFERENCES Hospital(hospital_id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table 7: Blood_Request
-- ------------------------------------------------------------
CREATE TABLE Blood_Request (
    request_id      INT AUTO_INCREMENT PRIMARY KEY,
    patient_id      INT NOT NULL,
    hospital_id     INT NOT NULL,
    blood_group     ENUM('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-') NOT NULL,
    units_requested INT NOT NULL CHECK (units_requested > 0),
    urgency         ENUM('Low', 'Medium', 'High', 'Critical') DEFAULT 'Medium',
    request_date    DATETIME DEFAULT CURRENT_TIMESTAMP,
    status          ENUM('Pending', 'Approved', 'Rejected', 'Issued', 'Cancelled') DEFAULT 'Pending',
    approved_by     INT,
    approval_date   DATETIME,
    notes           TEXT,
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (hospital_id) REFERENCES Hospital(hospital_id) ON DELETE CASCADE,
    FOREIGN KEY (approved_by) REFERENCES Admin(admin_id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table 8: Donation (links donor and blood bank)
-- ------------------------------------------------------------
CREATE TABLE Donation (
    donation_id     INT AUTO_INCREMENT PRIMARY KEY,
    donor_id        INT NOT NULL,
    blood_bank_id   INT NOT NULL,
    blood_group     ENUM('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-') NOT NULL,
    units_donated   INT NOT NULL DEFAULT 1 CHECK (units_donated > 0),
    donation_date   DATETIME DEFAULT CURRENT_TIMESTAMP,
    hemoglobin_level DECIMAL(4,1),
    notes           TEXT,
    FOREIGN KEY (donor_id) REFERENCES Donor(donor_id) ON DELETE CASCADE,
    FOREIGN KEY (blood_bank_id) REFERENCES Blood_Bank(blood_bank_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Table 9: Blood_Issue (issued blood to patients)
-- ------------------------------------------------------------
CREATE TABLE Blood_Issue (
    issue_id        INT AUTO_INCREMENT PRIMARY KEY,
    patient_id      INT NOT NULL,
    blood_bank_id   INT NOT NULL,
    request_id      INT,
    blood_group     ENUM('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-') NOT NULL,
    units_issued    INT NOT NULL CHECK (units_issued > 0),
    issue_date      DATETIME DEFAULT CURRENT_TIMESTAMP,
    issued_by       INT,
    notes           TEXT,
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (blood_bank_id) REFERENCES Blood_Bank(blood_bank_id) ON DELETE CASCADE,
    FOREIGN KEY (request_id) REFERENCES Blood_Request(request_id) ON DELETE SET NULL,
    FOREIGN KEY (issued_by) REFERENCES Admin(admin_id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- Indexes for common searches
CREATE INDEX idx_donor_blood_group ON Donor(blood_group);
CREATE INDEX idx_request_status ON Blood_Request(status);
CREATE INDEX idx_donation_date ON Donation(donation_date);
CREATE INDEX idx_issue_date ON Blood_Issue(issue_date);
