"""
Configuration for Blood Bank Management System (SQLite).
"""

import os

# SQLite database file path (created automatically on first run)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.environ.get(
    "DATABASE_PATH",
    os.path.join(BASE_DIR, "database", "blood_bank.db"),
)

# Flask settings
SECRET_KEY = os.environ.get("SECRET_KEY", "bbms-dev-secret-change-in-production")
DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"

# Blood groups supported in the system
BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
