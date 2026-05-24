# ER Diagram Explanation — Blood Bank Management System

## Entity-Relationship Overview

```
┌─────────────┐       ┌──────────────┐       ┌─────────────┐
│   Admin     │       │  Blood_Bank  │◄──────│ Blood_Stock │
└──────┬──────┘       └──────┬───────┘       └─────────────┘
       │                     │
       │ approves            │ receives
       ▼                     ▼
┌─────────────┐       ┌──────────────┐       ┌─────────────┐
│Blood_Request│──────►│   Patient    │       │   Donor     │
└──────┬──────┘       └──────┬───────┘       └──────┬──────┘
       │                     │                     │
       │ linked              │ issued to           │ donates
       ▼                     ▼                     ▼
┌─────────────┐       ┌──────────────┐       ┌──────────────┐
│  Hospital   │       │ Blood_Issue  │       │  Donation    │
└─────────────┘       └──────────────┘       └──────────────┘
```

## Relationships (Cardinality)

| Relationship | Type | Description |
|-------------|------|-------------|
| Blood_Bank → Blood_Stock | 1:N | Each bank maintains stock for multiple blood groups |
| Blood_Bank → Donation | 1:N | Donations are received at a specific bank |
| Donor → Donation | 1:N | One donor can donate multiple times |
| Patient → Blood_Request | 1:N | A patient may have several requests |
| Hospital → Blood_Request | 1:N | Hospitals submit multiple requests |
| Patient → Blood_Issue | 1:N | Blood can be issued to a patient multiple times |
| Blood_Request → Blood_Issue | 1:0..1 | An issue may be linked to an approved request |
| Admin → Blood_Request | 1:N | Admin approves/rejects requests |
| Hospital → Patient | 1:N | Patients may be admitted at a hospital |

## Primary Keys

Every table uses `AUTO_INCREMENT` integer primary keys (`donor_id`, `patient_id`, etc.).

## Foreign Keys

- `Blood_Stock.blood_bank_id` → `Blood_Bank.blood_bank_id`
- `Donation.donor_id` → `Donor.donor_id`
- `Donation.blood_bank_id` → `Blood_Bank.blood_bank_id`
- `Blood_Request.patient_id` → `Patient.patient_id`
- `Blood_Request.hospital_id` → `Hospital.hospital_id`
- `Blood_Issue.patient_id` → `Patient.patient_id`
- `Blood_Issue.request_id` → `Blood_Request.request_id` (optional)

## Normalization (3NF)

- **1NF**: All attributes are atomic (no repeating blood groups in one row).
- **2NF**: No partial dependencies; stock is split by `(blood_bank_id, blood_group)`.
- **3NF**: Hospital details are in `Hospital`, not duplicated in `Blood_Request`.

## Mermaid ER Diagram

```mermaid
erDiagram
    Blood_Bank ||--o{ Blood_Stock : maintains
    Blood_Bank ||--o{ Donation : receives
    Donor ||--o{ Donation : gives
    Hospital ||--o{ Patient : admits
    Hospital ||--o{ Blood_Request : submits
    Patient ||--o{ Blood_Request : needs
    Patient ||--o{ Blood_Issue : receives
    Blood_Bank ||--o{ Blood_Issue : supplies
    Blood_Request ||--o| Blood_Issue : fulfills
    Admin ||--o{ Blood_Request : processes
```
