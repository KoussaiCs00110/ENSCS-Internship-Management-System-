import os
from pathlib import Path

from dotenv import load_dotenv

APP_DIR = Path(__file__).resolve().parent      # .../02_bel_Koussai_gui/app
BASE_DIR = APP_DIR.parent                      # .../02_bel_Koussai_gui

load_dotenv(BASE_DIR / ".env")

APP_NAME = "InternHub — ENSCS Internship Management System"
WINDOW_WIDTH = 1440
WINDOW_HEIGHT = 900
GEOMETRY = "1440x900"

# PostgreSQL connection (matches 01_akeb_abdelKarim_db/contract_a.md).
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "55432"))
DB_NAME = os.getenv("DB_NAME", "enscs_internships")
DB_USER = os.getenv("DB_USER", "internship_admin")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Admin@123")

COLORS = {
    "background": "#0d0a16",
    "surface": "#17121f",
    "surface2": "#1f1830",
    "border": "#2c2440",
    "purple": "#8b5cf6",
    "purple_light": "#a78bfa",
    "purple_dim": "#5b4b8a",
    "text": "#ece8f6",
    "text_muted": "#9b92b8",
    "success": "#34d399",
    "warning": "#fbbf24",
    "danger": "#f87171",
}


def queries_path():
    """Resolve queries.sql in both the monorepo and final ZIP layouts.

    Order from note.md:
      1. ../sql/queries.sql                                  (final ZIP)
      2. ../../03_kred_abdeRrahim_data_report/sql/queries.sql (monorepo)
    Paths are relative to this file (02_bel_Koussai_gui/app/config.py).
    """
    candidates = [
        (APP_DIR / "../sql/queries.sql").resolve(),
        (APP_DIR / "../../03_kred_abdeRrahim_data_report/sql/queries.sql").resolve(),
    ]
    for path in candidates:
        if path.is_file():
            return path
    return candidates[0]


def load_queries_text():
    """Read queries.sql if present, otherwise return an empty string."""
    try:
        return queries_path().read_text(encoding="utf-8")
    except OSError:
        return ""
