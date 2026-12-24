import customtkinter as ctk

from app.config import COLORS
from ui.styles import fonts, theme


def label(parent, text):
    return ctk.CTkLabel(
        parent, text=text, height=18, font=fonts.font(12, "bold"),
        text_color=COLORS["text_muted"], anchor="w",
    )


def entry(parent, placeholder="", initial=""):
    widget = ctk.CTkEntry(parent, placeholder_text=placeholder, font=fonts.font(13), **theme.ENTRY_STYLE)
    if initial not in (None, ""):
        widget.insert(0, str(initial))
    return widget


def textbox(parent, initial="", height=84):
    widget = ctk.CTkTextbox(
        parent, height=height, corner_radius=8, border_width=1,
        fg_color=COLORS["surface2"], border_color=COLORS["border"],
        text_color=COLORS["text"], font=fonts.font(13),
    )
    if initial not in (None, ""):
        widget.insert("1.0", str(initial))
    return widget


def combo(parent, values, initial=None):
    values = [str(value) for value in (values or [""])]
    widget = ctk.CTkComboBox(
        parent, values=values, font=fonts.font(13), dropdown_font=fonts.font(13),
        height=36, corner_radius=8, border_width=1,
        fg_color=COLORS["surface2"], border_color=COLORS["border"],
        button_color=COLORS["purple"], button_hover_color=theme.PURPLE_HOVER,
        dropdown_fg_color=COLORS["surface2"], dropdown_hover_color=COLORS["border"],
        dropdown_text_color=COLORS["text"], text_color=COLORS["text"],
    )
    if initial is not None and str(initial) in values:
        widget.set(str(initial))
    else:
        widget.set(values[0])
    return widget
