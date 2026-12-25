-- negative tests: run after seed.sql, without ON_ERROR_STOP.
-- tests 1-4 must fail and leave no rows.

-- test 1: one active internship per student.
BEGIN;
INSERT INTO applications (student_id, offer_id, motivation, status, applied_date)
VALUES (1, 13, 'Negative test for partial unique index', 'ACCEPTED', CURRENT_DATE);

INSERT INTO internships (student_id, offer_id, status, start_date, end_date)
VALUES (1, 13, 'ACTIVE', '2027-01-25', '2027-03-22');
ROLLBACK;

-- test 2: application 17/13 is still pending.
BEGIN;
INSERT INTO internships (student_id, offer_id, status, start_date, end_date)
VALUES (17, 13, 'ACTIVE', '2027-01-25', '2027-03-22');
ROLLBACK;

-- test 3: score is above 20.
BEGIN;
INSERT INTO evaluations (internship_id, supervisor_name, score, comments, eval_date)
VALUES (17, 'Mme Latifa Merzouk', 25.00, 'Invalid score exceeding 20', '2027-02-24');
ROLLBACK;

-- test 4: internship 16 is cancelled.
BEGIN;
INSERT INTO evaluations (internship_id, supervisor_name, score, comments, eval_date)
VALUES (16, 'M. Tarek Guerroudj', 14.00, 'Should fail for cancelled internship', '2026-07-21');
ROLLBACK;

-- test 5: run as internship_readonly (permission denied).
-- DELETE FROM offers WHERE offer_id = 1;
