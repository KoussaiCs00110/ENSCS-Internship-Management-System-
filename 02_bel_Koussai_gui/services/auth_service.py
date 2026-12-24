import bcrypt

from integration import database_adapter as db


def authenticate(email, password):
    """Return the admin row (without password hash) if credentials are valid."""
    row = db.fetch_one(
        "SELECT admin_id, email, password_hash, full_name FROM admins "
        "WHERE lower(email) = lower(%s)",
        (email.strip(),),
    )
    if not row:
        return None
    try:
        valid = bcrypt.checkpw(password.encode("utf-8"), row["password_hash"].encode("utf-8"))
    except ValueError:
        valid = False
    if not valid:
        return None
    return {"admin_id": row["admin_id"], "email": row["email"], "full_name": row["full_name"]}
