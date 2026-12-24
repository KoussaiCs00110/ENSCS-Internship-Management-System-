import customtkinter as ctk

from ui.styles import fonts, theme


class SearchBar(ctk.CTkEntry):
    """Topbar search input with a small debounce."""

    def __init__(self, parent, on_change, width=220):
        super().__init__(
            parent, width=width, placeholder_text="Search…",
            font=fonts.font(12), **theme.ENTRY_STYLE,
        )
        self.configure(height=34)
        self._on_change = on_change
        self._job = None
        self.bind("<KeyRelease>", self._changed)

    def _changed(self, _event=None):
        if self._job:
            self.after_cancel(self._job)
        self._job = self.after(200, self._fire)

    def _fire(self):
        self._job = None
        self._on_change(self.get().strip())

    def clear(self):
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        # get() returns "" while the placeholder is showing, so this also
        # avoids deleting the placeholder text itself.
        if self.get():
            self.delete(0, "end")
