# Database Schema Explanation

## Tables Summary

### 1. Donor
Stores blood donor personal and medical eligibility data.
- **Key columns**: `full_name`, `blood_group`, `age` (18–65), `last_donation_date`
- **Constraints**: `CHECK` on age, `ENUM` for blood group and gender

### 2. Blood_Bank
Central blood bank facilities.
- **Unique**: `license_number`

### 3. Blood_Stock
Inventory per bank per blood group.
- **Unique**: `(blood_bank_id, blood_group)` — prevents duplicate stock rows
- **Updated by**: Triggers on `Donation` (increase) and `Blood_Issue` (decrease)

### 4. Patient
Patients requiring blood transfusion.
- **FK**: `hospital_id` → `Hospital`

### 5. Hospital
Partner hospitals that request blood.
- Linked to requests and patients

### 6. Blood_Request
Blood requisition workflow with status tracking.
- **Status flow**: Pending → Approved/Rejected → Issued
- **FK**: `patient_id`, `hospital_id`, `approved_by`

### 7. Donation
Records each donation event.
- **Trigger**: `trg_after_donation_increase_stock` updates inventory

### 8. Blood_Issue
Records blood units issued to patients.
- **Triggers**: Stock check before insert; decrease after insert

### 9. Admin
System administrators for login and approvals.

## DBMS Objects

| Object | File | Purpose |
|--------|------|---------|
| Trigger 1 | `triggers.sql` | Increase stock after donation |
| Trigger 2 | `triggers.sql` | Decrease stock after issue |
| View 1 | `views.sql` | `v_available_blood_stock` |
| View 2 | `views.sql` | `v_pending_blood_requests` |
| Procedure 1 | `procedures.sql` | `sp_register_donor` |
| Procedure 2 | `procedures.sql` | `sp_process_blood_request` |
| Transaction 1 | `procedures.sql` | `sp_transaction_donation` |
| Transaction 2 | `procedures.sql` | `sp_transaction_blood_issue` |

## Sample Data Counts

| Table | Records |
|-------|---------|
| Donor | 20 |
| Patient | 18 |
| Hospital | 5 |
| Blood_Request | 20 |
| Donation | 15 |
| Blood_Issue | 12 |
| Blood_Stock | 24 |
