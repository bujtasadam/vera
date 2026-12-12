from pathlib import Path
import tkinter as tk
from tkinter import ttk

class ThemeLoader:
    THEMES_DIR = Path(__file__).resolve().parents[2] / "themes"
    AVAILABLE = ("vera_light", "vera_dark")

    def __init__(self, root: tk.Tk, default_theme: str = "vera_light"):
        self.root = root
        self.style = ttk.Style(root)
        self._loaded: set[str] = set()
        self.current = default_theme if default_theme in self.AVAILABLE else self.AVAILABLE[0]
        self.apply(self.current)

    def apply(self, theme_name: str) -> str:
        tcl_file = self.THEMES_DIR / f"{theme_name}.tcl"
        if tcl_file.exists():
            if theme_name not in self._loaded:
                self.root.tk.call("source", str(tcl_file))
                self._loaded.add(theme_name)
            else:
                # Frissíti a ::vera_text_colors változókat újratöltés nélkül is
                for line in tcl_file.read_text(encoding="utf-8").splitlines():
                    if line.startswith("set ::vera_text_colors"):
                        self.root.tk.eval(line)
            self.style.theme_use(theme_name)
            bg = self.style.lookup("TFrame", "background")
            if bg:
                self.root.configure(bg=bg)
            self.current = theme_name
        return self.current

    def toggle(self) -> str:
        idx = (self.AVAILABLE.index(self.current) + 1) % len(self.AVAILABLE)
        return self.apply(self.AVAILABLE[idx])

    def text_colors(self) -> dict[str, str]:
        defaults = {
            "log_bg": "#18181c",
            "log_fg": "#e6edf3",
            "notes_bg": "#ffffff",
            "notes_fg": "#1f2328",
            "notes_insert": "#1f2328",
        }
        for key in defaults:
            try:
                defaults[key] = self.root.tk.getvar(f"::vera_text_colors({key})")
            except tk.TclError:
                pass
        return defaults

