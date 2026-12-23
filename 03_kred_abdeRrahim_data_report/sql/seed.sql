-- ============================================================================
-- ENSCS Internship Management System (Topic 8) - seed.sql
-- ----------------------------------------------------------------------------
-- Target tables and columns used by this seed:
--   users        (user_id, email, password_hash, role)
--   companies    (company_id, name, sector, city, website, contact_email)
--   students     (student_id, user_id, first_name, last_name, academic_year, gpa)
--   offers       (offer_id, company_id, title, description, domain,
--                 duration_weeks, max_slots, posted_date, deadline, status)
--   applications (application_id, student_id, offer_id, status, applied_at,
--                 cover_letter)
--   internships  (internship_id, student_id, offer_id, start_date, end_date,
--                 status, supervisor_name)
--   evaluations  (evaluation_id, internship_id, technical_score,
--                 soft_skills_score, report_score, feedback, evaluated_at)
--
-- Notes:
--   * Explicit primary keys are supplied so foreign keys are deterministic.
--     OVERRIDING SYSTEM VALUE keeps the script compatible with GENERATED
--     ALWAYS identity columns as well as serial / plain integer keys.
--   * Sequences are synchronised at the end of the transaction.
--   * Password hashes are real bcrypt hashes (cost 12):
--       Admin@123   -> used by admin1..admin5
--       Student@123 -> used by student1..student20
--   * Run with: psql -v ON_ERROR_STOP=1 -f seed.sql
-- ============================================================================

BEGIN;

SET client_encoding = 'UTF8';

