import tkinter as tk
from tkinter import ttk
from typing import Callable

from ..i18n import I18n

class LogPanel(ttk.Frame):
    def __init__(
        self,
        parent: tk.Misc,
        on_push: Callable[[], None],
        on_pull: Callable[[], None],
        on_toggle_classic: Callable[[bool], None] | None = None,
        initial_classic: bool = True,
    ):
        super().__init__(parent)
        self.on_toggle_classic = on_toggle_classic
        self._classic_mode = initial_classic
        self._last_colors: dict[str, str] = {}
        self._i18n: I18n | None = None

        act = ttk.Frame(self, padding=(12, 6))
        act.pack(fill=tk.X)

        self.btn_push = ttk.Button(act, style="Push.TButton", command=on_push)
        self.btn_push.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        self.btn_pull = ttk.Button(act, style="Pull.TButton", command=on_pull)
        self.btn_pull.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))

        # Egyedi fejléc a LabelFrame bal felső sarkába: cím + Classic kapcsoló
        header = ttk.Frame(self)
        self.lbl_title = ttk.Label(header, style="Bold.TLabel")
        self.lbl_title.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_classic = ttk.Button(header, style="Muted.TButton", command=self._toggle_classic)
        self.btn_classic.pack(side=tk.LEFT)

        self.log_frame = ttk.LabelFrame(self, labelwidget=header, padding=(8, 6))
        self.log_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=4)

        self.log_text = tk.Text(self.log_frame, height=10, state=tk.DISABLED, font=("Monospace", 9), relief=tk.FLAT)
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def _toggle_classic(self) -> None:
        self._classic_mode = not self._classic_mode
        self._update_classic_btn()
        if self._last_colors:
            self.apply_theme_colors(self._last_colors)
        if self.on_toggle_classic:
            self.on_toggle_classic(self._classic_mode)

    def set_classic(self, value: bool) -> None:
        self._classic_mode = value
        self._update_classic_btn()
        if self._last_colors:
            self.apply_theme_colors(self._last_colors)

    def _update_classic_btn(self) -> None:
        if self._i18n:
            key = "btn_log_classic_on" if self._classic_mode else "btn_log_classic_off"
            self.btn_classic.config(text=self._i18n.t(key))

    def apply_texts(self, i18n: I18n) -> None:
        self._i18n = i18n
        self.btn_push.config(text=i18n.t("btn_push"))
        self.btn_pull.config(text=i18n.t("btn_pull"))
        self.lbl_title.config(text=i18n.t("frame_log"))
        self._update_classic_btn()

    def apply_theme_colors(self, colors: dict[str, str]) -> None:
        self._last_colors = colors
        if self._classic_mode:
            bg = colors.get("log_bg", "#18181c")
            fg = colors.get("log_fg", "#e6edf3")
        else:
            bg = colors.get("log_themed_bg", "#ffffff")
            fg = colors.get("log_themed_fg", "#1f2328")
        self.log_text.config(bg=bg, fg=fg)

    def append(self, msg: str) -> None:
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

