"""Small PostgreSQL adapter used by all services.

Every call opens a short-lived connection as internship_admin and turns
psycopg2 errors (trigger RAISE EXCEPTION, UniqueViolation, FK/CHECK errors)
into a clean DatabaseError message that the UI shows in a popup.
"""
from contextlib import contextmanager

import psycopg2
from psycopg2.extras import RealDictCursor

from app import config


class DatabaseError(Exception):
    """User-friendly database error."""


CONSTRAINT_MESSAGES = {
    "uq_one_active_internship_per_student": "This student already has an active or validated internship.",
    "applications_pkey": "This student has already applied to this offer.",
    "admins_email_key": "An admin with this email already exists.",
    "students_email_key": "A student with this email already exists.",
    "companies_name_key": "A company with this name already exists.",
    "chk_students_email": "Please enter a valid student email address.",
    "chk_students_year": "Year must be between 1 and 5.",
    "chk_companies_email": "Please enter a valid company email address.",
    "chk_offers_dates": "End date must be after start date.",
    "chk_offers_capacity": "Capacity must be greater than 0.",
    "chk_internships_dates": "End date must be after start date.",
    "chk_evaluations_score": "Score must be between 0 and 20.",
    "fk_offers_company": "This company still has offers and cannot be deleted.",
    "fk_applications_student": "This student has applications and cannot be deleted.",
    "fk_applications_offer": "This offer has applications and cannot be deleted.",
    "fk_internships_application": "This application is linked to an internship and cannot be removed.",
    "fk_evaluations_internship": "This internship still has an evaluation.",
}


def _friendly(err):
    diag = getattr(err, "diag", None)
    constraint = getattr(diag, "constraint_name", None) if diag else None
    if constraint in CONSTRAINT_MESSAGES:
        return CONSTRAINT_MESSAGES[constraint]
    message = getattr(diag, "message_primary", None) if diag else None
    if message:
        return message
    return str(err).strip()


def _connect():
    try:
        return psycopg2.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            dbname=config.DB_NAME,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            connect_timeout=3,
        )
    except psycopg2.Error as err:
        raise DatabaseError(
            "Cannot connect to PostgreSQL "
            f"({config.DB_USER}@{config.DB_HOST}:{config.DB_PORT}/{config.DB_NAME}).\n"
            + _friendly(err)
        ) from err


@contextmanager
def _cursor(dict_rows=False, commit=False):
    conn = _connect()
    cur = None
    try:
        cur = conn.cursor(cursor_factory=RealDictCursor) if dict_rows else conn.cursor()
        yield cur
        if commit:
            conn.commit()
    except psycopg2.Error as err:
        conn.rollback()
        raise DatabaseError(_friendly(err)) from err
    finally:
        if cur is not None:
            cur.close()
        conn.close()


def fetch_all(sql, params=None):
    with _cursor(dict_rows=True) as cur:
        cur.execute(sql, params)
        return [dict(row) for row in cur.fetchall()]


def fetch_one(sql, params=None):
    with _cursor(dict_rows=True) as cur:
        cur.execute(sql, params)
        row = cur.fetchone()
        return dict(row) if row else None


def execute(sql, params=None):
    with _cursor(commit=True) as cur:
        cur.execute(sql, params)
        return cur.rowcount


def execute_returning(sql, params=None):
    with _cursor(dict_rows=True, commit=True) as cur:
        cur.execute(sql, params)
        row = cur.fetchone()
        return dict(row) if row else None
