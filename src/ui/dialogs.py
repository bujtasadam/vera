from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk

class Dialogs:
    @staticmethod
    def _create_modal(title: str) -> tuple[tk.Toplevel, ttk.Frame]:
        root = tk._default_root
        win = tk.Toplevel(root)
        win.title(title)
        win.resizable(False, False)
        win.transient(root)

        style = ttk.Style(win)
        bg = style.lookup("TFrame", "background")
        if bg:
            win.configure(bg=bg)

        container = ttk.Frame(win, padding=(18, 14))
        container.pack(fill=tk.BOTH, expand=True)
        return win, container

    @staticmethod
    def _center_and_wait(win: tk.Toplevel) -> None:
        win.update_idletasks()
        root = tk._default_root
        if root and root.winfo_viewable():
            x = root.winfo_rootx() + (root.winfo_width() - win.winfo_width()) // 2
            y = root.winfo_rooty() + (root.winfo_height() - win.winfo_height()) // 2
        else:
            x = (win.winfo_screenwidth() - win.winfo_width()) // 2
            y = (win.winfo_screenheight() - win.winfo_height()) // 2
        win.geometry(f"+{max(0, x)}+{max(0, y)}")
        win.grab_set()
        win.wait_window()

    @classmethod
    def _message_box(cls, title: str, msg: str, icon: str = "ℹ") -> None:
        win, box = cls._create_modal(title)

        row = ttk.Frame(box)
        row.pack(fill=tk.X, pady=(0, 14))
        ttk.Label(row, text=icon, style="Bold.TLabel").pack(side=tk.LEFT, padx=(0, 10), anchor="n")
        ttk.Label(row, text=msg, wraplength=380, justify=tk.LEFT).pack(side=tk.LEFT, fill=tk.X)

        btn_row = ttk.Frame(box)
        btn_row.pack(fill=tk.X)
        ok_btn = ttk.Button(btn_row, text="OK", style="Pull.TButton", command=win.destroy)
        ok_btn.pack(side=tk.RIGHT)
        ok_btn.focus_set()

        win.bind("<Return>", lambda _e: win.destroy())
        win.bind("<Escape>", lambda _e: win.destroy())
        cls._center_and_wait(win)

    @classmethod
    def info(cls, title: str, msg: str) -> None:
        cls._message_box(title, msg, icon="✓")

    @classmethod
    def warn(cls, title: str, msg: str) -> None:
        cls._message_box(title, msg, icon="⚠")

    @classmethod
    def error(cls, title: str, msg: str) -> None:
        cls._message_box(title, msg, icon="✗")

    @classmethod
    def ask_yes_no(cls, title: str, msg: str) -> bool:
        win, box = cls._create_modal(title)
        answer = {"val": False}

        def _choose(val: bool) -> None:
            answer["val"] = val
            win.destroy()

        ttk.Label(box, text=msg, wraplength=380, justify=tk.LEFT).pack(fill=tk.X, pady=(0, 14))

        btn_row = ttk.Frame(box)
        btn_row.pack(fill=tk.X)
        no_btn = ttk.Button(btn_row, text="No / Nem", command=lambda: _choose(False))
        no_btn.pack(side=tk.RIGHT, padx=(6, 0))
        yes_btn = ttk.Button(btn_row, text="Yes / Igen", style="Push.TButton", command=lambda: _choose(True))
        yes_btn.pack(side=tk.RIGHT)
        yes_btn.focus_set()

        win.bind("<Return>", lambda _e: _choose(True))
        win.bind("<Escape>", lambda _e: _choose(False))
        cls._center_and_wait(win)
        return answer["val"]

    @classmethod
    def ask_text(cls, title: str, prompt: str, secret: bool = False) -> str | None:
        win, box = cls._create_modal(title)
        result: dict[str, str | None] = {"val": None}

        def _submit() -> None:
            val = var.get().strip()
            result["val"] = val if val else None
            win.destroy()

        def _cancel() -> None:
            result["val"] = None
            win.destroy()

        ttk.Label(box, text=prompt, wraplength=380, justify=tk.LEFT).pack(fill=tk.X, pady=(0, 8))

        var = tk.StringVar()
        entry = ttk.Entry(box, textvariable=var, width=42, show="*" if secret else "")
        entry.pack(fill=tk.X, pady=(0, 14))
        entry.focus_set()

        btn_row = ttk.Frame(box)
        btn_row.pack(fill=tk.X)
        ttk.Button(btn_row, text="Cancel", command=_cancel).pack(side=tk.RIGHT, padx=(6, 0))
        ttk.Button(btn_row, text="OK", style="Push.TButton", command=_submit).pack(side=tk.RIGHT)

        win.bind("<Return>", lambda _e: _submit())
        win.bind("<Escape>", lambda _e: _cancel())
        cls._center_and_wait(win)
        return result["val"]

    @staticmethod
    def pick_directory(title: str) -> Path | None:
        res = filedialog.askdirectory(title=title)
        return Path(res) if res else None

    @staticmethod
    def pick_open_file(title: str, initial_dir: Path, filetypes: list[tuple[str, str]]) -> Path | None:
        res = filedialog.askopenfilename(title=title, initialdir=initial_dir, filetypes=filetypes)
        return Path(res) if res else None

    @staticmethod
    def pick_save_file(title: str, initial_file: str) -> Path | None:
        res = filedialog.asksaveasfilename(
            title=title,
            initialfile=initial_file,
            defaultextension=".gpg",
            filetypes=[("GPG encrypted", "*.gpg")],
        )
        return Path(res) if res else None

    @staticmethod
    def format_contact_list(names: list[str], conjunction: str = "and") -> str:
        clean = [n.strip() for n in names if n and n.strip()]
        if not clean:
            return ""
        if len(clean) == 1:
            return clean[0]
        if len(clean) == 2:
            return f"{clean[0]} {conjunction} {clean[1]}"
        return f"{', '.join(clean[:-1])} {conjunction} {clean[-1]}"

    @classmethod
    def ask_multi_select(
        cls,
        title: str,
        prompt: str,
        options: list[str],
        default_selected: str | None = None,
    ) -> list[str]:
        win, box = cls._create_modal(title)
        selected_vars: list[tuple[str, tk.BooleanVar]] = []
        confirmed = {"ok": False}

        ttk.Label(box, text=prompt, wraplength=380, justify=tk.LEFT).pack(fill=tk.X, pady=(0, 8))

        list_frame = ttk.Frame(box)
        list_frame.pack(fill=tk.X, pady=(0, 12))
        for opt in options:
            is_def = opt == (default_selected or options[0])
            var = tk.BooleanVar(value=is_def)
            ttk.Checkbutton(list_frame, text=opt, variable=var).pack(anchor="w", pady=2)
            selected_vars.append((opt, var))

        def _submit() -> None:
            confirmed["ok"] = True
            win.destroy()

        btn_row = ttk.Frame(box)
        btn_row.pack(fill=tk.X)
        ttk.Button(btn_row, text="Cancel", command=win.destroy).pack(side=tk.RIGHT, padx=(6, 0))
        ttk.Button(btn_row, text="OK", style="Push.TButton", command=_submit).pack(side=tk.RIGHT)

        win.bind("<Return>", lambda _e: _submit())
        win.bind("<Escape>", lambda _e: win.destroy())
        cls._center_and_wait(win)

        if not confirmed["ok"]:
            return [default_selected or options[0]]
        picked = [name for name, var in selected_vars if var.get()]
        return picked or [default_selected or options[0]]

