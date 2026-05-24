"""
Create and seed SQLite database (schema, views, triggers, sample data).
Run automatically when the Flask app starts if the database is missing.
"""

import os
import sqlite3

from config import DATABASE_PATH


def _schema_sql():
  return """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Blood_Bank (
    blood_bank_id INTEGER PRIMARY KEY AUTOINCREMENT,
    bank_name TEXT NOT NULL,
    address TEXT NOT NULL,
    city TEXT NOT NULL,
    contact_phone TEXT NOT NULL,
    contact_email TEXT,
    license_number TEXT NOT NULL UNIQUE,
    established_date TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS Admin (
    admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    role TEXT DEFAULT 'admin',
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS Donor (
    donor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    age INTEGER NOT NULL CHECK (age >= 18 AND age <= 65),
    gender TEXT NOT NULL,
    blood_group TEXT NOT NULL,
    contact_phone TEXT NOT NULL,
    email TEXT,
    address TEXT,
    last_donation_date TEXT,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS Blood_Stock (
    stock_id INTEGER PRIMARY KEY AUTOINCREMENT,
    blood_bank_id INTEGER NOT NULL,
    blood_group TEXT NOT NULL,
    units_available INTEGER NOT NULL DEFAULT 0 CHECK (units_available >= 0),
    minimum_threshold INTEGER DEFAULT 5,
    last_updated TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (blood_bank_id) REFERENCES Blood_Bank(blood_bank_id) ON DELETE CASCADE,
    UNIQUE (blood_bank_id, blood_group)
);

CREATE TABLE IF NOT EXISTS Hospital (
    hospital_id INTEGER PRIMARY KEY AUTOINCREMENT,
    hospital_name TEXT NOT NULL,
    address TEXT NOT NULL,
    city TEXT NOT NULL,
    contact_phone TEXT NOT NULL,
    contact_email TEXT,
    registration_no TEXT UNIQUE,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS Patient (
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    age INTEGER NOT NULL CHECK (age > 0),
    gender TEXT NOT NULL,
    blood_group TEXT NOT NULL,
    contact_phone TEXT NOT NULL,
    medical_history TEXT,
    hospital_id INTEGER,
    admission_date TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (hospital_id) REFERENCES Hospital(hospital_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS Blood_Request (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    hospital_id INTEGER NOT NULL,
    blood_group TEXT NOT NULL,
    units_requested INTEGER NOT NULL CHECK (units_requested > 0),
    urgency TEXT DEFAULT 'Medium',
    request_date TEXT DEFAULT (datetime('now')),
    status TEXT DEFAULT 'Pending',
    approved_by INTEGER,
    approval_date TEXT,
    notes TEXT,
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (hospital_id) REFERENCES Hospital(hospital_id) ON DELETE CASCADE,
    FOREIGN KEY (approved_by) REFERENCES Admin(admin_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS Donation (
    donation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id INTEGER NOT NULL,
    blood_bank_id INTEGER NOT NULL,
    blood_group TEXT NOT NULL,
    units_donated INTEGER NOT NULL DEFAULT 1 CHECK (units_donated > 0),
    donation_date TEXT DEFAULT (datetime('now')),
    hemoglobin_level REAL,
    notes TEXT,
    FOREIGN KEY (donor_id) REFERENCES Donor(donor_id) ON DELETE CASCADE,
    FOREIGN KEY (blood_bank_id) REFERENCES Blood_Bank(blood_bank_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Blood_Issue (
    issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    blood_bank_id INTEGER NOT NULL,
    request_id INTEGER,
    blood_group TEXT NOT NULL,
    units_issued INTEGER NOT NULL CHECK (units_issued > 0),
    issue_date TEXT DEFAULT (datetime('now')),
    issued_by INTEGER,
    notes TEXT,
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (blood_bank_id) REFERENCES Blood_Bank(blood_bank_id) ON DELETE CASCADE,
    FOREIGN KEY (request_id) REFERENCES Blood_Request(request_id) ON DELETE SET NULL,
    FOREIGN KEY (issued_by) REFERENCES Admin(admin_id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_donor_blood_group ON Donor(blood_group);
CREATE INDEX IF NOT EXISTS idx_request_status ON Blood_Request(status);
"""


