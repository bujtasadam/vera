import tkinter as tk
from tkinter import ttk
from typing import Callable

from ..i18n import I18n

class LogPanel(ttk.Frame):
    def __init__(self, parent: tk.Misc, on_push: Callable[[], None], on_pull: Callable[[], None]):
        super().__init__(parent)

        act = ttk.Frame(self, padding=(12, 6))
        act.pack(fill=tk.X)

        self.btn_push = ttk.Button(act, style="Push.TButton", command=on_push)
        self.btn_push.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        self.btn_pull = ttk.Button(act, style="Pull.TButton", command=on_pull)
        self.btn_pull.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))

        self.log_frame = ttk.LabelFrame(self, padding=(8, 6))
        self.log_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=4)

        self.log_text = tk.Text(self.log_frame, height=10, state=tk.DISABLED, font=("Monospace", 9), relief=tk.FLAT)
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def apply_texts(self, i18n: I18n) -> None:
        self.btn_push.config(text=i18n.t("btn_push"))
        self.btn_pull.config(text=i18n.t("btn_pull"))
        self.log_frame.config(text=i18n.t("frame_log"))

    def apply_theme_colors(self, colors: dict[str, str]) -> None:
        self.log_text.config(bg=colors["log_bg"], fg=colors["log_fg"])

    def append(self, msg: str) -> None:
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

