-- ============================================================================
-- ENSCS Internship Management System (Topic 8) - seed.sql
-- Adapted to match 01_akeb_abdelKarim_db/sql/schema.sql exactly.
-- ----------------------------------------------------------------------------
-- Target tables and columns:
--   admins       (admin_id, email, password_hash, full_name)
--   students     (student_id, email, full_name, program, year)
--   companies    (company_id, name, sector, phone, email, address)
--   offers       (offer_id, company_id, title, description, location,
--                 start_date, end_date, capacity, status)
--   applications (student_id, offer_id, motivation, status, applied_date)
--   internships  (internship_id, student_id, offer_id, status,
--                 start_date, end_date)
--   evaluations  (internship_id, supervisor_name, score, comments, eval_date)
--
-- Notes:
--   * Explicit primary keys are supplied so foreign keys are deterministic.
--     Identity sequences are synchronised at the end of the transaction.
--   * Password hashes in admins are real bcrypt hashes (cost 12) for:
--       Admin@123 -> used by admin1..admin5@enscs.edu.dz
--   * Students do not log in (no user/password table per schema.sql).
--   * Run after schema.sql with:
--       psql -d enscs_internships -v ON_ERROR_STOP=1 -f seed.sql
-- ============================================================================

BEGIN;

SET client_encoding = 'UTF8';

-- ============================================================================
-- 1. ADMINS (5 rows: admin1..admin5@enscs.edu.dz)
-- ============================================================================
INSERT INTO admins (admin_id, email, password_hash, full_name) VALUES
(1, 'admin1@enscs.edu.dz', '$2b$12$CtJEojzaLmCEC5OFNSsra.AO0vMfdKP4Z0IrODFGWm4IWyBy2ewtK', 'Dr. Khaled Bencherif'),
(2, 'admin2@enscs.edu.dz', '$2b$12$CtJEojzaLmCEC5OFNSsra.AO0vMfdKP4Z0IrODFGWm4IWyBy2ewtK', 'Mme Amira Mansour'),
(3, 'admin3@enscs.edu.dz', '$2b$12$CtJEojzaLmCEC5OFNSsra.AO0vMfdKP4Z0IrODFGWm4IWyBy2ewtK', 'M. Sofiane Khelifa'),
(4, 'admin4@enscs.edu.dz', '$2b$12$CtJEojzaLmCEC5OFNSsra.AO0vMfdKP4Z0IrODFGWm4IWyBy2ewtK', 'Mme Nadia Bouaziz'),
(5, 'admin5@enscs.edu.dz', '$2b$12$CtJEojzaLmCEC5OFNSsra.AO0vMfdKP4Z0IrODFGWm4IWyBy2ewtK', 'M. Karim Saidi');

-- ============================================================================
-- 2. STUDENTS (20 rows)
--    year mapping: 1 = 1CP, 2 = 2CP, 3 = 1CS, 4 = 2CS, 5 = 3CS
-- ============================================================================
INSERT INTO students (student_id, email, full_name, program, year) VALUES
(1,  'student1@enscs.edu.dz',  'Yacine Benali',        'Cybersecurity Engineering',        5),
(2,  'student2@enscs.edu.dz',  'Amina Boudiaf',        'Applied Cryptography',             4),
(3,  'student3@enscs.edu.dz',  'Mohamed Amine Cherif', 'Industrial & OT Security',         3),
(4,  'student4@enscs.edu.dz',  'Lina Hamdani',         'Offensive Security',               4),
(5,  'student5@enscs.edu.dz',  'Karim Belkacem',       'Cloud & DevSecOps Security',       5),
(6,  'student6@enscs.edu.dz',  'Sarah Merabet',        'Secure Software Engineering',      3),
(7,  'student7@enscs.edu.dz',  'Nour El Houda Ziani',  'Preparatory Cycle (CP)',           2),
(8,  'student8@enscs.edu.dz',  'Abdelkader Mansouri',  'Network & SOC Operations',         5),
(9,  'student9@enscs.edu.dz',  'Imene Tadjer',         'Applied Cryptography',             4),
(10, 'student10@enscs.edu.dz', 'Riad Bouzid',          'Preparatory Cycle (CP)',           1),
(11, 'student11@enscs.edu.dz', 'Selma Ait Ahmed',      'Offensive Security',               5),
(12, 'student12@enscs.edu.dz', 'Walid Khelifi',        'Preparatory Cycle (CP)',           2),
(13, 'student13@enscs.edu.dz', 'Kenza Rahmani',        'Vulnerability Management',         3),
(14, 'student14@enscs.edu.dz', 'Sofiane Meziane',      'AI & Data Security',               4),
(15, 'student15@enscs.edu.dz', 'Meriem Saidi',         'Digital Forensics & DFIR',         5),
(16, 'student16@enscs.edu.dz', 'Anis Bensalem',        'Preparatory Cycle (CP)',           1),
(17, 'student17@enscs.edu.dz', 'Farouk Ouali',         'Preparatory Cycle (CP)',           2),
(18, 'student18@enscs.edu.dz', 'Ines Larbi',           'Network & Cloud Security',         3),
(19, 'student19@enscs.edu.dz', 'Bilal Slimani',        'Embedded & IoT Security',          5),
(20, 'student20@enscs.edu.dz', 'Rania Boukhalfa',      'Governance, Risk & Compliance',    4);

