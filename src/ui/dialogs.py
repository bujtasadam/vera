from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog

class Dialogs:
    @staticmethod
    def ask_yes_no(title: str, msg: str) -> bool:
        return messagebox.askyesno(title, msg)

    @staticmethod
    def info(title: str, msg: str) -> None:
        messagebox.showinfo(title, msg)

    @staticmethod
    def warn(title: str, msg: str) -> None:
        messagebox.showwarning(title, msg)

    @staticmethod
    def error(title: str, msg: str) -> None:
        messagebox.showerror(title, msg)

    @staticmethod
    def ask_text(title: str, prompt: str, secret: bool = False) -> str | None:
        val = simpledialog.askstring(title, prompt, show="*" if secret else None)
        return val.strip() if val and val.strip() else None

    @staticmethod
    def pick_directory(title: str, initial_dir: Path | None = None) -> Path | None:
        chosen = filedialog.askdirectory(
            title=title,
            initialdir=str(initial_dir) if initial_dir else None,
        )
        return Path(chosen) if chosen else None

    @staticmethod
    def pick_open_file(title: str, initial_dir: Path | None, filetypes: list[tuple[str, str]]) -> Path | None:
        chosen = filedialog.askopenfilename(
            title=title,
            initialdir=str(initial_dir) if initial_dir else None,
            filetypes=filetypes,
        )
        return Path(chosen) if chosen else None

    @staticmethod
    def pick_save_file(title: str, initial_file: str) -> Path | None:
        chosen = filedialog.asksaveasfilename(title=title, initialfile=initial_file)
        return Path(chosen) if chosen else None

