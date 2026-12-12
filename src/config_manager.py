import json
from pathlib import Path

class ConfigManager:
    def __init__(self, config_path: Path | None):
        self.config_path = config_path
        self.data = {"language": None, "theme": "vera_light", "projects": []}

    def exists(self) -> bool:
        return self.config_path is not None and self.config_path.exists()

    def switch_path(self, new_path: Path) -> None:
        self.config_path = new_path

    def create_empty(self, target_path: Path) -> None:
        self.config_path = target_path
        self.data = {"language": None, "theme": "vera_light", "projects": []}
        self.save()

    def load(self) -> dict:
        if not self.config_path:
            return self.data
        raw = json.loads(self.config_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict) or not isinstance(raw.get("projects"), list):
            raw = {"language": None, "theme": "vera_light", "projects": []}
        raw.setdefault("language", None)
        raw.setdefault("theme", "vera_light")
        self.data = raw
        return self.data

    def save(self) -> None:
        if not self.config_path:
            return
        self.config_path.write_text(
            json.dumps(self.data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def get_language(self) -> str | None:
        return self.data.get("language")

    def set_language(self, lang: str) -> None:
        self.data["language"] = lang
        if self.exists():
            self.save()

    def get_theme(self) -> str:
        return self.data.get("theme") or "vera_light"

    def set_theme(self, theme: str) -> None:
        self.data["theme"] = theme
        if self.exists():
            self.save()

    def get_projects(self) -> list[dict]:
        return self.data.get("projects", [])

    def get_project(self, name: str) -> dict | None:
        for proj in self.get_projects():
            if proj.get("projec-name") == name:
                return proj
        return None

    def upsert_project(
        self,
        name: str,
        loc: str,
        cred_path: str,
        code_hosting_platform: str = "github",
        version_control_system: str = "git",
        private: bool = False,
    ) -> dict:
        existing = self.get_project(name) or {}
        entry = {
            **existing,
            "projec-name": name,
            "project-loc": loc,
            "project-c": cred_path,
            "code_hosting_platform": code_hosting_platform,
            "version_control_system": version_control_system,
            "private": private,
        }
        self.data["projects"] = [p for p in self.get_projects() if p.get("projec-name") != name]
        self.data["projects"].append(entry)
        self.save()
        return entry

    def update_project_location(self, name: str, new_loc: str) -> None:
        proj = self.get_project(name)
        if proj:
            proj["project-loc"] = new_loc
            self.save()

    def get_log_classic(self) -> bool:
        val = self.data.get("log_classic")
        return True if val is None else bool(val)

    def set_log_classic(self, classic: bool) -> None:
        self.data["log_classic"] = classic
        if self.exists():
            self.save()


