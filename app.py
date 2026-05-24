"""
Blood Bank Management System - Flask Backend (SQLite)
Database is created automatically on first run — no MySQL required.
"""

from dotenv import load_dotenv
load_dotenv()

from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, jsonify
)
from werkzeug.security import generate_password_hash, check_password_hash

import config
from db_helper import execute_query, execute_write
from db_services import (
    register_donor,
    process_blood_request,
    transaction_donation,
    transaction_blood_issue,
)
from database.sqlite_setup import init_database, database_exists, migrate_patient_names

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "admin_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def verify_admin_password(stored_hash, password):
    if stored_hash.startswith("pbkdf2:") or stored_hash.startswith("scrypt:"):
        return check_password_hash(stored_hash, password)
    return stored_hash == password


def ensure_admin_password_hashed():
    try:
        admins = execute_query("SELECT admin_id, password_hash FROM Admin")
        for row in admins:
            ph = row["password_hash"]
            if not ph.startswith("pbkdf2:") and not ph.startswith("scrypt:"):
                execute_write(
                    "UPDATE Admin SET password_hash = ? WHERE admin_id = ?",
                    (generate_password_hash(ph), row["admin_id"]),
                )
    except Exception:
        pass


@app.before_request
def setup_database_once():
    """Create SQLite database automatically if missing."""
    if not database_exists():
        init_database()
    else:
        migrate_patient_names()


@app.route("/")
def index():
    if "admin_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        admin = execute_query(
            "SELECT * FROM Admin WHERE username = ?",
            (username,),
            fetch_one=True,
        )
        if admin and verify_admin_password(admin["password_hash"], password):
            session["admin_id"] = admin["admin_id"]
            session["admin_name"] = admin["full_name"]
            session["username"] = admin["username"]
            if not admin["password_hash"].startswith("pbkdf2:"):
                execute_write(
                    "UPDATE Admin SET password_hash = ? WHERE admin_id = ?",
                    (generate_password_hash(password), admin["admin_id"]),
                )
            flash("Welcome back, {}!".format(admin["full_name"]), "success")
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    stats = {
        "total_donors": execute_query("SELECT COUNT(*) AS c FROM Donor")[0]["c"],
        "total_blood_units": execute_query(
            "SELECT COALESCE(SUM(units_available), 0) AS c FROM Blood_Stock"
        )[0]["c"],
        "total_hospitals": execute_query("SELECT COUNT(*) AS c FROM Hospital")[0]["c"],
        "pending_requests": execute_query(
            "SELECT COUNT(*) AS c FROM Blood_Request WHERE status = 'Pending'"
        )[0]["c"],
    }
    stock_by_group = execute_query(
        "SELECT blood_group, SUM(units_available) AS units "
        "FROM Blood_Stock GROUP BY blood_group ORDER BY blood_group"
    )
    low_stock = execute_query(
        "SELECT * FROM v_available_blood_stock WHERE stock_status = 'LOW STOCK' LIMIT 5"
    )
    return render_template(
        "dashboard.html",
        stats=stats,
        stock_by_group=stock_by_group,
        low_stock=low_stock,
    )


@app.route("/api/chart-data")
@login_required
def chart_data():
    stock_dist = execute_query(
        "SELECT blood_group, SUM(units_available) AS units "
        "FROM Blood_Stock GROUP BY blood_group"
    )
    donations_by_group = execute_query(
        "SELECT blood_group, COUNT(*) AS count FROM Donation GROUP BY blood_group"
    )
    monthly_requests = execute_query(
        "SELECT strftime('%Y-%m', request_date) AS month, COUNT(*) AS count "
        "FROM Blood_Request GROUP BY strftime('%Y-%m', request_date) ORDER BY month"
    )
    return jsonify({
        "stock_dist": stock_dist,
        "donations_by_group": donations_by_group,
        "monthly_requests": monthly_requests,
    })


@app.route("/donors")
@login_required
def donors():
    blood_group = request.args.get("blood_group", "")
    sql = "SELECT * FROM Donor WHERE 1=1"
    params = []
    if blood_group:
        sql += " AND blood_group = ?"
        params.append(blood_group)
    sql += " ORDER BY donor_id DESC"
    return render_template(
        "donors.html",
        donors=execute_query(sql, params),
        blood_groups=config.BLOOD_GROUPS,
        selected_group=blood_group,
    )


@app.route("/donors/add", methods=["POST"])
@login_required
def add_donor():
    donor_id, message = register_donor(
        request.form["full_name"],
        int(request.form["age"]),
        request.form["gender"],
        request.form["blood_group"],
        request.form["contact_phone"],
        request.form.get("email") or None,
        request.form.get("address") or None,
    )
    flash(message, "success" if donor_id else "danger")
    return redirect(url_for("donors"))


