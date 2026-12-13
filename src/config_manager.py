import copy
import json
from pathlib import Path
from typing import Any


class ConfigManager:
    SCHEMA_PATH = Path(__file__).resolve().parent.parent / "config_schema" / "default.json"

    def __init__(self, config_path: Path | None):
        self.config_path = config_path
        self.schema = self._load_schema()
        self.data: dict[str, Any] = self._fresh_defaults()

    @classmethod
    def _load_schema(cls) -> dict[str, Any]:
        return json.loads(cls.SCHEMA_PATH.read_text(encoding="utf-8"))

    def _fresh_defaults(self) -> dict[str, Any]:
        return copy.deepcopy(self.schema["root_defaults"])

    def _get(self, key: str) -> Any:
        return self.data.get(key, copy.deepcopy(self.schema["root_defaults"].get(key)))

    def _set(self, key: str, value: Any) -> None:
        self.data[key] = value
        if self.exists():
            self.save()

    def exists(self) -> bool:
        return self.config_path is not None and self.config_path.exists()

    def switch_path(self, new_path: Path) -> None:
        self.config_path = new_path

    def create_empty(self, target_path: Path) -> None:
        self.config_path = target_path
        self.data = self._fresh_defaults()
        self.save()

    def load(self) -> dict[str, Any]:
        if not self.config_path:
            return self.data
        raw = json.loads(self.config_path.read_text(encoding="utf-8"))
        defaults = self._fresh_defaults()
        if not isinstance(raw, dict) or not isinstance(raw.get("projects"), list):
            raw = defaults
        else:
            for key, val in defaults.items():
                raw.setdefault(key, val)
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
        return self._get("language")

    def set_language(self, lang: str) -> None:
        self._set("language", lang)

    def get_dialect(self) -> str | None:
        return self._get("dialect")

    def set_dialect(self, dialect: str) -> None:
        self._set("dialect", dialect)

    def get_style(self) -> str | None:
        return self._get("style")

    def set_style(self, style: str) -> None:
        self._set("style", style)

    def get_theme(self) -> str:
        return self._get("theme")

    def set_theme(self, theme: str) -> None:
        self._set("theme", theme)

    def get_log_classic(self) -> bool:
        val = self.data.get("log_classic")
        return bool(self.schema["root_defaults"]["log_classic"]) if val is None else bool(val)

    def set_log_classic(self, classic: bool) -> None:
        self._set("log_classic", classic)

    def ensure_locale_defaults(self, defaults: dict[str, Any]) -> None:
        changed = False
        for key in self.schema["locale_default_keys"]:
            if not self.data.get(key) and defaults.get(key) is not None:
                self.data[key] = defaults[key]
                changed = True
        if changed and self.exists():
            self.save()

    def get_projects(self) -> list[dict[str, Any]]:
        return self.data.get("projects", [])

    def get_project(self, name: str) -> dict[str, Any] | None:
        name_key = self.schema["project_key_map"]["name"]
        return next((p for p in self.get_projects() if p.get(name_key) == name), None)

    def upsert_project(self, name: str, loc: str, cred_path: str, **overrides: Any) -> dict[str, Any]:
        key_map = self.schema["project_key_map"]
        existing = self.get_project(name) or {}
        merged_input = {
            **self.schema["project_defaults"],
            "name": name,
            "loc": loc,
            "cred_path": cred_path,
            **overrides,
        }
        mapped = {
            key_map.get(field, field): val
            for field, val in merged_input.items()
        }
        entry = {**existing, **mapped}
        name_key = key_map["name"]
        self.data["projects"] = [p for p in self.get_projects() if p.get(name_key) != name]
        self.data["projects"].append(entry)
        self.save()
        return entry

    def update_project_location(self, name: str, new_loc: str) -> None:
        proj = self.get_project(name)
        if proj:
            proj[self.schema["project_key_map"]["loc"]] = new_loc
            self.save()

