import customtkinter as ctk

_family = "Arial"
_detected = False


def family():
    """Prefer Inter (from the mock-up), falling back to a safe sans-serif."""
    global _family, _detected
    if not _detected:
        _detected = True
        try:
            from tkinter import font as tkfont
            available = set(tkfont.families())
            for name in ("Inter", "Arial", "Helvetica", "DejaVu Sans"):
                if name in available:
                    _family = name
                    break
        except Exception:
            pass
    return _family


def font(size=13, weight="normal"):
    return ctk.CTkFont(family=family(), size=size, weight=weight)