@app.route("/donors/update/<int:donor_id>", methods=["POST"])
@login_required
def update_donor(donor_id):
    execute_write(
        """UPDATE Donor SET full_name=?, age=?, gender=?, blood_group=?,
           contact_phone=?, email=?, address=?, is_active=? WHERE donor_id=?""",
        (
            request.form["full_name"], int(request.form["age"]),
            request.form["gender"], request.form["blood_group"],
            request.form["contact_phone"], request.form.get("email"),
            request.form.get("address"), int(request.form.get("is_active", 1)),
            donor_id,
        ),
    )
    flash("Donor updated successfully.", "success")
    return redirect(url_for("donors"))


@app.route("/donors/delete/<int:donor_id>", methods=["POST"])
@login_required
def delete_donor(donor_id):
    execute_write("DELETE FROM Donor WHERE donor_id = ?", (donor_id,))
    flash("Donor deleted.", "info")
    return redirect(url_for("donors"))


@app.route("/stock")
@login_required
def stock():
    return render_template(
        "stock.html",
        stock_list=execute_query("SELECT * FROM v_available_blood_stock"),
        banks=execute_query("SELECT blood_bank_id, bank_name FROM Blood_Bank"),
    )


@app.route("/stock/update", methods=["POST"])
@login_required
def update_stock():
    execute_write(
        "UPDATE Blood_Stock SET units_available=?, minimum_threshold=?, last_updated=datetime('now') WHERE stock_id=?",
        (
            int(request.form["units_available"]),
            int(request.form["minimum_threshold"]),
            int(request.form["stock_id"]),
        ),
    )
    flash("Stock updated.", "success")
    return redirect(url_for("stock"))


@app.route("/patients")
@login_required
def patients():
    return render_template(
        "patients.html",
        patients=execute_query(
            """SELECT p.*, h.hospital_name,
               (SELECT COUNT(*) FROM Blood_Request br WHERE br.patient_id = p.patient_id) AS request_count,
               (SELECT COUNT(*) FROM Blood_Issue bi WHERE bi.patient_id = p.patient_id) AS issue_count
               FROM Patient p
               LEFT JOIN Hospital h ON p.hospital_id = h.hospital_id
               ORDER BY p.patient_id DESC"""
        ),
        hospitals=execute_query("SELECT hospital_id, hospital_name FROM Hospital"),
        blood_groups=config.BLOOD_GROUPS,
    )


@app.route("/patients/add", methods=["POST"])
@login_required
def add_patient():
    execute_write(
        """INSERT INTO Patient (full_name, age, gender, blood_group, contact_phone,
           medical_history, hospital_id, admission_date)
           VALUES (?,?,?,?,?,?,?,?)""",
        (
            request.form["full_name"], int(request.form["age"]),
            request.form["gender"], request.form["blood_group"],
            request.form["contact_phone"], request.form.get("medical_history"),
            request.form.get("hospital_id") or None,
            request.form.get("admission_date") or None,
        ),
    )
    flash("Patient added successfully.", "success")
    return redirect(url_for("patients"))


@app.route("/requests")
@login_required
def requests_page():
    status_filter = request.args.get("status", "")
    sql = """
        SELECT br.*, p.full_name AS patient_name, h.hospital_name
        FROM Blood_Request br
        JOIN Patient p ON br.patient_id = p.patient_id
        JOIN Hospital h ON br.hospital_id = h.hospital_id
        WHERE 1=1
    """
    params = []
    if status_filter:
        sql += " AND br.status = ?"
        params.append(status_filter)
    sql += " ORDER BY br.request_id DESC"
    return render_template(
        "requests.html",
        requests=execute_query(sql, params),
        patients=execute_query("SELECT patient_id, full_name, blood_group FROM Patient ORDER BY full_name"),
        hospitals=execute_query("SELECT hospital_id, hospital_name FROM Hospital"),
        banks=execute_query("SELECT blood_bank_id, bank_name FROM Blood_Bank"),
        blood_groups=config.BLOOD_GROUPS,
        status_filter=status_filter,
    )


@app.route("/requests/add", methods=["POST"])
@login_required
def add_request():
    execute_write(
        """INSERT INTO Blood_Request (patient_id, hospital_id, blood_group,
           units_requested, urgency, notes) VALUES (?,?,?,?,?,?)""",
        (
            int(request.form["patient_id"]),
            int(request.form["hospital_id"]),
            request.form["blood_group"],
            int(request.form["units_requested"]),
            request.form.get("urgency", "Medium"),
            request.form.get("notes"),
        ),
    )
    flash("Blood request created. Status: Pending. (Notification simulated)", "success")
    return redirect(url_for("requests_page"))


@app.route("/requests/process/<int:request_id>", methods=["POST"])
@login_required
def process_request_route(request_id):
    msg = process_blood_request(
        request_id,
        request.form.get("action", "APPROVE"),
        session["admin_id"],
        int(request.form.get("blood_bank_id", 1)),
    )
    flash(msg, "success" if msg and "Success" in msg else "danger")
    return redirect(url_for("requests_page"))