-- ============================================================================
-- 1. USERS (25 rows: 5 admins + 20 students)
-- ============================================================================
INSERT INTO users (user_id, email, password_hash, role) OVERRIDING SYSTEM VALUE VALUES
(1,  'admin1@enscs.edu.dz',   '$2b$12$CtJEojzaLmCEC5OFNSsra.AO0vMfdKP4Z0IrODFGWm4IWyBy2ewtK', 'ADMIN'),
(2,  'admin2@enscs.edu.dz',   '$2b$12$CtJEojzaLmCEC5OFNSsra.AO0vMfdKP4Z0IrODFGWm4IWyBy2ewtK', 'ADMIN'),
(3,  'admin3@enscs.edu.dz',   '$2b$12$CtJEojzaLmCEC5OFNSsra.AO0vMfdKP4Z0IrODFGWm4IWyBy2ewtK', 'ADMIN'),
(4,  'admin4@enscs.edu.dz',   '$2b$12$CtJEojzaLmCEC5OFNSsra.AO0vMfdKP4Z0IrODFGWm4IWyBy2ewtK', 'ADMIN'),
(5,  'admin5@enscs.edu.dz',   '$2b$12$CtJEojzaLmCEC5OFNSsra.AO0vMfdKP4Z0IrODFGWm4IWyBy2ewtK', 'ADMIN'),
(6,  'student1@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(7,  'student2@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(8,  'student3@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(9,  'student4@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(10, 'student5@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(11, 'student6@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(12, 'student7@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(13, 'student8@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(14, 'student9@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(15, 'student10@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(16, 'student11@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(17, 'student12@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(18, 'student13@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(19, 'student14@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(20, 'student15@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(21, 'student16@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(22, 'student17@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(23, 'student18@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(24, 'student19@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT'),
(25, 'student20@enscs.edu.dz', '$2b$12$FR.2FS4wmu6YCxAYnpBNP.ACogUk8Qv0euxEAzGbYEjkBCxmk2NHK', 'STUDENT');

-- ============================================================================
-- 2. COMPANIES (16 organizations across 6 Algerian cities)
-- ============================================================================
INSERT INTO companies (company_id, name, sector, city, website, contact_email) OVERRIDING SYSTEM VALUE VALUES
(1,  'Algérie Télécom',        'Telecommunications',              'Alger',                'https://www.algerietelecom.dz',     'recrutement@algerietelecom.dz'),
(2,  'CERIST',                 'Research and Cybersecurity',      'Alger',                'https://www.cerist.dz',             'rh@cerist.dz'),
(3,  'Sonatrach',              'Oil and Gas',                     'Alger',                'https://www.sonatrach.com',         'recrutement@sonatrach.com'),
(4,  'Djezzy',                 'Telecommunications',              'Alger',                'https://www.djezzy.dz',             'careers@djezzy.dz'),
(5,  'Ooredoo Algérie',        'Telecommunications',              'Alger',                'https://www.ooredoo.dz',            'talent@ooredoo.dz'),
(6,  'Yassir',                 'Mobility and Technology',         'Alger',                'https://www.yassir.com',            'internships@yassir.com'),
(7,  'Mobilis',                'Telecommunications',              'Alger',                'https://www.mobilis.dz',            'recrutement@mobilis.dz'),
(8,  'Naftal',                 'Energy Distribution',             'Alger',                'https://www.naftal.dz',             'rh@naftal.dz'),
(9,  'BNA',                    'Banking',                         'Alger',                'https://www.bna.dz',                'recrutement@bna.dz'),
(10, 'Algérie Poste',          'Postal and Financial Services',   'Alger',                'https://www.algerieposte.dz',       'stage@algerieposte.dz'),
(11, 'Cevital',                'Agrifood Industry',               'Béjaïa',               'https://www.cevital.com',           'careers@cevital.com'),
(12, 'Condor Electronics',     'Electronics and Manufacturing',   'Bordj Bou Arréridj',   'https://www.condor.dz',             'rh@condor.dz'),
(13, 'Biopharm',               'Pharmaceuticals',                 'Constantine',          'https://www.biopharm.dz',           'recrutement@biopharm.dz'),
(14, 'IRIS Technologies',      'IT and Cybersecurity',            'Alger',                'https://www.iris.dz',               'internship@iris.dz'),
(15, 'SecureNet DZ',           'Cybersecurity Services',          'Oran',                 'https://www.securenet-dz.com',      'jobs@securenet-dz.com'),
(16, 'CyberDefense Algérie',   'Cybersecurity Consulting',        'Sétif',                'https://www.cyberdefense-dz.com',   'careers@cyberdefense-dz.com');

-- ============================================================================
-- 3. STUDENTS (20 rows, one-to-one with users 6..25)
--    Academic years: 1CP, 2CP, 1CS, 2CS, 3CS; GPAs: 10.00 .. 18.50
-- ============================================================================
INSERT INTO students (student_id, user_id, first_name, last_name, academic_year, gpa) OVERRIDING SYSTEM VALUE VALUES
(1,  6,  'Yacine',         'Benali',       '3CS', 16.80),
(2,  7,  'Amina',          'Boudiaf',      '2CS', 15.40),
(3,  8,  'Mohamed Amine',  'Cherif',       '1CS', 13.20),
(4,  9,  'Lina',           'Hamdani',      '2CS', 14.60),
(5,  10, 'Karim',          'Belkacem',     '3CS', 12.90),
(6,  11, 'Sarah',          'Merabet',      '1CS', 15.90),
(7,  12, 'Nour El Houda',  'Ziani',        '2CP', 16.40),
(8,  13, 'Abdelkader',     'Mansouri',     '3CS', 11.80),
(9,  14, 'Imene',          'Tadjer',       '2CS', 14.10),
(10, 15, 'Riad',           'Bouzid',       '1CP', 12.30),
(11, 16, 'Selma',          'Ait Ahmed',    '3CS', 17.60),
(12, 17, 'Walid',          'Khelifi',      '2CP', 13.50),
(13, 18, 'Kenza',          'Rahmani',      '1CS', 15.10),
(14, 19, 'Sofiane',        'Meziane',      '2CS', 10.90),
(15, 20, 'Meriem',         'Saidi',        '3CS', 18.50),
(16, 21, 'Anis',           'Bensalem',     '1CP', 11.40),
(17, 22, 'Farouk',         'Ouali',        '2CP', 14.80),
(18, 23, 'Ines',           'Larbi',        '1CS', 16.20),
(19, 24, 'Bilal',          'Slimani',      '3CS', 13.00),
(20, 25, 'Rania',          'Boukhalfa',    '2CS', 17.10);

-- ============================================================================
-- 4. OFFERS (20 offers: 10 CLOSED, 10 OPEN)
--    duration_weeks: 6..24, max_slots: 1..3, deadline >= posted_date
-- ============================================================================
INSERT INTO offers (
    offer_id, company_id, title, description, domain,
    duration_weeks, max_slots, posted_date, deadline, status
) OVERRIDING SYSTEM VALUE VALUES
(1, 1, 'SOC Analyst Intern',
 'Monitor SIEM alerts, triage network incidents and document escalation procedures under the supervision of the SOC team.',
 'Network and Infrastructure Security', 12, 3, '2026-01-12', '2026-02-10', 'CLOSED'),
(2, 2, 'Cryptography Research Intern',
 'Contribute to applied cryptography research on post-quantum primitives and help prototype secure key-exchange proofs of concept.',
 'Cryptography', 16, 2, '2026-01-19', '2026-02-16', 'CLOSED'),
(3, 3, 'OT/ICS Security Intern',
 'Assess industrial control systems, map OT assets and recommend network segmentation controls for SCADA environments.',
 'Industrial Control Systems Security', 14, 2, '2026-02-02', '2026-03-02', 'CLOSED'),
(4, 4, 'Penetration Testing Intern',
 'Perform authorized web and internal network penetration tests, reproduce findings and write remediation reports.',
 'Offensive Security', 10, 2, '2026-02-09', '2026-03-09', 'CLOSED'),
(5, 5, 'Cloud Security Intern',
 'Review cloud IAM policies, harden container workloads and automate security checks in CI/CD pipelines.',
 'Cloud and DevSecOps Security', 12, 3, '2026-03-02', '2026-03-30', 'CLOSED'),
(6, 6, 'Backend Software Engineering Intern',
 'Build and test REST APIs, write integration tests and contribute to secure authentication services.',
 'Software Engineering', 12, 2, '2026-03-16', '2026-04-13', 'CLOSED'),
(7, 7, 'Network Defense Intern',
 'Configure firewalls and IDS rules, analyse NetFlow data and support perimeter defence operations.',
 'Network Security', 10, 2, '2026-03-30', '2026-04-27', 'CLOSED'),
(8, 8, 'Vulnerability Assessment Intern',
 'Run authenticated and unauthenticated scans, validate findings and track remediation with asset owners.',
 'Vulnerability Management', 8, 2, '2026-04-06', '2026-05-04', 'CLOSED'),
(9, 9, 'Fraud Detection and Data Analytics Intern',
 'Analyse banking transactions, prototype anomaly detection models and document fraud indicators.',
 'FinTech Security and Data Analytics', 16, 2, '2026-05-04', '2026-06-01', 'CLOSED'),
(10, 10, 'Digital Forensics Intern',
 'Acquire and preserve disk and memory evidence, analyse artefacts and prepare forensic examination reports.',
 'Digital Forensics', 10, 2, '2026-05-18', '2026-06-15', 'CLOSED'),
(11, 14, 'Security Operations Center (SOC) Intern',
 'Investigate security events, tune detection rules and produce daily threat intelligence briefings.',
 'SOC and Threat Hunting', 12, 3, '2026-10-12', '2027-01-15', 'OPEN'),
(12, 15, 'Web Application Pentesting Intern',
 'Test web applications and APIs against the OWASP Top 10 and deliver clear proof-of-concept reports.',
 'Application Security', 10, 2, '2026-10-19', '2027-01-08', 'OPEN'),
(13, 16, 'Incident Response Intern',
 'Support containment and eradication activities during simulated intrusions and maintain incident timelines.',
 'Incident Response', 8, 2, '2026-11-16', '2027-01-22', 'OPEN'),
(14, 11, 'IT Infrastructure and Network Security Intern',
 'Administer segmented campus networks, review firewall policies and harden Windows and Linux servers.',
 'Network Security', 12, 2, '2026-11-23', '2027-01-11', 'OPEN'),
(15, 12, 'Embedded Systems Security Intern',
 'Analyse firmware images, test debug interfaces and document secure boot recommendations for IoT devices.',
 'Embedded and IoT Security', 16, 2, '2026-11-30', '2027-02-01', 'OPEN'),
(16, 13, 'Data Privacy and Compliance Intern',
 'Map personal data flows, support GDPR-style impact assessments and draft privacy awareness material.',
 'Data Privacy and Compliance', 8, 1, '2026-12-01', '2027-01-18', 'OPEN'),
(17, 3, 'Cybersecurity Awareness Intern',
 'Design phishing simulation campaigns, prepare awareness workshops and measure employee reporting rates.',
 'Security Awareness', 6, 2, '2026-12-02', '2027-01-25', 'OPEN'),
(18, 6, 'Mobile Application Security Intern',
 'Perform static and dynamic analysis of Android and iOS applications and document API security weaknesses.',
 'Mobile Application Security', 10, 2, '2026-12-07', '2027-01-29', 'OPEN'),
(19, 1, 'NOC and DDoS Monitoring Intern',
 'Monitor backbone availability and DDoS alerts, classify attacks and coordinate mitigation with network engineers.',
 'Network Operations and Security', 8, 3, '2026-12-09', '2027-02-05', 'OPEN'),
(20, 2, 'AI for Threat Detection Intern',
 'Explore machine learning models for intrusion detection and evaluate them on labelled network traffic datasets.',
 'AI and Cybersecurity', 24, 2, '2026-12-14', '2027-02-12', 'OPEN');

-- ============================================================================
-- 5. APPLICATIONS (35 rows, unique (student_id, offer_id))
--    ACCEPTED: 18, PENDING: 5, REJECTED: 7, WITHDRAWN: 5
--    The 18 ACCEPTED pairs are exactly the pairs used by the internships below.
-- ============================================================================
INSERT INTO applications (
    application_id, student_id, offer_id, status, applied_at, cover_letter
) OVERRIDING SYSTEM VALUE VALUES
-- ACCEPTED (18)
(1,  1,  1,  'ACCEPTED',  '2026-01-20 09:15:00+01', 'Hands-on SOC experience and incident reporting are my main goals for this internship.'),
(2,  8,  1,  'ACCEPTED',  '2026-01-24 10:30:00+01', 'I am eager to apply my network monitoring labs to a large telecom environment.'),
(3,  2,  2,  'ACCEPTED',  '2026-01-28 11:00:00+01', 'Applied cryptography is my favourite topic and I would like to contribute to CERIST research.'),
(4,  9,  2,  'ACCEPTED',  '2026-02-02 14:20:00+01', 'I would like to deepen my knowledge of key exchange protocols through guided research.'),
(5,  3,  3,  'ACCEPTED',  '2026-02-10 09:40:00+01', 'Protecting industrial control systems is a key national challenge and I want to specialize in OT security.'),
(6,  10, 3,  'ACCEPTED',  '2026-02-14 16:05:00+01', 'I am motivated to learn SCADA asset discovery and segmentation in a real energy company.'),
(7,  4,  4,  'ACCEPTED',  '2026-02-16 10:10:00+01', 'I have practised web pentesting in labs and want to perform authorized tests on real systems.'),
(8,  11, 4,  'ACCEPTED',  '2026-02-20 13:45:00+01', 'I enjoy offensive security and want to improve my reporting and remediation skills.'),
(9,  5,  5,  'ACCEPTED',  '2026-03-03 09:05:00+01', 'Cloud hardening and DevSecOps are central to my career plan and this offer matches them.'),
(10, 12, 5,  'ACCEPTED',  '2026-03-07 15:30:00+01', 'I want to learn how IAM reviews and container security are managed at a telecom operator.'),
(11, 6,  6,  'ACCEPTED',  '2026-03-18 10:50:00+01', 'Secure backend development is my strongest area and I look forward to contributing to Yassir services.'),
(12, 7,  7,  'ACCEPTED',  '2026-04-01 09:25:00+01', 'I want to build practical skills in firewall administration and network traffic analysis.'),
(13, 13, 8,  'ACCEPTED',  '2026-04-10 11:15:00+01', 'Vulnerability management is a natural next step after my certification labs and I am ready to help.'),
(14, 14, 9,  'ACCEPTED',  '2026-05-10 10:40:00+01', 'I am interested in applying data analytics and machine learning to banking fraud detection.'),
(15, 15, 10, 'ACCEPTED',  '2026-05-22 13:10:00+01', 'Digital forensics is my chosen specialization and I want to handle evidence in a professional setting.'),
(16, 16, 8,  'ACCEPTED',  '2026-04-12 14:00:00+01', 'I would like to discover vulnerability assessment and contribute to Naftal remediation tracking.'),
(17, 1,  11, 'ACCEPTED',  '2026-10-20 09:30:00+01', 'IRIS Technologies is a reference in Algerian cybersecurity and I want to grow in its SOC team.'),
(18, 2,  12, 'ACCEPTED',  '2026-10-28 10:15:00+01', 'I am looking for hands-on web application testing missions with clear report writing.'),
-- PENDING (5)
(19, 17, 13, 'PENDING',   '2026-11-20 09:10:00+01', 'Incident response is the domain I want to specialize in and I am ready to learn from the team.'),
(20, 18, 14, 'PENDING',   '2026-11-27 10:35:00+01', 'I am interested in securing industrial infrastructure and improving network segmentation.'),
(21, 19, 15, 'PENDING',   '2026-12-03 14:05:00+01', 'Embedded security fascinates me and I have worked on small ARM and ESP32 projects.'),
(22, 20, 16, 'PENDING',   '2026-12-04 11:25:00+01', 'I want to combine my legal awareness with technical skills to support data protection.'),
(23, 10, 20, 'PENDING',   '2026-12-16 09:50:00+01', 'I would like to explore AI based intrusion detection after my first internship in OT security.'),
-- REJECTED (7)
(24, 4,  1,  'REJECTED',  '2026-01-30 10:00:00+01', 'I am applying to broaden my experience in security operations.'),
(25, 5,  2,  'REJECTED',  '2026-02-03 09:20:00+01', 'The cryptography research topic aligns well with my coursework.'),
(26, 6,  3,  'REJECTED',  '2026-02-18 15:10:00+01', 'I want to discover industrial security and its operational constraints.'),
(27, 7,  4,  'REJECTED',  '2026-02-23 11:30:00+01', 'I would like to develop practical penetration testing skills with Djezzy.'),
(28, 8,  5,  'REJECTED',  '2026-03-10 14:15:00+01', 'Cloud security is a priority for me and I am motivated to learn quickly.'),
(29, 9,  6,  'REJECTED',  '2026-03-25 09:45:00+01', 'I enjoy backend development and would like to contribute to secure APIs.'),
(30, 10, 7,  'REJECTED',  '2026-04-07 10:55:00+01', 'Network defence is a field I want to explore before specializing.'),
-- WITHDRAWN (5)
(31, 11, 1,  'WITHDRAWN', '2026-01-22 12:40:00+01', 'I am interested in SOC operations and available for the full internship period.'),
(32, 12, 2,  'WITHDRAWN', '2026-02-01 10:25:00+01', 'I would like to discover applied cryptography research at CERIST.'),
(33, 13, 3,  'WITHDRAWN', '2026-02-15 16:20:00+01', 'OT security is a domain I want to learn about during the summer.'),
(34, 14, 11, 'WITHDRAWN', '2026-10-25 09:15:00+01', 'I want to join a leading Algerian SOC for my end of studies internship.'),
(35, 15, 12, 'WITHDRAWN', '2026-11-02 11:50:00+01', 'Web application security is close to my heart and I am eager to learn from your testers.');

-- ============================================================================
-- 6. INTERNSHIPS (18 rows, all built from ACCEPTED applications only)
--    COMPLETED: 10, VALIDATED: 5, ACTIVE: 2, CANCELLED: 1
--    end_date is exactly start_date + duration_weeks * 7 days.
--    Students 1 and 2 each hold a past COMPLETED internship AND a current
--    ACTIVE internship on a different offer (offers 1/11 and 2/12).
--    No student appears twice with status IN ('ACTIVE', 'VALIDATED').
-- ============================================================================
INSERT INTO internships (
    internship_id, student_id, offer_id, start_date, end_date, status, supervisor_name
) OVERRIDING SYSTEM VALUE VALUES
-- Past COMPLETED internships (10)
(1,  1,  1,  '2026-03-02', '2026-05-25', 'COMPLETED', 'M. Rachid Belaid'),
(2,  8,  1,  '2026-03-02', '2026-05-25', 'COMPLETED', 'Mme Nadia Cherifi'),
(3,  2,  2,  '2026-03-09', '2026-06-29', 'COMPLETED', 'M. Samir Haddad'),
(4,  9,  2,  '2026-03-09', '2026-06-29', 'COMPLETED', 'Mme Leila Bouzidi'),
(6,  10, 3,  '2026-03-23', '2026-06-29', 'COMPLETED', 'Mme Samia Toumi'),
(8,  11, 4,  '2026-03-30', '2026-06-08', 'COMPLETED', 'Mme Kahina Brahimi'),
(10, 12, 5,  '2026-04-13', '2026-07-06', 'COMPLETED', 'Mme Farida Zidane'),
(13, 13, 8,  '2026-05-18', '2026-07-13', 'COMPLETED', 'M. Lounis Ould Ali'),
(14, 14, 9,  '2026-06-08', '2026-09-28', 'COMPLETED', 'Mme Djamila Bensaid'),
(15, 15, 10, '2026-06-22', '2026-08-31', 'COMPLETED', 'M. Mourad Saadi'),
-- Validated internships (5), each evaluated below
(5,  3,  3,  '2026-03-23', '2026-06-29', 'VALIDATED', 'M. Nabil Kaci'),
(7,  4,  4,  '2026-03-30', '2026-06-08', 'VALIDATED', 'M. Redouane Aissaoui'),
(9,  5,  5,  '2026-04-13', '2026-07-06', 'VALIDATED', 'M. Mustapha Benkhelifa'),
(11, 6,  6,  '2026-04-27', '2026-07-20', 'VALIDATED', 'M. Hocine Belhadj'),
(12, 7,  7,  '2026-05-11', '2026-07-20', 'VALIDATED', 'Mme Souad Amrani'),
-- Cancelled internship (1), not evaluated
(16, 16, 8,  '2026-05-25', '2026-07-20', 'CANCELLED', 'M. Tarek Guerroudj'),
-- Current ACTIVE internships (2)
(17, 1,  11, '2026-12-01', '2027-02-23', 'ACTIVE',    'Mme Latifa Merzouk'),
(18, 2,  12, '2026-12-07', '2027-02-15', 'ACTIVE',    'M. Djamel Boudia');

-- ============================================================================
-- 7. EVALUATIONS (15 rows, all for COMPLETED or VALIDATED internships only)
--    Every score is between 10.00 and 19.50.
-- ============================================================================
INSERT INTO evaluations (
    evaluation_id, internship_id, technical_score, soft_skills_score,
    report_score, feedback, evaluated_at
) OVERRIDING SYSTEM VALUE VALUES
(1,  1,  16.50, 15.00, 17.00, 'Strong autonomy on alert triage; reports were clear and consistently delivered on time.', '2026-05-28 10:00:00+01'),
(2,  2,  13.50, 14.50, 13.00, 'Reliable analyst; escalation notes were accurate and well structured.', '2026-05-29 11:30:00+01'),
(3,  3,  18.00, 16.00, 17.50, 'Excellent theoretical foundations and rigorous documentation of experiments.', '2026-07-02 09:30:00+01'),
(4,  4,  13.00, 14.00, 12.50, 'Good analytical effort; prototype benchmarks need clearer interpretation.', '2026-07-03 10:15:00+01'),
(5,  5,  17.50, 16.50, 17.00, 'Strong grasp of OT protocols and practical segmentation recommendations.', '2026-07-01 09:00:00+01'),
(6,  6,  14.00, 15.00, 13.50, 'Good asset inventory work; SCADA risk notes need more detail.', '2026-07-02 14:00:00+01'),
(7,  7,  16.50, 15.50, 16.00, 'Creative tester who documented reproducible proofs of concept.', '2026-06-11 10:30:00+01'),
(8,  8,  12.50, 13.50, 12.00, 'Good technical curiosity; remediation reports need more structure.', '2026-06-12 11:45:00+01'),
(9,  9,  18.00, 17.00, 18.50, 'Quick learner on cloud controls and CI/CD security automation.', '2026-07-09 09:45:00+01'),
(10, 10, 11.50, 12.50, 13.00, 'Solid IAM review; container hardening tasks were completed carefully.', '2026-07-10 13:20:00+01'),
(11, 11, 18.50, 16.50, 17.00, 'Delivered clean API code and collaborated effectively with the platform team.', '2026-07-23 10:00:00+01'),
(12, 12, 17.00, 16.00, 16.50, 'Good firewall and IDS configuration skills; traffic analysis can be deeper.', '2026-07-24 11:00:00+01'),
(13, 13, 14.50, 15.00, 15.50, 'Methodical vulnerability validation and useful remediation tracking.', '2026-07-16 09:30:00+01'),
(14, 14, 15.50, 15.00, 14.50, 'Very good data analysis; model evaluation would benefit from more business context.', '2026-10-01 10:30:00+01'),
(15, 15, 16.50, 17.00, 16.00, 'Careful evidence handling and well organized forensic reports.', '2026-09-03 09:15:00+01');

-- ============================================================================
-- 8. SEQUENCE SYNCHRONISATION
--    The next generated primary key will be MAX(id) + 1 for every table.
-- ============================================================================
SELECT setval(pg_get_serial_sequence('users', 'user_id'),         (SELECT MAX(user_id)        FROM users),        true);
SELECT setval(pg_get_serial_sequence('companies', 'company_id'),   (SELECT MAX(company_id)     FROM companies),    true);
SELECT setval(pg_get_serial_sequence('students', 'student_id'),   (SELECT MAX(student_id)     FROM students),     true);
SELECT setval(pg_get_serial_sequence('offers', 'offer_id'),       (SELECT MAX(offer_id)       FROM offers),       true);
SELECT setval(pg_get_serial_sequence('applications', 'application_id'), (SELECT MAX(application_id) FROM applications), true);
SELECT setval(pg_get_serial_sequence('internships', 'internship_id'),   (SELECT MAX(internship_id)  FROM internships),  true);
SELECT setval(pg_get_serial_sequence('evaluations', 'evaluation_id'),   (SELECT MAX(evaluation_id)  FROM evaluations),  true);

COMMIT;
