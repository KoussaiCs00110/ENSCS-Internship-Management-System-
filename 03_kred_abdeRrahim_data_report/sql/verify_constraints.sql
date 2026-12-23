-- ============================================================================
-- ENSCS Internship Management System (Topic 8) - verify_constraints.sql
-- Owner: Person C (kred_abdeRrahim)
--
-- Purpose: 5 targeted NEGATIVE TEST CASES matched to exact IDs in
--          03_kred_abdeRrahim_data_report/sql/seed.sql and the real schema in
--          01_akeb_abdelKarim_db/sql/schema.sql.
--
-- IMPORTANT: Run ONE test at a time (without ON_ERROR_STOP=1 if running all)
--            against a DISPOSABLE database — every test is designed to FAIL
--            in PostgreSQL for report screenshots and live defense.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- TEST 1: Partial Unique Index — uq_one_active_internship_per_student
-- Seed facts:
--   * student_id = 1 (Yacine Benali) already holds ACTIVE internship_id = 17
--     (offer_id = 11) and COMPLETED internship_id = 1 (offer_id = 1).
--   * offer_id = 13 is OPEN with remaining capacity (0 accepted, capacity 2).
-- Note: Updating internship_id = 1 from COMPLETED -> ACTIVE is blocked earlier
--       by trg_internships_before_update ("Invalid internship status transition:
--       COMPLETED -> ACTIVE"). To trigger the partial unique index directly,
--       we wrap an ACCEPTED test application + second ACTIVE insert in a
--       transaction that rolls back on error.
-- Expected error:
--   ERROR: duplicate key value violates unique constraint
--          "uq_one_active_internship_per_student"
-- ----------------------------------------------------------------------------
BEGIN;
INSERT INTO applications (student_id, offer_id, motivation, status, applied_date)
VALUES (1, 13, 'Negative test for partial unique index', 'ACCEPTED', CURRENT_DATE);

INSERT INTO internships (student_id, offer_id, status, start_date, end_date)
VALUES (1, 13, 'ACTIVE', '2027-01-25', '2027-03-22');
ROLLBACK;

-- ----------------------------------------------------------------------------
-- TEST 2: Trigger — trg_internships_before_insert (Unaccepted Application)
-- Seed facts:
--   * Application (student_id = 17, offer_id = 13) exists with status = 'PENDING'
--     (Farouk Ouali -> Incident Response Intern).
-- Expected error:
--   ERROR: An internship requires an ACCEPTED application for student 17 and offer 13
-- ----------------------------------------------------------------------------
INSERT INTO internships (student_id, offer_id, status, start_date, end_date)
VALUES (17, 13, 'ACTIVE', '2027-01-25', '2027-03-22');

-- ----------------------------------------------------------------------------
-- TEST 3: CHECK Constraint — chk_evaluations_score (Score Out of Range)
-- Seed facts:
--   * internship_id = 17 (student_id = 1, offer_id = 11, status = 'ACTIVE')
--     is ungraded and non-cancelled.
--   * Real schema stores a single score column CHECK (score >= 0 AND score <= 20).
-- Expected error:
--   ERROR: new row for relation "evaluations" violates check constraint
--          "chk_evaluations_score"
-- ----------------------------------------------------------------------------
INSERT INTO evaluations (internship_id, supervisor_name, score, comments, eval_date)
VALUES (17, 'Mme Latifa Merzouk', 25.00, 'Invalid score exceeding 20', '2027-02-24');

-- ----------------------------------------------------------------------------
-- TEST 4: Trigger — trg_evaluations_before_insert_update (Cancelled Internship)
-- Seed facts:
--   * internship_id = 16 (student_id = 16, offer_id = 8) has status = 'CANCELLED'
--     and has no evaluation row.
-- Expected error:
--   ERROR: Cannot evaluate a cancelled internship
-- ----------------------------------------------------------------------------
INSERT INTO evaluations (internship_id, supervisor_name, score, comments, eval_date)
VALUES (16, 'M. Tarek Guerroudj', 14.00, 'Should fail for cancelled internship', '2026-07-21');

-- ----------------------------------------------------------------------------
-- TEST 5: RBAC Least-Privilege Check (commented out — run via psql as
--         the real non-admin role defined in security_roles.sql:
--         `internship_readonly`, password `ReadOnly@123`).
--
-- Command:
--   psql -h localhost -p 5432 -U internship_readonly -d enscs_internships ^
--        -c "DELETE FROM offers WHERE offer_id = 1;"
--
-- Expected error:
--   ERROR: permission denied for table offers
-- ----------------------------------------------------------------------------
-- DELETE FROM offers WHERE offer_id = 1;
