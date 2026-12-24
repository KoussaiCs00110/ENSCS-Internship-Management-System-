from app.config import COLORS


def blend(color, background, alpha):
    """Mix `color` over `background` with the given alpha (0..1)."""
    color = color.lstrip("#")
    background = background.lstrip("#")
    r1, g1, b1 = (int(color[i:i + 2], 16) for i in (0, 2, 4))
    r2, g2, b2 = (int(background[i:i + 2], 16) for i in (0, 2, 4))
    r = round(r1 * alpha + r2 * (1 - alpha))
    g = round(g1 * alpha + g2 * (1 - alpha))
    b = round(b1 * alpha + b2 * (1 - alpha))
    return f"#{r:02x}{g:02x}{b:02x}"


STATUS_COLORS = {
    "PENDING": COLORS["warning"],
    "ACCEPTED": COLORS["success"],
    "REJECTED": COLORS["danger"],
    "WITHDRAWN": COLORS["text_muted"],
    "INTERVIEW": COLORS["purple_light"],
    "OPEN": COLORS["success"],
    "CLOSED": COLORS["text_muted"],
    "ACTIVE": COLORS["purple_light"],
    "VALIDATED": COLORS["success"],
    "COMPLETED": COLORS["purple_light"],
    "CANCELLED": COLORS["danger"],
}

STATUS_BG = {key: blend(color, COLORS["surface"], 0.15) for key, color in STATUS_COLORS.items()}


def badge_style(status):
    """Return (text_color, background_color) for a status value."""
    key = str(status or "").upper()
    return (
        STATUS_COLORS.get(key, COLORS["text_muted"]),
        STATUS_BG.get(key, COLORS["surface2"]),
    )