def _views_sql():
    return """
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
        WHEN bs.units_available = 0 THEN 'OUT OF STOCK'
        WHEN bs.units_available <= bs.minimum_threshold THEN 'LOW STOCK'
        ELSE 'AVAILABLE'
    END AS stock_status,
    bs.last_updated
FROM Blood_Stock bs
INNER JOIN Blood_Bank bb ON bs.blood_bank_id = bb.blood_bank_id;

DROP VIEW IF EXISTS v_pending_blood_requests;
CREATE VIEW v_pending_blood_requests AS
SELECT
    br.request_id, br.request_date, br.blood_group, br.units_requested,
    br.urgency, br.status,
    p.patient_id, p.full_name AS patient_name, p.contact_phone AS patient_phone,
    h.hospital_id, h.hospital_name, h.city AS hospital_city,
    h.contact_phone AS hospital_phone, br.notes
FROM Blood_Request br
INNER JOIN Patient p ON br.patient_id = p.patient_id
INNER JOIN Hospital h ON br.hospital_id = h.hospital_id
WHERE br.status = 'Pending';
"""


def _triggers_sql():
    return """
DROP TRIGGER IF EXISTS trg_after_donation_increase_stock;
CREATE TRIGGER trg_after_donation_increase_stock
AFTER INSERT ON Donation
FOR EACH ROW
BEGIN
    INSERT INTO Blood_Stock (blood_bank_id, blood_group, units_available, minimum_threshold, last_updated)
    VALUES (NEW.blood_bank_id, NEW.blood_group, NEW.units_donated, 5, datetime('now'))
    ON CONFLICT(blood_bank_id, blood_group) DO UPDATE SET
        units_available = units_available + NEW.units_donated,
        last_updated = datetime('now');
    UPDATE Donor SET last_donation_date = date(NEW.donation_date) WHERE donor_id = NEW.donor_id;
END;

DROP TRIGGER IF EXISTS trg_before_issue_check_stock;
CREATE TRIGGER trg_before_issue_check_stock
BEFORE INSERT ON Blood_Issue
FOR EACH ROW
BEGIN
    SELECT CASE
        WHEN (SELECT COALESCE(units_available, 0) FROM Blood_Stock
              WHERE blood_bank_id = NEW.blood_bank_id AND blood_group = NEW.blood_group)
             < NEW.units_issued
        THEN RAISE(ABORT, 'Insufficient blood stock for this issue.')
    END;
END;

DROP TRIGGER IF EXISTS trg_after_issue_decrease_stock;
CREATE TRIGGER trg_after_issue_decrease_stock
AFTER INSERT ON Blood_Issue
FOR EACH ROW
BEGIN
    UPDATE Blood_Stock
    SET units_available = units_available - NEW.units_issued,
        last_updated = datetime('now')
    WHERE blood_bank_id = NEW.blood_bank_id AND blood_group = NEW.blood_group;
    UPDATE Blood_Request SET status = 'Issued'
    WHERE request_id = NEW.request_id AND NEW.request_id IS NOT NULL;
END;
"""


