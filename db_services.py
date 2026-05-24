"""
Business logic with transactions (replaces MySQL stored procedures on SQLite).
Uses BEGIN / COMMIT / ROLLBACK like the original DBMS project requirements.
"""

from db_helper import get_db_connection


def register_donor(full_name, age, gender, blood_group, contact_phone, email, address):
    """Stored Procedure 1 equivalent: register donor with validation."""
    if not full_name or not str(full_name).strip():
        return 0, "Error: Donor name is required."
    if age < 18 or age > 65:
        return 0, "Error: Donor age must be between 18 and 65."
    if not contact_phone or not str(contact_phone).strip():
        return 0, "Error: Contact phone is required."

    conn = get_db_connection()
    try:
        conn.execute("BEGIN")
        cur = conn.execute(
            """INSERT INTO Donor (full_name, age, gender, blood_group, contact_phone, email, address)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (full_name, age, gender, blood_group, contact_phone, email, address),
        )
        donor_id = cur.lastrowid
        conn.commit()
        return donor_id, "Success: Donor registered with ID {}".format(donor_id)
    except Exception:
        conn.rollback()
        return 0, "Error: Failed to register donor."
    finally:
        conn.close()


def process_blood_request(request_id, action, admin_id, blood_bank_id):
    """Stored Procedure 2 equivalent: approve or reject a request."""
    conn = get_db_connection()
    try:
        row = conn.execute(
            "SELECT status, blood_group, units_requested FROM Blood_Request WHERE request_id = ?",
            (request_id,),
        ).fetchone()
        if not row:
            return "Error: Request not found."
        if row["status"] != "Pending":
            return "Error: Request is already {}.".format(row["status"])

        action = action.upper()
        if action == "REJECT":
            conn.execute("BEGIN")
            conn.execute(
                """UPDATE Blood_Request SET status = 'Rejected', approved_by = ?,
                   approval_date = datetime('now') WHERE request_id = ?""",
                (admin_id, request_id),
            )
            conn.commit()
            return "Success: Request rejected."

        if action == "APPROVE":
            stock = conn.execute(
                """SELECT COALESCE(SUM(units_available), 0) AS avail FROM Blood_Stock
                   WHERE blood_bank_id = ? AND blood_group = ?""",
                (blood_bank_id, row["blood_group"]),
            ).fetchone()
            if stock["avail"] < row["units_requested"]:
                return "Error: Insufficient stock. Available: {}, Required: {}.".format(
                    stock["avail"], row["units_requested"]
                )
            conn.execute("BEGIN")
            conn.execute(
                """UPDATE Blood_Request SET status = 'Approved', approved_by = ?,
                   approval_date = datetime('now') WHERE request_id = ?""",
                (admin_id, request_id),
            )
            conn.commit()
            return "Success: Request approved. Ready for blood issue."

        return "Error: Invalid action. Use APPROVE or REJECT."
    except Exception:
        conn.rollback()
        return "Error: Failed to process blood request."
    finally:
        conn.close()


def transaction_donation(donor_id, blood_bank_id, blood_group, units, hemoglobin):
    """Transaction 1: record donation (trigger updates stock)."""
    conn = get_db_connection()
    try:
        donor = conn.execute(
            "SELECT blood_group FROM Donor WHERE donor_id = ? AND is_active = 1",
            (donor_id,),
        ).fetchone()
        if not donor:
            return 0, "Error: Donor not found or inactive."
        if donor["blood_group"] != blood_group:
            return 0, "Error: Blood group does not match donor record."
        if units < 1:
            return 0, "Error: Units must be at least 1."

        conn.execute("BEGIN")
        cur = conn.execute(
            """INSERT INTO Donation (donor_id, blood_bank_id, blood_group, units_donated, hemoglobin_level)
               VALUES (?, ?, ?, ?, ?)""",
            (donor_id, blood_bank_id, blood_group, units, hemoglobin),
        )
        donation_id = cur.lastrowid
        conn.commit()
        return donation_id, "Success: Donation recorded. ID={}. Stock updated by trigger.".format(
            donation_id
        )
    except Exception as e:
        conn.rollback()
        return 0, "Transaction rolled back: {}".format(str(e))
    finally:
        conn.close()


def transaction_blood_issue(patient_id, blood_bank_id, request_id, blood_group, units, admin_id):
    """Transaction 2: issue blood (triggers check stock and decrease)."""
    conn = get_db_connection()
    try:
        patient = conn.execute(
            "SELECT patient_id FROM Patient WHERE patient_id = ?", (patient_id,)
        ).fetchone()
        if not patient:
            return 0, "Error: Patient not found."

        stock = conn.execute(
            """SELECT COALESCE(units_available, 0) AS avail FROM Blood_Stock
               WHERE blood_bank_id = ? AND blood_group = ?""",
            (blood_bank_id, blood_group),
        ).fetchone()
        avail = stock["avail"] if stock else 0
        if avail < units:
            return 0, "Error: Insufficient stock ({} units available).".format(avail)

        conn.execute("BEGIN")
        cur = conn.execute(
            """INSERT INTO Blood_Issue
               (patient_id, blood_bank_id, request_id, blood_group, units_issued, issued_by)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (patient_id, blood_bank_id, request_id, blood_group, units, admin_id),
        )
        issue_id = cur.lastrowid
        conn.commit()
        return issue_id, "Success: Blood issued. Issue ID={}".format(issue_id)
    except Exception as e:
        conn.rollback()
        return 0, "Transaction rolled back: {}".format(str(e))
    finally:
        conn.close()
