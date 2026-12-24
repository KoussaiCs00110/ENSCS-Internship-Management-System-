-- Constraint tests for the ENSCS internship database.
-- Covers the partial unique index, the internship and evaluation triggers,
-- and the score check constraint, using IDs from seed.sql.
--
-- Every test is meant to fail. Run this on a disposable database and
-- without ON_ERROR_STOP=1, otherwise psql stops at the first error.
-- Test 5 (RBAC) is commented out at the bottom because it has to be run
-- as internship_readonly, see security_roles.sql.
--
-- Test 1: partial unique index uq_one_active_internship_per_student
-- Student 1 already holds ACTIVE internship 17 (offer 11) and COMPLETED
-- internship 1 (offer 1). Offer 13 is OPEN with 0 accepted, capacity 2.
--
-- Updating internship 1 from COMPLETED to ACTIVE would be caught earlier
-- by trg_internships_before_update ("Invalid internship status transition:
-- COMPLETED -> ACTIVE"), so we trigger the partial unique index directly
-- instead. We add an ACCEPTED application for (1, 13) and then a second
-- ACTIVE internship, in a transaction that rolls back after the error.
--
-- Expected error:
--   ERROR: duplicate key value violates unique constraint
--          "uq_one_active_internship_per_student"
--
-- The ROLLBACK also removes the test application row, so the seed data
-- stays unchanged. Without ON_ERROR_STOP, psql keeps going after each
-- error and runs all four tests in one go (which is what we want for
-- the screenshots).

BEGIN;
INSERT INTO applications (student_id, offer_id, motivation, status, applied_date)
VALUES (1, 13, 'Negative test for partial unique index', 'ACCEPTED', CURRENT_DATE);

INSERT INTO internships (student_id, offer_id, status, start_date, end_date)
VALUES (1, 13, 'ACTIVE', '2027-01-25', '2027-03-22');
ROLLBACK;

-- Test 2: trg_internships_before_insert, unaccepted application
-- Student 17 (Farouk Ouali) has a PENDING application for offer 13
-- (Incident Response Intern), so the insert below has to fail.
--
-- Expected error:
--   An internship requires an ACCEPTED application for student 17
--   and offer 13
--
INSERT INTO internships (student_id, offer_id, status, start_date, end_date)
VALUES (17, 13, 'ACTIVE', '2027-01-25', '2027-03-22');

-- Test 3: CHECK constraint chk_evaluations_score (score out of range)
-- Internship 17 (student 1, offer 11, status ACTIVE) is ungraded and not
-- cancelled, so we can safely try inserting a bad score on it.
-- The schema has one score column with CHECK (score >= 0 AND score <= 20),
-- so 25.00 is out of range and the insert should fail.
--
-- Expected error:
--   ERROR: new row for relation "evaluations" violates check constraint
--          "chk_evaluations_score"
--
INSERT INTO evaluations (internship_id, supervisor_name, score, comments, eval_date)
VALUES (17, 'Mme Latifa Merzouk', 25.00, 'Invalid score exceeding 20', '2027-02-24');

-- Test 4: trg_evaluations_before_insert_update, cancelled internship
-- Seed: internship 16 (student 16, offer 8) is CANCELLED and has no
-- evaluation row yet.
--
-- Expected error:
--   ERROR: Cannot evaluate a cancelled internship
--
-- (the trigger should stop the insert below)
INSERT INTO evaluations (internship_id, supervisor_name, score, comments, eval_date)
VALUES (16, 'M. Tarek Guerroudj', 14.00, 'Should fail for cancelled internship', '2026-07-21');

-- Test 5: RBAC least-privilege check, commented out because it needs to
-- be run as the internship_readonly role from security_roles.sql
-- (password ReadOnly@123).
--
-- Command:
--   psql -h localhost -p 5432 -U internship_readonly -d enscs_internships ^
--        -c "DELETE FROM offers WHERE offer_id = 1;"
--
-- Expected error:
--   ERROR: permission denied for table offers
--
-- DELETE FROM offers WHERE offer_id = 1;