def _seed_data(conn):
    """Insert sample data if tables are empty."""
    if conn.execute("SELECT COUNT(*) FROM Admin").fetchone()[0] > 0:
        return

    conn.executemany(
        """INSERT INTO Blood_Bank (bank_name, address, city, contact_phone, contact_email, license_number, established_date)
           VALUES (?,?,?,?,?,?,?)""",
        [
            ("City Central Blood Bank", "123 Health Avenue", "Mumbai", "022-12345678", "central@bloodbank.in", "BB-MH-001", "1995-06-15"),
            ("LifeLine Blood Centre", "45 Medical Park Road", "Pune", "020-87654321", "lifeline@bloodbank.in", "BB-MH-002", "2001-03-20"),
            ("Hope Blood Services", "78 Charity Lane", "Nagpur", "0712-9988776", "hope@bloodbank.in", "BB-MH-003", "2010-11-01"),
        ],
    )
    conn.executemany(
        "INSERT INTO Admin (username, password_hash, full_name, email, role) VALUES (?,?,?,?,?)",
        [
            ("admin", "admin123", "System Administrator", "admin@bloodbank.in", "admin"),
            ("manager", "admin123", "Blood Bank Manager", "manager@bloodbank.in", "manager"),
        ],
    )
    conn.executemany(
        """INSERT INTO Hospital (hospital_name, address, city, contact_phone, contact_email, registration_no)
           VALUES (?,?,?,?,?,?)""",
        [
            ("Apollo General Hospital", "Plot 12, Sector 5", "Mumbai", "022-11112222", "apollo@gov.in", "HOS-MH-101"),
            ("Fortis Care Hospital", "88 Wellness Street", "Pune", "020-33334444", "fortis@care.in", "HOS-MH-102"),
            ("City Medical Centre", "22 Emergency Road", "Mumbai", "022-55556666", "citymed@in", "HOS-MH-103"),
            ("Green Valley Hospital", "5 Hill View", "Nagpur", "0712-77778888", "green@valley.in", "HOS-MH-104"),
            ("Sunrise Multispeciality", "99 Lake Road", "Pune", "020-99990000", "sunrise@hosp.in", "HOS-MH-105"),
        ],
    )

    groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
    stock_rows = []
    stock_vals = [
        [25, 12, 30, 8, 10, 5, 40, 15],
        [18, 6, 22, 4, 8, 3, 35, 10],
        [15, 5, 20, 6, 7, 2, 28, 8],
    ]
    for bank_id in (1, 2, 3):
        for i, g in enumerate(groups):
            stock_rows.append((bank_id, g, stock_vals[bank_id - 1][i], 5))
    conn.executemany(
        "INSERT INTO Blood_Stock (blood_bank_id, blood_group, units_available, minimum_threshold) VALUES (?,?,?,?)",
        stock_rows,
    )

    donors = [
        ("Rahul Sharma", 28, "Male", "O+", "9876543210", "rahul.s@email.com", "Mumbai", "2025-12-10"),
        ("Priya Patel", 32, "Female", "A+", "9876543211", "priya.p@email.com", "Pune", "2025-11-20"),
        ("Amit Kumar", 24, "Male", "B+", "9876543212", "amit.k@email.com", "Mumbai", "2025-10-05"),
        ("Sneha Desai", 35, "Female", "AB+", "9876543213", "sneha.d@email.com", "Pune", None),
        ("Vikram Singh", 40, "Male", "O-", "9876543214", "vikram.s@email.com", "Nagpur", "2025-09-15"),
        ("Anita Reddy", 29, "Female", "A-", "9876543215", "anita.r@email.com", "Hyderabad", "2026-01-05"),
        ("Mohammed Ali", 45, "Male", "B-", "9876543216", None, "Mumbai", "2025-08-22"),
        ("Kavita Nair", 27, "Female", "O+", "9876543217", "kavita.n@email.com", "Thane", "2025-12-28"),
        ("Suresh Iyer", 38, "Male", "AB-", "9876543218", "suresh.i@email.com", "Pune", None),
        ("Deepa Joshi", 31, "Female", "B+", "9876543219", "deepa.j@email.com", "Worli", "2025-11-10"),
        ("Rajesh Gupta", 50, "Male", "A+", "9876543220", "rajesh.g@email.com", "Nagpur", "2025-07-18"),
        ("Meera Krishnan", 26, "Female", "O+", "9876543221", "meera.k@email.com", "Powai", None),
        ("Arjun Mehta", 33, "Male", "B+", "9876543222", "arjun.m@email.com", "Pune", "2026-02-01"),
        ("Lakshmi Venkat", 42, "Female", "A+", "9876543223", None, "Malad", "2025-06-30"),
        ("Harish Pillai", 36, "Male", "O-", "9876543224", "harish.p@email.com", "Nagpur", "2025-10-12"),
        ("Nisha Kapoor", 23, "Female", "AB+", "9876543225", "nisha.k@email.com", "Juhu", None),
        ("Ganesh More", 41, "Male", "B-", "9876543226", "ganesh.m@email.com", "Pune", "2025-09-01"),
        ("Pooja Shah", 30, "Female", "A-", "9876543227", "pooja.s@email.com", "Ghatkopar", "2025-12-15"),
        ("Sanjay Verma", 34, "Male", "O+", "9876543228", "sanjay.v@email.com", "Pune", "2025-11-25"),
        ("Ritu Agarwal", 37, "Female", "B+", "9876543229", "ritu.a@email.com", "Nagpur", "2025-08-08"),
    ]
    conn.executemany(
        """INSERT INTO Donor (full_name, age, gender, blood_group, contact_phone, email, address, last_donation_date)
           VALUES (?,?,?,?,?,?,?,?)""",
        donors,
    )

    patients = [
        ("Ramesh Kumar", 55, "Male", "O+", "9123456701", "Surgery - hip replacement", 1, "2026-04-01"),
        ("Simran Singh", 42, "Female", "A+", "9123456702", "Anemia treatment", 2, "2026-04-05"),
        ("Arun Rao", 38, "Male", "B+", "9123456703", "Accident trauma", 1, "2026-04-10"),
        ("Kavya Mehta", 29, "Female", "AB+", "9123456704", "Childbirth complications", 3, "2026-04-12"),
        ("Imran Khan", 61, "Male", "O-", "9123456705", "Cancer chemotherapy", 4, "2026-03-28"),
        ("Neha Joshi", 33, "Female", "A-", "9123456706", "Kidney transplant prep", 2, "2026-04-15"),
        ("Prakash Das", 47, "Male", "B-", "9123456707", "Liver disease", 5, "2026-04-08"),
        ("Ananya Roy", 25, "Female", "O+", "9123456708", "Thalassemia", 1, "2026-02-20"),
        ("Sunil Bose", 52, "Male", "A+", "9123456709", "Heart surgery", 3, "2026-04-18"),
        ("Divya Pillai", 36, "Female", "B+", "9123456710", "Dengue hemorrhagic fever", 2, "2026-04-20"),
        ("Farhan Shah", 44, "Male", "AB-", "9123456711", "Emergency surgery", 4, "2026-04-22"),
        ("Geeta Nair", 58, "Female", "O+", "9123456712", "Diabetes ulcer treatment", 5, "2026-03-15"),
        ("Karan Gupta", 31, "Male", "B+", "9123456713", "Road accident", 1, "2026-05-01"),
        ("Priya Reddy", 27, "Female", "A+", "9123456714", "Sickle cell crisis", 3, "2026-05-05"),
        ("Yusuf Ali", 49, "Male", "O-", "9123456715", "GI bleeding", 2, "2026-05-08"),
        ("Shruti Iyer", 34, "Female", "AB+", "9123456716", "Post-operative care", 4, "2026-05-10"),
        ("Manish Verma", 40, "Male", "A-", "9123456717", "Burn injuries", 5, "2026-05-12"),
        ("Aditi Kapoor", 22, "Female", "B-", "9123456718", "Blood disorder", 1, "2026-05-15"),
    ]
    conn.executemany(
        """INSERT INTO Patient (full_name, age, gender, blood_group, contact_phone, medical_history, hospital_id, admission_date)
           VALUES (?,?,?,?,?,?,?,?)""",
        patients,
    )

    requests = [
        (1, 1, "O+", 2, "High", "2026-04-02 09:00:00", "Approved", 1, "2026-04-02 10:00:00", "Urgent surgery"),
        (2, 2, "A+", 1, "Medium", "2026-04-06 11:00:00", "Pending", None, None, "Scheduled transfusion"),
        (3, 1, "B+", 3, "Critical", "2026-04-11 08:30:00", "Approved", 1, "2026-04-11 09:00:00", "Accident case"),
        (4, 3, "AB+", 2, "High", "2026-04-13 14:00:00", "Pending", None, None, "Maternity ward"),
        (5, 4, "O-", 4, "Critical", "2026-03-29 07:00:00", "Issued", 1, "2026-03-29 08:00:00", "Oncology unit"),
        (6, 2, "A-", 2, "Medium", "2026-04-16 10:00:00", "Rejected", 1, "2026-04-16 11:00:00", "Insufficient match"),
        (7, 5, "B-", 1, "Low", "2026-04-09 16:00:00", "Pending", None, None, "Routine requirement"),
        (8, 1, "O+", 2, "High", "2026-02-21 09:00:00", "Issued", 1, "2026-02-21 10:00:00", "Thalassemia patient"),
        (9, 3, "A+", 2, "Medium", "2026-04-19 12:00:00", "Pending", None, None, "Cardiac surgery prep"),
        (10, 2, "B+", 3, "Critical", "2026-04-21 06:00:00", "Approved", 1, "2026-04-21 07:00:00", "Dengue - critical"),
    ]
    conn.executemany(
        """INSERT INTO Blood_Request (patient_id, hospital_id, blood_group, units_requested, urgency,
           request_date, status, approved_by, approval_date, notes) VALUES (?,?,?,?,?,?,?,?,?,?)""",
        requests,
    )

    # Historical donations & issues (inserted before triggers are attached in init_db)
    donations = [
        (1, 1, "O+", 1, "2025-12-10 10:00:00", 14.2, "Regular donor"),
        (2, 2, "A+", 1, "2025-11-20 11:00:00", 13.8, None),
        (3, 1, "B+", 1, "2025-10-05 09:30:00", 14.5, None),
        (5, 3, "O-", 1, "2025-09-15 14:00:00", 13.5, "Rare blood group"),
        (8, 1, "O+", 1, "2025-12-28 15:00:00", 14.3, None),
    ]
    conn.executemany(
        """INSERT INTO Donation (donor_id, blood_bank_id, blood_group, units_donated, donation_date, hemoglobin_level, notes)
           VALUES (?,?,?,?,?,?,?)""",
        donations,
    )
    issues = [
        (5, 3, 5, "O-", 4, "2026-03-29 09:00:00", 1, "Issued to oncology"),
        (8, 1, 8, "O+", 2, "2026-02-21 11:00:00", 1, "Thalassemia treatment"),
        (1, 1, 1, "O+", 2, "2026-04-03 08:00:00", 1, "Hip surgery"),
    ]
    conn.executemany(
        """INSERT INTO Blood_Issue (patient_id, blood_bank_id, request_id, blood_group, units_issued, issue_date, issued_by, notes)
           VALUES (?,?,?,?,?,?,?,?)""",
        issues,
    )