-- ============================================================================
-- 3. COMPANIES (16 Algerian / cybersecurity organizations across 6 cities)
-- ============================================================================
INSERT INTO companies (company_id, name, sector, phone, email, address) VALUES
(1,  'Algérie Télécom',      'Telecommunications',            '+213 21 82 38 38', 'recrutement@algerietelecom.dz',  'Route Nationale N°5, Cinq Maisons, Mohammadia, Alger'),
(2,  'CERIST',               'Research and Cybersecurity',    '+213 23 25 56 01', 'rh@cerist.dz',                   'Rue des Trois Frères Aïssou, Ben Aknoun, Alger'),
(3,  'Sonatrach',            'Oil and Gas',                   '+213 21 54 70 00', 'recrutement@sonatrach.com',      'Djenane El Malik, Hydra, Alger'),
(4,  'Djezzy',               'Telecommunications',            '+213 770 85 00 00','careers@djezzy.dz',              'Route de Wilaya, Dar El Beïda, Alger'),
(5,  'Ooredoo Algérie',      'Telecommunications',            '+213 550 00 00 00','talent@ooredoo.dz',              '66 Route d''Ouled Fayet, Chéraga, Alger'),
(6,  'Yassir',               'Mobility and Technology',       '+213 23 50 12 40', 'internships@yassir.com',         'Val d''Hydra, Hydra, Alger'),
(7,  'Mobilis',              'Telecommunications',            '+213 661 60 00 00','recrutement@mobilis.dz',         'Quartier d''Affaires, Bab Ezzouar, Alger'),
(8,  'Naftal',               'Energy Distribution',           '+213 21 38 13 13', 'rh@naftal.dz',                   'Route des Dunes, Chéraga, Alger'),
(9,  'BNA',                  'Banking',                       '+213 21 43 99 98', 'recrutement@bna.dz',             '8 Boulevard Ernesto Che Guevara, Alger'),
(10, 'Algérie Poste',        'Postal and Financial Services', '+213 21 90 15 15', 'stage@algerieposte.dz',          'Quartier des Affaires, Bab Ezzouar, Alger'),
(11, 'Cevital',              'Agrifood Industry',             '+213 34 20 20 00', 'careers@cevital.com',            'Nouveau Quai, Port de Béjaïa, Béjaïa'),
(12, 'Condor Electronics',   'Electronics and Manufacturing', '+213 35 87 63 00', 'rh@condor.dz',                   'Zone Industrielle, Bordj Bou Arréridj'),
(13, 'Biopharm',             'Pharmaceuticals',               '+213 31 66 20 10', 'recrutement@biopharm.dz',        'Zone Industrielle Palma, Constantine'),
(14, 'IRIS Technologies',    'IT and Cybersecurity',          '+213 23 48 91 20', 'internship@iris.dz',             'Cyberparc de Sidi Abdellah, Rahmania, Alger'),
(15, 'SecureNet DZ',         'Cybersecurity Services',        '+213 41 29 44 10', 'jobs@securenet-dz.com',          'Boulevard de la Soummam, Oran'),
(16, 'CyberDefense Algérie', 'Cybersecurity Consulting',      '+213 31 82 55 30', 'careers@cyberdefense-dz.com',    'Cité El Hidhab, Sétif');

