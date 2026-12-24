# Day 2 Handoff Contract — Person B (GUI & Backend)

**Owner:** Person B — `bel_Koussai`

The desktop application **InternHub** is ready for Person C's `seed.sql` and
`queries.sql`. It matches Person A's frozen schema in
`../01_akeb_abdelKarim_db/sql/schema.sql` and `contract_a.md`.

## Database Access (from contract_a)
- **Host:** `localhost` · **Port:** `55432` · **Database:** `enscs_internships`
- **App role:** `internship_admin` / `Admin@123` (never the `postgres` superuser)
- Defaults live in `app/config.py`; they can be overridden with environment
  variables `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`.
- The app logs in against `admins (email, password_hash, full_name)` with
  `bcrypt.checkpw` (cost 12). Students do not log in (per `contract_a.md`).

## bcrypt Hashes (output of `python gen_hashes.py`, cost 12)
- **`Admin@123`**
  ```
  $2b$12$9xU5XxU7.FqDwX8PgNxEs.1XuK3NI9.3x5JiCPU/WugMZ3JEsa4tq
  ```
- **`Student@123`**
  ```
  $2b$12$uW/A.qOqC9QKlJdSXM7qS.05gg3cR6YZPCRdGE8yIMwj.sJtxZBMe
  ```

Example admin row for `seed.sql` (the email can be any valid admin email;
the real `seed.sql` uses `admin1@enscs.edu.dz` … `admin5@enscs.edu.dz`):

```sql
INSERT INTO admins (email, password_hash, full_name)
VALUES ('admin1@enscs.edu.dz',
        '$2b$12$9xU5XxU7.FqDwX8PgNxEs.1XuK3NI9.3x5JiCPU/WugMZ3JEsa4tq',
        'Admin');
```

## Dashboard Queries in `queries.sql`

The app resolves `queries.sql` in this order (see `app/config.py`):
1. `../sql/queries.sql` relative to `app/` → `02_bel_Koussai_gui/sql/queries.sql` (final ZIP layout)
2. `../../03_kred_abdeRrahim_data_report/sql/queries.sql` relative to `app/` (monorepo layout)

`app/ui_dashboard.py` parses every block of the form `-- [DASHBOARD] Title`
followed by a SQL statement ending with `;`. Titles are matched
case-insensitively; any missing title falls back to the identical built-in
query, so the app never breaks if `queries.sql` is absent or partial.

Exact blocks expected (aliases matter for `Recent Applications`; the COUNT
queries may return any single numeric column):

```sql
-- [DASHBOARD] Total Students
SELECT COUNT(*) AS total FROM students;

-- [DASHBOARD] Total Companies
SELECT COUNT(*) AS total FROM companies;

-- [DASHBOARD] Active Offers
SELECT COUNT(*) AS total FROM offers WHERE status = 'OPEN';

-- [DASHBOARD] Pending Applications
SELECT COUNT(*) AS total FROM applications WHERE status = 'PENDING';

-- [DASHBOARD] Ongoing Internships
SELECT COUNT(*) AS total FROM internships WHERE status IN ('ACTIVE', 'VALIDATED');

-- [DASHBOARD] Recent Applications
SELECT s.full_name AS student,
       o.title AS offer,
       c.name AS company,
       a.applied_date AS applied_date,
       a.status AS status
FROM applications a
JOIN students s ON s.student_id = a.student_id
JOIN offers o ON o.offer_id = a.offer_id
JOIN companies c ON c.company_id = o.company_id
ORDER BY a.applied_date DESC, s.full_name
LIMIT 5;
```

## Backend / Error Handling Notes
- `integration/database_adapter.py` catches PostgreSQL `UniqueViolation`
  (including `uq_one_active_internship_per_student` and duplicate application
  PK) and trigger `RAISE EXCEPTION` messages, and shows them in clean popups.
- Accepting a `PENDING` application updates its status; Person A's triggers
  automatically create the `ACTIVE` internship, close a full offer, and reject
  invalid transitions/capacities with readable popup messages.
- Internships are not created manually in the UI; they come from accepted
  applications. Evaluations can only be added for non-cancelled internships
  without an evaluation yet.
