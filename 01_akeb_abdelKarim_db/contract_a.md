# Day 1 Handoff Contract — Person A (DB Architect)

**Owner:** Person A — `akeb_abdelKarim`

Database design and scripts are ready for Person B (GUI/Backend) and Person C (Data/Report).

## PostgreSQL Connection Details
- **Host:** `localhost`
- **Port:** `5432`
- **Database Name:** `enscs_internships`

## Application Login
- The desktop app logs in as an **admin** stored in `admins` (`email`, bcrypt `password_hash`).
- Students do not log in; they are records in `students` managed by the office.

## RBAC Role Credentials (Defined in `sql/security_roles.sql`)
- **Admin Role:** `internship_admin` | **Password:** `Admin@123` (desktop application role)
- **Read-only Role:** `internship_readonly` | **Password:** `ReadOnly@123` (reporting/audit DB role — read-only, no `admins` access, not an app login)

## Frozen Tables (Strict 3NF)
1. `admins` (`admin_id` PK)
2. `students` (`student_id` PK)
3. `companies` (`company_id` PK)
4. `offers` (`offer_id` PK, `company_id` FK)
5. `applications` (PK `(student_id, offer_id)`, FKs to `students` and `offers`)
6. `internships` (`internship_id` PK, composite FK `(student_id, offer_id)` → `applications`, partial unique index `uq_one_active_internship_per_student` on `(student_id) WHERE status IN ('ACTIVE','VALIDATED')`)
7. `evaluations` (`internship_id` PK/FK → `internships`) + view `v_internship_evaluations`

## Status Values
- `offers.status`: `OPEN`, `CLOSED`
- `applications.status`: `PENDING`, `ACCEPTED`, `REJECTED`, `WITHDRAWN`
- `internships.status`: `ACTIVE`, `VALIDATED`, `COMPLETED`, `CANCELLED`

## Important Derived Value
- `remaining_places` is not stored; compute it as `offers.capacity` minus the number of `ACCEPTED` applications (or active placements) for the offer.

## Verification Checklist
- [x] `schema.sql` runs with 0 errors on an empty PostgreSQL database (tested on PostgreSQL 14.25)
- [x] `security_roles.sql` runs with 0 errors (tested on PostgreSQL 14.25)
- [x] Test constraints/triggers/index live (duplicate application, closed/full offer, auto-create internship, auto-close full offer, partial unique index for ACTIVE/VALIDATED, status transitions, evaluation rules, capacity reduction, view, role grants)
- [x] `diagrams/er_diagram.png` exported in high resolution
- [x] `diagrams/relational_schema.png` exported in high resolution