-- ============================================================================
-- 4. OFFERS (20 offers: 10 CLOSED, 10 OPEN)
--    capacity > 0, end_date > start_date
-- ============================================================================
INSERT INTO offers (
    offer_id, company_id, title, description, location,
    start_date, end_date, capacity, status
) VALUES
(1,  1,  'SOC Analyst Intern',
 'Monitor SIEM alerts, triage network incidents and document escalation procedures under the supervision of the SOC team.',
 'Alger', '2026-03-02', '2026-05-25', 3, 'CLOSED'),
(2,  2,  'Cryptography Research Intern',
 'Contribute to applied cryptography research on post-quantum primitives and help prototype secure key-exchange proofs of concept.',
 'Alger', '2026-03-09', '2026-06-29', 2, 'CLOSED'),
(3,  3,  'OT/ICS Security Intern',
 'Assess industrial control systems, map OT assets and recommend network segmentation controls for SCADA environments.',
 'Alger', '2026-03-23', '2026-06-29', 2, 'CLOSED'),
(4,  4,  'Penetration Testing Intern',
 'Perform authorized web and internal network penetration tests, reproduce findings and write remediation reports.',
 'Alger', '2026-03-30', '2026-06-08', 2, 'CLOSED'),
(5,  5,  'Cloud Security Intern',
 'Review cloud IAM policies, harden container workloads and automate security checks in CI/CD pipelines.',
 'Alger', '2026-04-13', '2026-07-06', 3, 'CLOSED'),
(6,  6,  'Backend Software Engineering Intern',
 'Build and test REST APIs, write integration tests and contribute to secure authentication services.',
 'Alger', '2026-04-27', '2026-07-20', 2, 'CLOSED'),
(7,  7,  'Network Defense Intern',
 'Configure firewalls and IDS rules, analyse NetFlow data and support perimeter defence operations.',
 'Alger', '2026-05-11', '2026-07-20', 2, 'CLOSED'),
(8,  8,  'Vulnerability Assessment Intern',
 'Run authenticated and unauthenticated scans, validate findings and track remediation with asset owners.',
 'Alger', '2026-05-18', '2026-07-13', 2, 'CLOSED'),
(9,  9,  'Fraud Detection and Data Analytics Intern',
 'Analyse banking transactions, prototype anomaly detection models and document fraud indicators.',
 'Alger', '2026-06-08', '2026-09-28', 2, 'CLOSED'),
(10, 10, 'Digital Forensics Intern',
 'Acquire and preserve disk and memory evidence, analyse artefacts and prepare forensic examination reports.',
 'Alger', '2026-06-22', '2026-08-31', 2, 'CLOSED'),
(11, 14, 'Security Operations Center (SOC) Intern',
 'Investigate security events, tune detection rules and produce daily threat intelligence briefings.',
 'Alger (Hybrid)', '2026-12-01', '2027-02-23', 3, 'OPEN'),
(12, 15, 'Web Application Pentesting Intern',
 'Test web applications and APIs against the OWASP Top 10 and deliver clear proof-of-concept reports.',
 'Oran (Hybrid)', '2026-12-07', '2027-02-15', 2, 'OPEN'),
(13, 16, 'Incident Response Intern',
 'Support containment and eradication activities during simulated intrusions and maintain incident timelines.',
 'Sétif', '2027-01-25', '2027-03-22', 2, 'OPEN'),
(14, 11, 'IT Infrastructure and Network Security Intern',
 'Administer segmented campus networks, review firewall policies and harden Windows and Linux servers.',
 'Béjaïa', '2027-01-18', '2027-04-12', 2, 'OPEN'),
(15, 12, 'Embedded Systems Security Intern',
 'Analyse firmware images, test debug interfaces and document secure boot recommendations for IoT devices.',
 'Bordj Bou Arréridj', '2027-02-08', '2027-05-31', 2, 'OPEN'),
