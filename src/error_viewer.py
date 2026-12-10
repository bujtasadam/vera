from pathlib import Path
import tempfile
import webbrowser

class ErrorViewer:
    @staticmethod
    def open_if_html(body: str) -> bool:
        stripped = body.lstrip().lower()
        if stripped.startswith("<!doctype html") or stripped.startswith("<html"):
            with tempfile.NamedTemporaryFile(
                "w",
                delete=False,
                suffix=".html",
                prefix="vera_error_",
                encoding="utf-8",
            ) as tmp:
                tmp.write(body)
                tmp_path = Path(tmp.name)
            webbrowser.open(tmp_path.as_uri())
            return True
        return False

