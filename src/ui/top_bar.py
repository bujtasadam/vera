import tkinter as tk
from tkinter import ttk
from typing import Callable

from ..i18n import I18n

class TopBar(ttk.Frame):
    def __init__(
        self,
        parent: tk.Misc,
        on_select: Callable[[], None],
        on_new: Callable[[], None],
        on_reload: Callable[[], None],
        on_toggle_theme: Callable[[], None],
        on_toggle_lang: Callable[[], None],
    ):
        super().__init__(parent, padding=(12, 10))
        self.on_select = on_select

        self.lbl_proj = ttk.Label(self, style="Bold.TLabel")
        self.lbl_proj.pack(side=tk.LEFT)

        self.project_var = tk.StringVar()
        self.combo = ttk.Combobox(self, textvariable=self.project_var, state="readonly", width=22)
        self.combo.pack(side=tk.LEFT, padx=8)
        self.combo.bind("<<ComboboxSelected>>", lambda _e: self.on_select())

        self.btn_new = ttk.Button(self, command=on_new)
        self.btn_new.pack(side=tk.LEFT, padx=4)

        self.btn_reload = ttk.Button(self, command=on_reload)
        self.btn_reload.pack(side=tk.LEFT, padx=4)

        self.btn_lang = ttk.Button(self, width=4, command=on_toggle_lang)
        self.btn_lang.pack(side=tk.RIGHT, padx=(4, 0))

        self.btn_theme = ttk.Button(self, width=4, command=on_toggle_theme)
        self.btn_theme.pack(side=tk.RIGHT)

    def apply_texts(self, i18n: I18n, is_dark: bool) -> None:
        self.lbl_proj.config(text=i18n.t("lbl_project"))
        self.btn_new.config(text=i18n.t("btn_new_project"))
        self.btn_reload.config(text=i18n.t("btn_reload"))
        self.btn_lang.config(text=i18n.t("lang_btn"))
        self.btn_theme.config(text="☀" if is_dark else "🌙")

    def set_projects(self, names: list[str]) -> None:
        self.combo["values"] = names
        if names and self.project_var.get() not in names:
            self.combo.current(0)

    def selected_project(self) -> str:
        return self.project_var.get()

    def select_project(self, name: str) -> None:
        self.project_var.set(name)