(16, 13, 'Data Privacy and Compliance Intern',
 'Map personal data flows, support GDPR-style impact assessments and draft privacy awareness material.',
 'Constantine', '2027-01-25', '2027-03-22', 1, 'OPEN'),
(17, 3,  'Cybersecurity Awareness Intern',
 'Design phishing simulation campaigns, prepare awareness workshops and measure employee reporting rates.',
 'Alger', '2027-02-01', '2027-03-15', 2, 'OPEN'),
(18, 6,  'Mobile Application Security Intern',
 'Perform static and dynamic analysis of Android and iOS applications and document API security weaknesses.',
 'Alger (Hybrid)', '2027-02-01', '2027-04-12', 2, 'OPEN'),
(19, 1,  'NOC and DDoS Monitoring Intern',
 'Monitor backbone availability and DDoS alerts, classify attacks and coordinate mitigation with network engineers.',
 'Alger', '2027-02-15', '2027-04-12', 3, 'OPEN'),
(20, 2,  'AI for Threat Detection Intern',
 'Explore machine learning models for intrusion detection and evaluate them on labelled network traffic datasets.',
 'Alger (Hybrid)', '2027-02-15', '2027-08-02', 2, 'OPEN');

-- ============================================================================
-- 5. APPLICATIONS (35 rows, composite PK (student_id, offer_id))
--    ACCEPTED: 18, PENDING: 5, REJECTED: 7, WITHDRAWN: 5
--    All 5 PENDING rows target OPEN offers for students with no
--    ACTIVE/VALIDATED internship (passes trg_applications_before_insert).
-- ============================================================================
INSERT INTO applications (
    student_id, offer_id, motivation, status, applied_date
) VALUES
-- ACCEPTED (18) — exact pairs used by internships below
(1,  1,  'Hands-on SOC experience and incident reporting are my main goals for this internship.', 'ACCEPTED',  '2026-01-20'),
(8,  1,  'I am eager to apply my network monitoring labs to a large telecom environment.', 'ACCEPTED',  '2026-01-24'),
(2,  2,  'Applied cryptography is my favourite topic and I would like to contribute to CERIST research.', 'ACCEPTED',  '2026-01-28'),
(9,  2,  'I would like to deepen my knowledge of key exchange protocols through guided research.', 'ACCEPTED',  '2026-02-02'),
(3,  3,  'Protecting industrial control systems is a key national challenge and I want to specialize in OT security.', 'ACCEPTED',  '2026-02-10'),
(10, 3,  'I am motivated to learn SCADA asset discovery and segmentation in a real energy company.', 'ACCEPTED',  '2026-02-14'),
(4,  4,  'I have practised web pentesting in labs and want to perform authorized tests on real systems.', 'ACCEPTED',  '2026-02-16'),
(11, 4,  'I enjoy offensive security and want to improve my reporting and remediation skills.', 'ACCEPTED',  '2026-02-20'),
(5,  5,  'Cloud hardening and DevSecOps are central to my career plan and this offer matches them.', 'ACCEPTED',  '2026-03-03'),
(12, 5,  'I want to learn how IAM reviews and container security are managed at a telecom operator.', 'ACCEPTED',  '2026-03-07'),
(6,  6,  'Secure backend development is my strongest area and I look forward to contributing to Yassir services.', 'ACCEPTED',  '2026-03-18'),
(7,  7,  'I want to build practical skills in firewall administration and network traffic analysis.', 'ACCEPTED',  '2026-04-01'),
(13, 8,  'Vulnerability management is a natural next step after my certification labs and I am ready to help.', 'ACCEPTED',  '2026-04-10'),
(14, 9,  'I am interested in applying data analytics and machine learning to banking fraud detection.', 'ACCEPTED',  '2026-05-10'),
(15, 10, 'Digital forensics is my chosen specialization and I want to handle evidence in a professional setting.', 'ACCEPTED',  '2026-05-22'),
(16, 8,  'I would like to discover vulnerability assessment and contribute to Naftal remediation tracking.', 'ACCEPTED',  '2026-04-12'),
(1,  11, 'IRIS Technologies is a reference in Algerian cybersecurity and I want to grow in its SOC team.', 'ACCEPTED',  '2026-10-20'),
(2,  12, 'I am looking for hands-on web application testing missions with clear report writing.', 'ACCEPTED',  '2026-10-28'),
-- PENDING (5)
(17, 13, 'Incident response is the domain I want to specialize in and I am ready to learn from the team.', 'PENDING',   '2026-11-20'),
(18, 14, 'I am interested in securing industrial infrastructure and improving network segmentation.', 'PENDING',   '2026-11-27'),
(19, 15, 'Embedded security fascinates me and I have worked on small ARM and ESP32 projects.', 'PENDING',   '2026-12-03'),
(20, 16, 'I want to combine my legal awareness with technical skills to support data protection.', 'PENDING',   '2026-12-04'),
(10, 20, 'I would like to explore AI based intrusion detection after my first internship in OT security.', 'PENDING',   '2026-12-16'),
-- REJECTED (7)
(4,  1,  'I am applying to broaden my experience in security operations.', 'REJECTED',  '2026-01-30'),
(5,  2,  'The cryptography research topic aligns well with my coursework.', 'REJECTED',  '2026-02-03'),
(6,  3,  'I want to discover industrial security and its operational constraints.', 'REJECTED',  '2026-02-18'),
(7,  4,  'I would like to develop practical penetration testing skills with Djezzy.', 'REJECTED',  '2026-02-23'),
(8,  5,  'Cloud security is a priority for me and I am motivated to learn quickly.', 'REJECTED',  '2026-03-10'),
(9,  6,  'I enjoy backend development and would like to contribute to secure APIs.', 'REJECTED',  '2026-03-25'),
(10, 7,  'Network defence is a field I want to explore before specializing.', 'REJECTED',  '2026-04-07'),
-- WITHDRAWN (5)
(11, 1,  'I am interested in SOC operations and available for the full internship period.', 'WITHDRAWN', '2026-01-22'),
(12, 2,  'I would like to discover applied cryptography research at CERIST.', 'WITHDRAWN', '2026-02-01'),
(13, 3,  'OT security is a domain I want to learn about during the summer.', 'WITHDRAWN', '2026-02-15'),
(14, 11, 'I want to join a leading Algerian SOC for my end of studies internship.', 'WITHDRAWN', '2026-10-25'),
(15, 12, 'Web application security is close to my heart and I am eager to learn from your testers.', 'WITHDRAWN', '2026-11-02');