@app.route("/hospitals")
@login_required
def hospitals():
    return render_template(
        "hospitals.html",
        hospitals=execute_query(
            """SELECT h.*,
               (SELECT COUNT(*) FROM Blood_Request br WHERE br.hospital_id = h.hospital_id) AS request_count
               FROM Hospital h ORDER BY h.hospital_id"""
        ),
    )


@app.route("/hospitals/add", methods=["POST"])
@login_required
def add_hospital():
    execute_write(
        """INSERT INTO Hospital (hospital_name, address, city, contact_phone,
           contact_email, registration_no) VALUES (?,?,?,?,?,?)""",
        (
            request.form["hospital_name"], request.form["address"],
            request.form["city"], request.form["contact_phone"],
            request.form.get("contact_email"), request.form.get("registration_no"),
        ),
    )
    flash("Hospital added.", "success")
    return redirect(url_for("hospitals"))


@app.route("/hospitals/update/<int:hospital_id>", methods=["POST"])
@login_required
def update_hospital(hospital_id):
    execute_write(
        """UPDATE Hospital SET hospital_name=?, address=?, city=?,
           contact_phone=?, contact_email=? WHERE hospital_id=?""",
        (
            request.form["hospital_name"], request.form["address"],
            request.form["city"], request.form["contact_phone"],
            request.form.get("contact_email"), hospital_id,
        ),
    )
    flash("Hospital updated.", "success")
    return redirect(url_for("hospitals"))


@app.route("/donations")
@login_required
def donations():
    return render_template(
        "donations.html",
        donations=execute_query(
            """SELECT dn.*, d.full_name AS donor_name, bb.bank_name
               FROM Donation dn
               JOIN Donor d ON dn.donor_id = d.donor_id
               JOIN Blood_Bank bb ON dn.blood_bank_id = bb.blood_bank_id
               ORDER BY dn.donation_date DESC"""
        ),
        donors=execute_query(
            "SELECT donor_id, full_name, blood_group FROM Donor WHERE is_active = 1"
        ),
        banks=execute_query("SELECT blood_bank_id, bank_name FROM Blood_Bank"),
        blood_groups=config.BLOOD_GROUPS,
    )


@app.route("/donations/add", methods=["POST"])
@login_required
def add_donation():
    hb = request.form.get("hemoglobin")
    donation_id, message = transaction_donation(
        int(request.form["donor_id"]),
        int(request.form["blood_bank_id"]),
        request.form["blood_group"],
        int(request.form.get("units_donated", 1)),
        float(hb) if hb else None,
    )
    flash(message, "success" if donation_id else "danger")
    return redirect(url_for("donations"))


@app.route("/issues")
@login_required
def issues():
    return render_template(
        "issues.html",
        issues=execute_query(
            """SELECT bi.*, p.full_name AS patient_name, bb.bank_name
               FROM Blood_Issue bi
               JOIN Patient p ON bi.patient_id = p.patient_id
               JOIN Blood_Bank bb ON bi.blood_bank_id = bb.blood_bank_id
               ORDER BY bi.issue_date DESC"""
        ),
        patients=execute_query("SELECT patient_id, full_name, blood_group FROM Patient"),
        banks=execute_query("SELECT blood_bank_id, bank_name FROM Blood_Bank"),
        approved_requests=execute_query(
            "SELECT request_id, patient_id, blood_group, units_requested "
            "FROM Blood_Request WHERE status = 'Approved'"
        ),
        blood_groups=config.BLOOD_GROUPS,
    )


@app.route("/issues/add", methods=["POST"])
@login_required
def add_issue():
    req_id = request.form.get("request_id")
    issue_id, message = transaction_blood_issue(
        int(request.form["patient_id"]),
        int(request.form["blood_bank_id"]),
        int(req_id) if req_id else None,
        request.form["blood_group"],
        int(request.form["units_issued"]),
        session["admin_id"],
    )
    flash(message, "success" if issue_id else "danger")
    return redirect(url_for("issues"))


@app.route("/search")
@login_required
def search():
    blood_group = request.args.get("blood_group", "O+")
    return render_template(
        "search.html",
        blood_group=blood_group,
        donors=execute_query(
            "SELECT * FROM Donor WHERE blood_group = ? AND is_active = 1",
            (blood_group,),
        ),
        stock=execute_query(
            "SELECT * FROM v_available_blood_stock WHERE blood_group = ?",
            (blood_group,),
        ),
        blood_groups=config.BLOOD_GROUPS,
    )


if __name__ == "__main__":
    if not database_exists():
        init_database()
    ensure_admin_password_hashed()
    app.run(host="0.0.0.0", port=5000, debug=config.DEBUG)
