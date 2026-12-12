from pathlib import Path
import tkinter as tk
from tkinter import ttk

from .theme_validator import ThemeValidationResult, ThemeValidator

class ThemeLoader:
    THEMES_DIR = Path(__file__).resolve().parents[2] / "themes"

    def __init__(self, root: tk.Tk, default_theme: str = "vera_light"):
        self.root = root
        self.style = ttk.Style(root)
        self._system_default = self.style.theme_use()
        self._loaded: set[str] = set()
        self.results: list[ThemeValidationResult] = []
        self.current: str = self._system_default

        self.rescan()
        self.apply(default_theme)

    def rescan(self) -> list[ThemeValidationResult]:
        self.results = ThemeValidator.scan_directory(self.THEMES_DIR)
        return self.results

    def valid_themes(self) -> list[str]:
        return [r.name for r in self.results if r.valid]

    def is_simple_pair(self) -> bool:
        """True, ha pontosan 2 érvényes téma van és nincs egyetlen hibás fájl sem."""
        return len(self.results) == 2 and len(self.valid_themes()) == 2

    def _fallback_to_system(self) -> str:
        fallback = "clam" if "clam" in self.style.theme_names() else self._system_default
        self.style.theme_use(fallback)
        bg = self.style.lookup("TFrame", "background")
        if bg:
            self.root.configure(bg=bg)
        self.current = fallback
        return self.current

    def apply(self, theme_name: str) -> str:
        self.rescan()
        match = next((r for r in self.results if r.name == theme_name and r.valid), None)

        if not match:
            valid_names = self.valid_themes()
            if valid_names:
                match = next(r for r in self.results if r.name == valid_names[0])
            else:
                return self._fallback_to_system()

        try:
            if match.name not in self._loaded:
                self.root.tk.call("source", str(match.path))
                self._loaded.add(match.name)
            else:
                for line in match.path.read_text(encoding="utf-8").splitlines():
                    if line.startswith("set ::vera_text_colors"):
                        self.root.tk.eval(line)
            self.style.theme_use(match.name)
            bg = self.style.lookup("TFrame", "background")
            if bg:
                self.root.configure(bg=bg)
            self.current = match.name
            return self.current
        except tk.TclError:
            return self._fallback_to_system()

    def text_colors(self) -> dict[str, str]:
        defaults = {
            "log_bg": "#18181c",
            "log_fg": "#e6edf3",
            "log_themed_bg": "#ffffff",
            "log_themed_fg": "#1f2328",
            "notes_bg": "#ffffff",
            "notes_fg": "#1f2328",
            "notes_insert": "#1f2328",
        }
        if self.current not in self.valid_themes():
            return defaults
        for key in defaults:
            try:
                defaults[key] = self.root.tk.getvar(f"::vera_text_colors({key})")
            except tk.TclError:
                pass
        return defaults

    def menu_colors(self) -> dict[str, str]:
        bg = self.style.lookup("TFrame", "background") or "#f6f8fa"
        fg = self.style.lookup("TLabel", "foreground") or "#1f2328"
        active_bg = self.style.lookup("TButton", "background", ("active",)) or "#dce2e8"
        return {
            "bg": bg,
            "fg": fg,
            "activebackground": active_bg,
            "activeforeground": fg,
        }

