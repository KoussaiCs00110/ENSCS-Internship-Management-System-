from integration import database_adapter as db
from utils.helpers import clean


def list_companies(search=""):
    like = f"%{search}%"
    return db.fetch_all(
        """SELECT * FROM companies
           WHERE name ILIKE %s
              OR COALESCE(sector, '') ILIKE %s
              OR COALESCE(email, '') ILIKE %s
              OR COALESCE(address, '') ILIKE %s
           ORDER BY company_id""",
        (like, like, like, like),
    )


def create_company(name, sector, phone, email, address):
    return db.execute_returning(
        """INSERT INTO companies (name, sector, phone, email, address)
           VALUES (%s, %s, %s, %s, %s)
           RETURNING *""",
        (name, clean(sector), clean(phone), clean(email), clean(address)),
    )


def update_company(company_id, name, sector, phone, email, address):
    return db.execute_returning(
        """UPDATE companies
           SET name = %s, sector = %s, phone = %s, email = %s, address = %s
           WHERE company_id = %s
           RETURNING *""",
        (name, clean(sector), clean(phone), clean(email), clean(address), company_id),
    )


def delete_company(company_id):
    return db.execute("DELETE FROM companies WHERE company_id = %s", (company_id,))
