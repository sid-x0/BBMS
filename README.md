# Blood Bank Management System (BBMS)

A complete **DBMS mini project** for college evaluation — includes a normalized **MySQL** database with triggers, views, stored procedures, transactions, and a **Flask** web dashboard with **Bootstrap** and **Chart.js**.

---

## Project Overview

The Blood Bank Management System helps administrators manage donors, blood inventory, patients, hospitals, blood requests, donations, and blood issues from a single web dashboard. Stock levels update automatically when donations are recorded or blood is issued to patients.

---

## Features

| Module | Features |
|--------|----------|
| **Donor Management** | Add, update, delete, search by blood group, view list |
| **Blood Inventory** | Stock by blood group, low-stock alerts, manual adjustment |
| **Patient Management** | Add patients, view request/issue history |
| **Blood Requests** | Create, approve/reject, track status |
| **Hospital Management** | Add/edit hospitals, link to requests |
| **Donations** | Record donations (transaction + trigger updates stock) |
| **Blood Issues** | Issue blood to patients (transaction + trigger reduces stock) |
| **Admin Dashboard** | Login, statistics cards, Chart.js graphs |
| **Search** | Find donors and stock by blood group |

### Extra Features
- Low stock alerts on dashboard
- Simulated notification on new blood request
- Status badges for requests
- Session-based authentication

---

## Technologies Used

| Layer | Technology |
|-------|------------|
| Database | MySQL 8.0+ |
| Backend | Python 3, Flask |
| Frontend | HTML5, CSS3, JavaScript |
| UI Framework | Bootstrap 5 |
| Charts | Chart.js 4 |
| DB Driver | PyMySQL |

---

## Folder Structure

```
BBMS/
├── app.py                 # Main Flask application
├── config.py              # Database & app configuration
├── db_helper.py           # MySQL connection helpers
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variable template
├── database/
│   ├── schema.sql         # Tables, keys, constraints
│   ├── sample_data.sql    # Sample records (core tables)
│   ├── sample_historical.sql  # Donations & issues (before triggers)
│   ├── triggers.sql       # 2 triggers (stock increase/decrease)
│   ├── views.sql          # 2 views
│   ├── procedures.sql     # Procedures + transactions
│   ├── queries.sql        # Demo SQL (JOIN, GROUP BY, subqueries)
│   └── install_all.sql    # Master install (SOURCE commands)
├── templates/             # HTML pages (Jinja2)
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   ├── js/dashboard.js
│   └── images/            # Screenshot placeholders
├── docs/
│   ├── ER_DIAGRAM.md
│   └── SCHEMA_EXPLANATION.md
└── README.md
```

---

## Database Explanation

See detailed documentation:
- [ER Diagram](docs/ER_DIAGRAM.md)
- [Schema Explanation](docs/SCHEMA_EXPLANATION.md)

### Required Tables (9)
`Donor`, `Blood_Bank`, `Blood_Stock`, `Patient`, `Hospital`, `Blood_Request`, `Donation`, `Blood_Issue`, `Admin`

### DBMS Concepts Implemented

| Concept | Implementation |
|---------|----------------|
| **Trigger 1** | `trg_after_donation_increase_stock` — increases stock after donation |
| **Trigger 2** | `trg_after_issue_decrease_stock` — decreases stock after issue |
| **View 1** | `v_available_blood_stock` |
| **View 2** | `v_pending_blood_requests` |
| **Stored Procedure 1** | `sp_register_donor` |
| **Stored Procedure 2** | `sp_process_blood_request` |
| **Transaction 1** | `sp_transaction_donation` (START TRANSACTION / COMMIT / ROLLBACK) |
| **Transaction 2** | `sp_transaction_blood_issue` |

---

## Setup Instructions (Local)

### Prerequisites
- Python 3.9+
- MySQL Server 8.0+
- pip

### Step 1: Clone / Open Project
```bash
cd c:\SID\BBMS
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac
pip install -r requirements.txt
```

### Step 3: Configure Environment
```bash
copy .env.example .env
```
Edit `.env` with your MySQL username and password.

### Step 4: Import Database (IMPORTANT ORDER)

```bash
mysql -u root -p < database/schema.sql
mysql -u root -p < database/sample_data.sql
mysql -u root -p < database/sample_historical.sql
mysql -u root -p < database/triggers.sql
mysql -u root -p < database/views.sql
mysql -u root -p < database/procedures.sql
```

> **Note:** Import `sample_historical.sql` **before** `triggers.sql` so historical donations do not double-update stock.

### Step 5: Run Flask Server
```bash
python app.py
```

### Step 6: Open Browser
Visit: **http://127.0.0.1:5000**

| Username | Password |
|----------|----------|
| admin    | admin123 |
| manager  | admin123 |

---

## How to Run on Replit

1. Create a new **Python** Repl and upload this project.
2. Add **Secrets** (environment variables):
   - `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`
   - Use a cloud MySQL (e.g., PlanetScale, Aiven, or Replit MySQL if available).
3. In the Shell, run:
   ```bash
   pip install -r requirements.txt
   ```
4. Import SQL files using a MySQL client connected to your cloud database (same order as above).
5. Set the run command:
   ```bash
   python app.py
   ```
6. Open the Replit webview URL.

---

## Screenshots

Add your screenshots to `static/images/` and reference them here:

| Page | Filename (placeholder) |
|------|------------------------|
| Login | `screenshot-login.png` |
| Dashboard | `screenshot-dashboard.png` |
| Donors | `screenshot-donors.png` |
| Blood Stock | `screenshot-stock.png` |
| Requests | `screenshot-requests.png` |

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `Access denied for user` | Check `.env` DB_USER and DB_PASSWORD |
| `Unknown database` | Run `schema.sql` first |
| `Trigger already exists` | Drop database and re-import in order |
| `Insufficient blood stock` | Check `Blood_Stock` units before issuing |
| Charts not loading | Ensure you are logged in (API requires session) |
| Port 5000 in use | Change port in `app.py`: `app.run(port=5001)` |

---

## SQL Demo Queries

Run `database/queries.sql` in MySQL Workbench to see:
- Total blood units by group (`GROUP BY`, `SUM`)
- Hospital-wise requests (`INNER JOIN`)
- Top donors (`HAVING`)
- Pending requests (view)
- Nested subqueries

---

## Future Improvements

- Email/SMS notifications (real integration)
- PDF export of reports
- Role-based access (staff vs admin)
- Donor appointment scheduling
- API for mobile app
- Audit log table

---

## Default Login

- **Username:** `admin`
- **Password:** `admin123`

---

## License

Educational use — college DBMS mini project.
