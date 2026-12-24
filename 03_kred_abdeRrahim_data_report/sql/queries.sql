-- SQL queries for the ENSCS internship database.
-- Queries 1-5 have [DASHBOARD] tags because the Tkinter app reads the title
-- from that line, so keep them as they are.

-- [DASHBOARD] Active & Validated Internships Overview
SELECT
    i.internship_id,
    s.student_id,
    s.full_name       AS student_name,
    s.program,
    s.year,
    c.name            AS company_name,
    o.title           AS offer_title,
    o.location,
    i.status,
    i.start_date,
    i.end_date
FROM internships i
JOIN students  s ON s.student_id = i.student_id
JOIN offers    o ON o.offer_id   = i.offer_id
JOIN companies c ON c.company_id = o.company_id
WHERE i.status IN ('ACTIVE', 'VALIDATED')
ORDER BY i.status ASC, i.start_date ASC, s.full_name ASC;

-- [DASHBOARD] Companies Ranked by Hosted Internships & Avg Score
SELECT
    c.company_id,
    c.name                                    AS company_name,
    c.sector,
    COUNT(DISTINCT i.internship_id)           AS hosted_internships,
    COUNT(e.internship_id)                    AS evaluated_count,
    ROUND(AVG(e.score), 2)                    AS avg_score,
    MIN(e.score)                              AS min_score,
    MAX(e.score)                              AS max_score
FROM companies c
JOIN offers o
    ON o.company_id = c.company_id
JOIN internships i
    ON i.offer_id = o.offer_id
   AND i.status <> 'CANCELLED'
LEFT JOIN evaluations e
    ON e.internship_id = i.internship_id
GROUP BY c.company_id, c.name, c.sector
HAVING COUNT(DISTINCT i.internship_id) >= 1
ORDER BY avg_score DESC NULLS LAST, hosted_internships DESC, c.name ASC;

-- avg_score stays NULL for companies that only have ungraded internships
-- [DASHBOARD] Open Offers With Remaining Available Slots
SELECT
    o.offer_id,
    c.name                                                                        AS company_name,
    o.title,
    o.location,
    o.start_date,
    o.end_date,
    o.capacity,
    COUNT(DISTINCT i.internship_id) FILTER (WHERE i.status IN ('ACTIVE', 'VALIDATED'))
                                                                                  AS occupied_slots,
    o.capacity - COUNT(DISTINCT i.internship_id) FILTER (WHERE i.status IN ('ACTIVE', 'VALIDATED'))
                                                                                  AS remaining_slots
FROM offers o
JOIN companies c
    ON c.company_id = o.company_id
LEFT JOIN internships i
    ON i.offer_id = o.offer_id
WHERE o.status = 'OPEN'
GROUP BY o.offer_id, c.name, o.title, o.location, o.start_date, o.end_date, o.capacity
HAVING o.capacity > COUNT(DISTINCT i.internship_id) FILTER (WHERE i.status IN ('ACTIVE', 'VALIDATED'))
ORDER BY remaining_slots DESC, o.start_date ASC, o.offer_id ASC;

-- [DASHBOARD] Senior Students Without an Active/Validated Internship
SELECT
    s.student_id,
    s.full_name                                                        AS student_name,
    s.email,
    s.program,
    s.year,
    COUNT(DISTINCT a.offer_id)                                         AS total_applications,
    COUNT(DISTINCT a.offer_id) FILTER (WHERE a.status = 'PENDING')     AS pending_applications,
    COUNT(DISTINCT i.internship_id) FILTER (WHERE i.status = 'COMPLETED')
                                                                       AS completed_internships
FROM students s
LEFT JOIN applications a
    ON a.student_id = s.student_id
LEFT JOIN internships i
    ON i.student_id = s.student_id
WHERE s.year >= 3
  AND NOT EXISTS (
      SELECT 1
      FROM internships active_i
      WHERE active_i.student_id = s.student_id
        AND active_i.status IN ('ACTIVE', 'VALIDATED')
  )
GROUP BY s.student_id, s.full_name, s.email, s.program, s.year
ORDER BY s.year DESC, completed_internships DESC, s.full_name ASC;

-- [DASHBOARD] Application Acceptance Rate by Company
SELECT
    c.company_id,
    c.name                                                                           AS company_name,
    COUNT(*)                                                                         AS total_applications,
    COUNT(*) FILTER (WHERE a.status = 'ACCEPTED')                                    AS accepted_count,
    COUNT(*) FILTER (WHERE a.status = 'PENDING')                                     AS pending_count,
    COUNT(*) FILTER (WHERE a.status = 'REJECTED')                                    AS rejected_count,
    COUNT(*) FILTER (WHERE a.status = 'WITHDRAWN')                                   AS withdrawn_count,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE a.status = 'ACCEPTED') / COUNT(*),
        2
    )                                                                                AS acceptance_rate_pct
FROM companies c
JOIN offers o
    ON o.company_id = c.company_id
JOIN applications a
    ON a.offer_id = o.offer_id
GROUP BY c.company_id, c.name
HAVING COUNT(*) >= 2
ORDER BY acceptance_rate_pct DESC, total_applications DESC, c.name ASC;

-- Extra queries for the report, not used by the dashboard.

-- Q6: internships scoring above the overall average
SELECT
    v.internship_id,
    v.student_name,
    v.company_name,
    v.offer_title,
    v.internship_status,
    v.supervisor_name,
    v.score,
    ROUND((SELECT AVG(score) FROM evaluations), 2) AS overall_avg_score,
    ROUND(v.score - (SELECT AVG(score) FROM evaluations), 2) AS delta_vs_avg
FROM v_internship_evaluations v
WHERE v.score IS NOT NULL
  AND v.score > (SELECT AVG(score) FROM evaluations)
ORDER BY v.score DESC, v.student_name ASC;

-- Q7: companies whose applicants are on average from a higher year than
-- the student body overall
SELECT
    c.company_id,
    c.name                                         AS company_name,
    c.sector,
    COUNT(*)                                       AS applicant_count,
    ROUND(AVG(s.year), 2)                          AS avg_applicant_year,
    ROUND((SELECT AVG(year) FROM students), 2)     AS overall_avg_year
FROM companies c
JOIN offers o
    ON o.company_id = c.company_id
JOIN applications a
    ON a.offer_id = o.offer_id
JOIN students s
    ON s.student_id = a.student_id
GROUP BY c.company_id, c.name, c.sector
HAVING COUNT(*) >= 2
   AND AVG(s.year) > (SELECT AVG(year) FROM students)
ORDER BY avg_applicant_year DESC, applicant_count DESC, c.name ASC;

-- Q8: supervisor workload and evaluation summary
SELECT
    e.supervisor_name,
    COUNT(*)                                                         AS total_supervised,
    SUM(CASE WHEN i.status = 'COMPLETED' THEN 1 ELSE 0 END)          AS completed_count,
    SUM(CASE WHEN i.status = 'VALIDATED' THEN 1 ELSE 0 END)          AS validated_count,
    SUM(CASE WHEN i.status = 'ACTIVE'    THEN 1 ELSE 0 END)          AS active_count,
    ROUND(AVG(e.score), 2)                                           AS avg_score,
    STRING_AGG(DISTINCT c.name, ', ' ORDER BY c.name)                AS companies
FROM evaluations e
JOIN internships i
    ON i.internship_id = e.internship_id
JOIN offers o
    ON o.offer_id = i.offer_id
JOIN companies c
    ON c.company_id = o.company_id
GROUP BY e.supervisor_name
ORDER BY total_supervised DESC, avg_score DESC, e.supervisor_name ASC;
