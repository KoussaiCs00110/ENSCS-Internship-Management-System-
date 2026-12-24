"""Sample rows matching the SVG mock-up (reference data for manual UI checks)."""

DEMO_ADMIN = {"admin_id": 0, "email": "admin@nscs.dz", "full_name": "Admin"}

DEMO_STATS = {
    "students": 1248,
    "companies": 186,
    "active_offers": 73,
    "pending_applications": 214,
    "ongoing_internships": 318,
    "closing_soon": 12,
}

DEMO_RECENT_APPLICATIONS = [
    {"student": "Amira Haddad", "offer": "Backend Intern", "company": "SonatechIT",
     "applied_date": "2026-12-18", "status": "PENDING"},
    {"student": "Yacine Belkacem", "offer": "SOC Analyst Intern", "company": "CyberAlg Security",
     "applied_date": "2026-12-17", "status": "ACCEPTED"},
    {"student": "Lina Ferhat", "offer": "Data Analyst Intern", "company": "Djezzy Digital",
     "applied_date": "2026-12-16", "status": "INTERVIEW"},
    {"student": "Omar Cherif", "offer": "Network Intern", "company": "Algérie Télécom",
     "applied_date": "2026-12-15", "status": "REJECTED"},
    {"student": "Nour Boudiaf", "offer": "Pentest Intern", "company": "CyberAlg Security",
     "applied_date": "2026-12-14", "status": "PENDING"},
]
