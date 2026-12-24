from integration import database_adapter as db
from utils.helpers import clean

BASE_SELECT = """
SELECT o.*, c.name AS company_name,
       o.capacity - (
           SELECT COUNT(*) FROM applications a
           WHERE a.offer_id = o.offer_id AND a.status = 'ACCEPTED'
       ) AS remaining_places
FROM offers o
JOIN companies c ON c.company_id = o.company_id
"""


def list_offers(search=""):
    like = f"%{search}%"
    return db.fetch_all(
        BASE_SELECT
        + """WHERE o.title ILIKE %s
                OR c.name ILIKE %s
                OR COALESCE(o.location, '') ILIKE %s
                OR o.status ILIKE %s
             ORDER BY o.offer_id DESC""",
        (like, like, like, like),
    )


def list_open_offers():
    return db.fetch_all(
        BASE_SELECT + "WHERE o.status = 'OPEN' ORDER BY o.title"
    )


def create_offer(company_id, title, description, location, start_date, end_date, capacity, status):
    return db.execute_returning(
        """INSERT INTO offers
               (company_id, title, description, location, start_date, end_date, capacity, status)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
           RETURNING *""",
        (company_id, title, clean(description), clean(location),
         start_date, end_date, capacity, status),
    )


def update_offer(offer_id, company_id, title, description, location,
                 start_date, end_date, capacity, status):
    return db.execute_returning(
        """UPDATE offers
           SET company_id = %s, title = %s, description = %s, location = %s,
               start_date = %s, end_date = %s, capacity = %s, status = %s
           WHERE offer_id = %s
           RETURNING *""",
        (company_id, title, clean(description), clean(location),
         start_date, end_date, capacity, status, offer_id),
    )


def delete_offer(offer_id):
    return db.execute("DELETE FROM offers WHERE offer_id = %s", (offer_id,))
