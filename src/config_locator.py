import json
from pathlib import Path
import re
import shutil

from .readme_parser import ReadmeParser


class ConfigLocator:
    PATTERN = re.compile(
        r"^config-(?P<proj>.+?)-(?P<start>v\d+-\d+(?:-\d+)?)-(?P<end>v\d+-\d+(?:-\d+)?)\.json$"
    )

    @classmethod
    def _version_sort_key(cls, path: Path) -> tuple:
        m = cls.PATTERN.match(path.name)
        if not m:
            return (0, (0, 0, 0), path.name)
        end_parts = tuple(int(x) for x in m.group("end").lstrip("v").split("-"))
        return (1, end_parts, path.name)

    @staticmethod
    def _ver_slug(readme_path: Path) -> str:
        ver, _ = ReadmeParser.parse(readme_path)
        return ver.replace(".", "-") if ver else "v0-0-0"

    @classmethod
    def find_in_dir(cls, app_dir: Path) -> Path | None:
        matches = sorted(app_dir.glob("config-*.json"), key=cls._version_sort_key)
        if matches:
            return matches[-1]
        legacy = app_dir / "config.json"
        return legacy if legacy.exists() else None

    @classmethod
    def build_target_path(cls, app_dir: Path, project_name: str, start_ver: str | None = None) -> Path:
        cur_slug = cls._ver_slug(app_dir / "README.md")
        start_slug = start_ver or cur_slug
        return app_dir / f"config-{project_name}-{start_slug}-{cur_slug}.json"

    @classmethod
    def import_existing(cls, source_file: Path, target_app_dir: Path) -> Path:
        raw = json.loads(source_file.read_text(encoding="utf-8"))
        projects = raw.get("projects", [])
        proj_name = projects[0]["projec-name"] if projects else "default"

        m = cls.PATTERN.match(source_file.name)
        if m:
            start_slug = m.group("start")
        else:
            start_slug = cls._ver_slug(source_file.parent / "README.md")

        dest_path = cls.build_target_path(target_app_dir, proj_name, start_slug)
        if source_file.resolve() != dest_path.resolve():
            shutil.copy2(source_file, dest_path)
        return dest_path

    @classmethod
    def sync_end_version(cls, current_path: Path, app_dir: Path, project_name: str) -> Path:
        m = cls.PATTERN.match(current_path.name)
        start_slug = m.group("start") if m else cls._ver_slug(app_dir / "README.md")
        new_path = cls.build_target_path(app_dir, project_name, start_slug)
        if new_path != current_path and current_path.exists():
            current_path.rename(new_path)
            return new_path
        return current_path