def init_database():
    """Create SQLite DB file, tables, seed data, views, and triggers."""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(_schema_sql())
        _seed_data(conn)
        conn.executescript(_views_sql())
        conn.executescript(_triggers_sql())
        conn.commit()
        print("SQLite database ready:", DATABASE_PATH)
    finally:
        conn.close()


# Fixes old sample data names like "Patient One Kumar"
_PATIENT_NAME_MIGRATION = {
    "Patient One Kumar": "Ramesh Kumar",
    "Patient Two Singh": "Simran Singh",
    "Patient Three Rao": "Arun Rao",
    "Patient Four Mehta": "Kavya Mehta",
    "Patient Five Khan": "Imran Khan",
    "Patient Six Joshi": "Neha Joshi",
    "Patient Seven Das": "Prakash Das",
    "Patient Eight Roy": "Ananya Roy",
    "Patient Nine Bose": "Sunil Bose",
    "Patient Ten Pillai": "Divya Pillai",
    "Patient Eleven Shah": "Farhan Shah",
    "Patient Twelve Nair": "Geeta Nair",
    "Patient Thirteen Gupta": "Karan Gupta",
    "Patient Fourteen Reddy": "Priya Reddy",
    "Patient Fifteen Ali": "Yusuf Ali",
    "Patient Sixteen Iyer": "Shruti Iyer",
    "Patient Seventeen Verma": "Manish Verma",
    "Patient Eighteen Kapoor": "Aditi Kapoor",
}


def migrate_patient_names():
    """Update legacy numbered patient names in an existing database."""
    if not os.path.isfile(DATABASE_PATH):
        return
    conn = sqlite3.connect(DATABASE_PATH)
    try:
        needs_fix = conn.execute(
            "SELECT 1 FROM Patient WHERE full_name LIKE 'Patient %' LIMIT 1"
        ).fetchone()
        if not needs_fix:
            return
        rows = conn.execute("SELECT patient_id, full_name FROM Patient").fetchall()
        updated = False
        for patient_id, old_name in rows:
            new_name = _PATIENT_NAME_MIGRATION.get(old_name)
            if new_name:
                conn.execute(
                    "UPDATE Patient SET full_name = ? WHERE patient_id = ?",
                    (new_name, patient_id),
                )
                updated = True
        if updated:
            conn.commit()
    finally:
        conn.close()


def database_exists():
    """Check if database file exists and has Admin table."""
    if not os.path.isfile(DATABASE_PATH):
        return False
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        conn.execute("SELECT 1 FROM Admin LIMIT 1")
        conn.close()
        return True
    except sqlite3.Error:
        return False
