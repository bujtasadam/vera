from dataclasses import dataclass
from pathlib import Path
import re
import tkinter as tk

@dataclass
class ThemeValidationResult:
    name: str
    path: Path
    valid: bool
    error: str = ""

class ThemeValidator:
    REQUIRED_PATTERNS = (
        r"ttk::style\s+theme\s+create\s+{name}\b",
    )

    @classmethod
    def validate_file(cls, tcl_path: Path) -> ThemeValidationResult:
        name = tcl_path.stem
        if not tcl_path.exists() or not tcl_path.is_file():
            return ThemeValidationResult(name=name, path=tcl_path, valid=False, error="File not found")

        try:
            content = tcl_path.read_text(encoding="utf-8")
        except Exception as exc:
            return ThemeValidationResult(name=name, path=tcl_path, valid=False, error=f"Read error: {exc}")

        if not content.strip():
            return ThemeValidationResult(name=name, path=tcl_path, valid=False, error="Empty theme file")

        for pat in cls.REQUIRED_PATTERNS:
            if not re.search(pat.format(name=re.escape(name)), content):
                return ThemeValidationResult(
                    name=name,
                    path=tcl_path,
                    valid=False,
                    error=f"Missing 'ttk::style theme create {name}'",
                )

        # Izolált Tcl sandboxban teszteljük a szintaxist, hogy a fő UI ne sérüljön
        try:
            sandbox = tk.Tcl()
            sandbox.eval("package require Tk")
            sandbox.eval(content)
        except tk.TclError as exc:
            short_err = str(exc).splitlines()[0][:80]
            return ThemeValidationResult(name=name, path=tcl_path, valid=False, error=f"Tcl error: {short_err}")
        except Exception as exc:
            return ThemeValidationResult(name=name, path=tcl_path, valid=False, error=str(exc)[:80])

        return ThemeValidationResult(name=name, path=tcl_path, valid=True)

    @classmethod
    def scan_directory(cls, themes_dir: Path) -> list[ThemeValidationResult]:
        if not themes_dir.exists() or not themes_dir.is_dir():
            return []
        results: list[ThemeValidationResult] = []
        for tcl_file in sorted(themes_dir.glob("*.tcl"), key=lambda p: p.stem.lower()):
            results.append(cls.validate_file(tcl_file))
        return results

