import customtkinter as ctk
from PIL import Image

from app.config import BASE_DIR, COLORS

PURPLE_HOVER = "#7c3aed"
LOGO_PATH = BASE_DIR / "assets" / "images" / "logo Gold NSCS Cybersecurity Medallion.png"
_logo_cache = {}


def logo_image(size=32):
    """Return a cached CTkImage of the NSCS logo from assets/images."""
    if size not in _logo_cache:
        image = Image.open(LOGO_PATH).convert("RGBA")
        _logo_cache[size] = ctk.CTkImage(light_image=image, dark_image=image, size=(size, size))
    return _logo_cache[size]

ENTRY_STYLE = dict(
    height=36,
    corner_radius=8,
    border_width=1,
    fg_color=COLORS["surface2"],
    border_color=COLORS["border"],
    text_color=COLORS["text"],
    placeholder_text_color=COLORS["text_muted"],
)

PRIMARY_BUTTON_STYLE = dict(
    height=36,
    corner_radius=8,
    fg_color=COLORS["purple"],
    hover_color=PURPLE_HOVER,
    text_color="#ffffff",
)

SECONDARY_BUTTON_STYLE = dict(
    height=36,
    corner_radius=8,
    fg_color=COLORS["surface2"],
    hover_color=COLORS["border"],
    text_color=COLORS["text"],
    border_width=1,
    border_color=COLORS["border"],
)


def apply_theme():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
