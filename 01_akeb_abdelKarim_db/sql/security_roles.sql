-- ============================================================================
-- ENSCS Internship Management System — RBAC Roles (Least Privilege)
-- PostgreSQL 14+
-- Run while connected to the enscs_internships database, after schema.sql.
--
-- Roles:
--   internship_admin    — used by the desktop application (full DML on tables)
--   internship_readonly — read-only reporting/audit role (SELECT only, no admin credentials)
--
-- NOTE: PostgreSQL roles are cluster-wide. Replace the demo passwords below
-- with real ones for deployment and keep contract_a.md in sync.
-- ============================================================================

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'internship_admin') THEN
        CREATE ROLE internship_admin LOGIN PASSWORD 'Admin@123'
            NOSUPERUSER NOCREATEDB NOCREATEROLE;
    ELSE
        ALTER ROLE internship_admin WITH LOGIN PASSWORD 'Admin@123'
            NOSUPERUSER NOCREATEDB NOCREATEROLE;
    END IF;

    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'internship_readonly') THEN
        CREATE ROLE internship_readonly LOGIN PASSWORD 'ReadOnly@123'
            NOSUPERUSER NOCREATEDB NOCREATEROLE;
    ELSE
        ALTER ROLE internship_readonly WITH LOGIN PASSWORD 'ReadOnly@123'
            NOSUPERUSER NOCREATEDB NOCREATEROLE;
    END IF;
END
$$;

-- Database access: no PUBLIC access
REVOKE ALL ON DATABASE enscs_internships FROM PUBLIC;
GRANT CONNECT ON DATABASE enscs_internships TO internship_admin, internship_readonly;

-- Schema access: usage only (no CREATE for PUBLIC)
REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO internship_admin, internship_readonly;

-- Start from a clean slate on existing objects
REVOKE ALL ON ALL TABLES    IN SCHEMA public FROM PUBLIC;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM PUBLIC;
REVOKE ALL ON ALL TABLES    IN SCHEMA public FROM internship_admin, internship_readonly;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM internship_admin, internship_readonly;

-- internship_admin: full DML on all seven tables + view + identity sequences
GRANT SELECT, INSERT, UPDATE, DELETE ON
    admins,
    students,
    companies,
    offers,
    applications,
    internships,
    evaluations
TO internship_admin;

GRANT SELECT ON v_internship_evaluations TO internship_admin;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO internship_admin;

-- internship_readonly: reporting/audit access only — SELECT on domain tables
-- and the view; no access to admins (credentials), no INSERT/UPDATE/DELETE.
GRANT SELECT ON
    students,
    companies,
    offers,
    applications,
    internships,
    evaluations
TO internship_readonly;

GRANT SELECT ON v_internship_evaluations TO internship_readonly;