-- ============================================================================
-- 6. INTERNSHIPS (18 rows, all backed by ACCEPTED applications)
--    COMPLETED: 10, VALIDATED: 5, ACTIVE: 2, CANCELLED: 1
--    Students 1 and 2 each hold a COMPLETED internship AND an ACTIVE
--    internship on different offers (1/11 and 2/12).
--    No student holds more than one ACTIVE/VALIDATED internship.
-- ============================================================================
INSERT INTO internships (
    internship_id, student_id, offer_id, status, start_date, end_date
) VALUES
-- Past COMPLETED internships (10)
(1,  1,  1,  'COMPLETED', '2026-03-02', '2026-05-25'),
(2,  8,  1,  'COMPLETED', '2026-03-02', '2026-05-25'),
(3,  2,  2,  'COMPLETED', '2026-03-09', '2026-06-29'),
(4,  9,  2,  'COMPLETED', '2026-03-09', '2026-06-29'),
(6,  10, 3,  'COMPLETED', '2026-03-23', '2026-06-29'),
(8,  11, 4,  'COMPLETED', '2026-03-30', '2026-06-08'),
(10, 12, 5,  'COMPLETED', '2026-04-13', '2026-07-06'),
(13, 13, 8,  'COMPLETED', '2026-05-18', '2026-07-13'),
(14, 14, 9,  'COMPLETED', '2026-06-08', '2026-09-28'),
(15, 15, 10, 'COMPLETED', '2026-06-22', '2026-08-31'),
-- Validated internships (5), each evaluated below
(5,  3,  3,  'VALIDATED', '2026-03-23', '2026-06-29'),
(7,  4,  4,  'VALIDATED', '2026-03-30', '2026-06-08'),
(9,  5,  5,  'VALIDATED', '2026-04-13', '2026-07-06'),
(11, 6,  6,  'VALIDATED', '2026-04-27', '2026-07-20'),
(12, 7,  7,  'VALIDATED', '2026-05-11', '2026-07-20'),
-- Cancelled internship (1), not evaluated
(16, 16, 8,  'CANCELLED', '2026-05-25', '2026-07-20'),
-- Current ACTIVE internships (2)
(17, 1,  11, 'ACTIVE',    '2026-12-01', '2027-02-23'),
(18, 2,  12, 'ACTIVE',    '2026-12-07', '2027-02-15');

