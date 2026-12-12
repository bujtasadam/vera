import tkinter as tk
from tkinter import ttk
from typing import Callable

from ..i18n import I18n
from .theme_validator import ThemeValidationResult

class TopBar(ttk.Frame):
    def __init__(
        self,
        parent: tk.Misc,
        on_select: Callable[[], None],
        on_new: Callable[[], None],
        on_reload: Callable[[], None],
        on_select_theme: Callable[[str], None],
        on_recheck_themes: Callable[[], list[ThemeValidationResult]],
        on_toggle_lang: Callable[[], None],
    ):
        super().__init__(parent, padding=(12, 10))
        self.on_select = on_select
        self.on_select_theme = on_select_theme
        self.on_recheck_themes = on_recheck_themes
        self._menu_errors: dict[int, str] = {}
        self._tooltip: tk.Toplevel | None = None
        self._last_results: list[ThemeValidationResult] = []
        self._current_theme: str = "vera_light"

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

        self.btn_theme = ttk.Button(self, command=self._on_theme_btn_click)
        self.btn_theme.pack(side=tk.RIGHT)

        self.theme_menu = tk.Menu(self, tearoff=0)
        self.theme_menu.bind("<<MenuSelect>>", self._on_menu_hover)
        self.theme_menu.bind("<Unmap>", lambda _e: self._hide_tooltip())

    def _is_simple_mode(self) -> bool:
        valid = [r for r in self._last_results if r.valid]
        return len(self._last_results) == 2 and len(valid) == 2

    def apply_texts(
        self,
        i18n: I18n,
        current_theme: str,
        results: list[ThemeValidationResult],
        menu_colors: dict[str, str],
    ) -> None:
        self._i18n = i18n
        self._current_theme = current_theme
        self._last_results = results

        self.lbl_proj.config(text=i18n.t("lbl_project"))
        self.btn_new.config(text=i18n.t("btn_new_project"))
        self.btn_reload.config(text=i18n.t("btn_reload"))
        self.btn_lang.config(text=i18n.t("lang_btn"))

        self.theme_menu.config(
            bg=menu_colors["bg"],
            fg=menu_colors["fg"],
            activebackground=menu_colors["activebackground"],
            activeforeground=menu_colors["activeforeground"],
        )

        if self._is_simple_mode():
            is_dark = "dark" in current_theme.lower()
            self.btn_theme.config(text="☀" if is_dark else "🌙", width=4)
        else:
            self.btn_theme.config(text=i18n.t("btn_themes"), width=0)

    def _on_theme_btn_click(self) -> None:
        self._last_results = self.on_recheck_themes()
        if self._is_simple_mode():
            valid_names = [r.name for r in self._last_results if r.valid]
            next_theme = valid_names[1] if valid_names[0] == self._current_theme else valid_names[0]
            self.on_select_theme(next_theme)
        else:
            self._open_theme_menu()

    def _open_theme_menu(self) -> None:
        self._hide_tooltip()
        results = self.on_recheck_themes()
        self._last_results = results
        self.theme_menu.delete(0, tk.END)
        self._menu_errors.clear()

        t = self._i18n.t
        if not results:
            self.theme_menu.add_command(label=t("theme_none_found"), state=tk.DISABLED)
        else:
            for idx, res in enumerate(results):
                if res.valid:
                    prefix = "✓ " if res.name == self._current_theme else "   "
                    self.theme_menu.add_command(
                        label=f"{prefix}{res.name}",
                        foreground="#2ea043",
                        activeforeground="#3fb950",
                        command=lambda n=res.name: self.on_select_theme(n),
                    )
                else:
                    self.theme_menu.add_command(
                        label=f"✗  {res.name}",
                        foreground="#f85149",
                        disabledforeground="#f85149",
                        state=tk.DISABLED,
                    )
                    self._menu_errors[idx] = res.error

        self.theme_menu.add_separator()
        self.theme_menu.add_command(label=t("theme_recheck"), command=self._open_theme_menu)

        x = self.btn_theme.winfo_rootx()
        y = self.btn_theme.winfo_rooty() + self.btn_theme.winfo_height()
        self.theme_menu.tk_popup(x, y)

    def _on_menu_hover(self, _event) -> None:
        idx = self.theme_menu.index("active")
        if idx is not None and idx in self._menu_errors:
            self._show_tooltip(self._menu_errors[idx])
        else:
            self._hide_tooltip()

    def _show_tooltip(self, text: str) -> None:
        self._hide_tooltip()
        x = self.winfo_pointerx() + 14
        y = self.winfo_pointery() + 10
        tip = tk.Toplevel(self)
        tip.wm_overrideredirect(True)
        tip.wm_geometry(f"+{x}+{y}")
        lbl = tk.Label(
            tip,
            text=text,
            bg="#24292f",
            fg="#ffffff",
            padx=8,
            pady=4,
            font=("Sans", 8),
            relief=tk.SOLID,
            borderwidth=1,
        )
        lbl.pack()
        self._tooltip = tip

    def _hide_tooltip(self) -> None:
        if self._tooltip is not None:
            self._tooltip.destroy()
            self._tooltip = None

    def set_projects(self, names: list[str]) -> None:
        self.combo["values"] = names
        if names and self.project_var.get() not in names:
            self.combo.current(0)

    def selected_project(self) -> str:
        return self.project_var.get()

    def select_project(self, name: str) -> None:
        self.project_var.set(name)

