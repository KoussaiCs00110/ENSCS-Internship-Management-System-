# Day 1 Handoff Contract — Person A (DB Architect)

**Owner:** Person A — `akeb_abdelKarim`

Fill this out before pushing at the end of Day 1 so Person B and Person C can work without modifying your folder.

## PostgreSQL Connection Details
- **Host:** `localhost`
- **Port:** `5432`
- **Database Name:** `enscs_internships`

## RBAC Role Credentials (Defined in `sql/security_roles.sql`)
- **Admin Role:** `internship_admin` | **Password:** `REPLACE_WITH_ADMIN_DB_PASS`
- **Student Role:** `internship_student` | **Password:** `REPLACE_WITH_STUDENT_DB_PASS`

## Frozen Tables (Strict 3NF)
1. `users`
2. `companies`
3. `students`
4. `offers`
5. `applications`
6. `internships` (composite FK `(student_id, offer_id)` + partial unique index `uq_one_active_internship_per_student`)
7. `evaluations` (+ view `v_internship_evaluations`)

## Verification Checklist
- [ ] `schema.sql` runs with 0 errors on an empty PostgreSQL database
- [ ] `security_roles.sql` runs with 0 errors
- [ ] `diagrams/er_diagram.png` exported in high resolution