-- ============================================================================
-- 7. EVALUATIONS (15 rows, PK = internship_id)
--    All belong to COMPLETED or VALIDATED internships (never CANCELLED).
--    score is between 10.00 and 19.50 (average of technical/soft/report scores).
-- ============================================================================
INSERT INTO evaluations (
    internship_id, supervisor_name, score, comments, eval_date
) VALUES
(1,  'M. Rachid Belaid',       16.17, 'Strong autonomy on alert triage; reports were clear and consistently delivered on time.', '2026-05-28'),
(2,  'Mme Nadia Cherifi',      13.67, 'Reliable analyst; escalation notes were accurate and well structured.', '2026-05-29'),
(3,  'M. Samir Haddad',        17.17, 'Excellent theoretical foundations and rigorous documentation of experiments.', '2026-07-02'),
(4,  'Mme Leila Bouzidi',      13.17, 'Good analytical effort; prototype benchmarks need clearer interpretation.', '2026-07-03'),
(5,  'M. Nabil Kaci',          17.00, 'Strong grasp of OT protocols and practical segmentation recommendations.', '2026-07-01'),
(6,  'Mme Samia Toumi',        14.17, 'Good asset inventory work; SCADA risk notes need more detail.', '2026-07-02'),
(7,  'M. Redouane Aissaoui',   16.00, 'Creative tester who documented reproducible proofs of concept.', '2026-06-11'),
(8,  'Mme Kahina Brahimi',     12.67, 'Good technical curiosity; remediation reports need more structure.', '2026-06-12'),
(9,  'M. Mustapha Benkhelifa', 17.83, 'Quick learner on cloud controls and CI/CD security automation.', '2026-07-09'),
(10, 'Mme Farida Zidane',      12.33, 'Solid IAM review; container hardening tasks were completed carefully.', '2026-07-10'),
(11, 'M. Hocine Belhadj',      17.33, 'Delivered clean API code and collaborated effectively with the platform team.', '2026-07-23'),
(12, 'Mme Souad Amrani',       16.50, 'Good firewall and IDS configuration skills; traffic analysis can be deeper.', '2026-07-24'),
(13, 'M. Lounis Ould Ali',     15.00, 'Methodical vulnerability validation and useful remediation tracking.', '2026-07-16'),
(14, 'Mme Djamila Bensaid',    15.00, 'Very good data analysis; model evaluation would benefit from more business context.', '2026-10-01'),
(15, 'M. Mourad Saadi',        16.50, 'Careful evidence handling and well organized forensic reports.', '2026-09-03');

-- ============================================================================
-- 8. SEQUENCE SYNCHRONISATION (5 identity tables)
--    The next generated primary key will be MAX(id) + 1.
-- ============================================================================
SELECT setval(pg_get_serial_sequence('admins', 'admin_id'),           (SELECT MAX(admin_id)      FROM admins),      true);
SELECT setval(pg_get_serial_sequence('students', 'student_id'),       (SELECT MAX(student_id)    FROM students),    true);
SELECT setval(pg_get_serial_sequence('companies', 'company_id'),      (SELECT MAX(company_id)    FROM companies),   true);
SELECT setval(pg_get_serial_sequence('offers', 'offer_id'),           (SELECT MAX(offer_id)      FROM offers),      true);
SELECT setval(pg_get_serial_sequence('internships', 'internship_id'), (SELECT MAX(internship_id) FROM internships), true);

COMMIT;
