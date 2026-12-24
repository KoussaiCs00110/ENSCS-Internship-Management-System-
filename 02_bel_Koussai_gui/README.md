# ENSCS Internship Management System (Topic 8) — Person B (GUI & Backend)

Desktop application **InternHub** built with Python, CustomTkinter and
PostgreSQL (`psycopg2`), matching the dark-purple mock-up and Person A's schema.

## Team
- **Person A (DB Architect):** `akeb_abdelKarim` — `01_akeb_abdelKarim_db/`
- **Person B (GUI & Backend):** `bel_Koussai` — `02_bel_Koussai_gui/`
- **Person C (Data & Report):** `kred_abdeRrahim` — `03_kred_abdeRrahim_data_report/`

## Prerequisites
- PostgreSQL 14+
- Python 3.10+

## 1. Database Setup
Run Person A's schema and roles, then Person C's seed (see contracts for details):

```bash
createdb enscs_internships
psql -d enscs_internships -f ../01_akeb_abdelKarim_db/sql/schema.sql
psql -d enscs_internships -f ../01_akeb_abdelKarim_db/sql/security_roles.sql
psql -d enscs_internships -f ../03_kred_abdeRrahim_data_report/sql/seed.sql
```

## 2. Run the App
```bash
cd 02_bel_Koussai_gui
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

The app connects as `internship_admin` / `Admin@123` to
`localhost:55432/enscs_internships`. Override with environment variables
`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` (or a `.env` file
in this folder). Login uses an admin from the `admins` table (the seeded
accounts are `admin1@enscs.edu.dz` … `admin5@enscs.edu.dz` with password
`Admin@123`); see `contract_b.md` for the bcrypt hash.

## Features
- Login page (bcrypt check against `admins`)
- Dashboard matching the mock-up: 5 stat cards + recent applications
- CRUD pages for Students, Companies, Offers, Applications, Internships, Evaluations
- Topbar search, global `+ New Offer`, trigger/constraint error popups
- Dashboard SQL read from Person C's tagged `-- [DASHBOARD] Title` queries in
  `queries.sql` (with built-in defaults); see `contract_b.md`
