# ENSCS Internship Management System (Topic 8)

## Team
- **Person A (DB Architect):** `akeb_abdelKarim` — `01_person_a_db/`
- **Person B (GUI & Backend):** `bel_Koussai` — `02_person_b_gui/`
- **Person C (Data & Report):** `kred_abdeRrahim` — `03_person_c_data_report/`

## Prerequisites
- PostgreSQL 14+
- Python 3.10+

## 1. Database Setup
```bash
createdb enscs_internships
psql -d enscs_internships -f sql/schema.sql
psql -d enscs_internships -f sql/security_roles.sql
psql -d enscs_internships -f sql/seed.sql
```
