import tkinter as tk
from tkinter import ttk

from ..i18n import I18n

class ReleaseNotesPanel(ttk.LabelFrame):
    def __init__(self, parent: tk.Misc):
        super().__init__(parent, padding=(10, 8))

        ver_row = ttk.Frame(self)
        ver_row.pack(fill=tk.X, pady=(0, 4))

        self.lbl_new_ver = ttk.Label(ver_row, style="Bold.TLabel")
        self.lbl_new_ver.pack(side=tk.LEFT)

        self.new_ver_var = tk.StringVar()
        self.entry_new_ver = ttk.Entry(ver_row, textvariable=self.new_ver_var, width=16)
        self.entry_new_ver.pack(side=tk.LEFT, padx=8)

        self.lbl_notes_hint = ttk.Label(ver_row, style="Muted.TLabel")
        self.lbl_notes_hint.pack(side=tk.LEFT)

        self.notes_text = tk.Text(self, height=4, font=("Monospace", 9), relief=tk.SOLID, borderwidth=1)
        self.notes_text.pack(fill=tk.X)
        self.pre_push_var = tk.BooleanVar(value=False)
        self.chk_pre_push = ttk.Checkbutton(self, variable=self.pre_push_var)
        self.chk_pre_push.pack(anchor=tk.W, pady=(4, 0))

    def apply_texts(self, i18n: I18n) -> None:
        self.config(text=i18n.t("frame_new_release"))
        self.lbl_new_ver.config(text=i18n.t("lbl_new_ver"))
        self.lbl_notes_hint.config(text=i18n.t("lbl_notes_hint"))
        self.chk_pre_push.config(text=i18n.t("chk_pre_push_checks"))

    def apply_theme_colors(self, colors: dict[str, str]) -> None:
        self.notes_text.config(
            bg=colors["notes_bg"],
            fg=colors["notes_fg"],
            insertbackground=colors["notes_insert"],
        )

    def get_input(self) -> tuple[str | None, str | None]:
        ver = self.new_ver_var.get().strip() or None
        notes = self.notes_text.get("1.0", tk.END).strip() or None
        return ver, notes

    def clear(self) -> None:
        self.new_ver_var.set("")
        self.notes_text.delete("1.0", tk.END)

