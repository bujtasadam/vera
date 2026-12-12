import json
from pathlib import Path
import shutil
from typing import Callable

from .i18n import I18n
from .placeholder_engine import PlaceholderEngine

class Snapshotter:
    SPEC_DIR = Path(__file__).resolve().parent.parent / "snapshotter"
    DEFAULT_SPEC = SPEC_DIR / "snapshotter-default.json"
    PROJECT_IGNORE_FILE = ".veraignore"

    @classmethod
    def _load_default_spec(cls) -> dict:
        if not cls.DEFAULT_SPEC.exists():
            return {}
        return json.loads(cls.DEFAULT_SPEC.read_text(encoding="utf-8"))

    @classmethod
    def _load_vcs_spec(cls, vcs: str | None = None) -> dict:
        if vcs:
            spec_path = cls.SPEC_DIR / f"snapshotter-{vcs.strip().lower()}.json"
            if spec_path.exists():
                return json.loads(spec_path.read_text(encoding="utf-8"))
            return {}

        if cls.SPEC_DIR.exists():
            candidates = sorted(
                p for p in cls.SPEC_DIR.glob("snapshotter-*.json")
                if p.name != cls.DEFAULT_SPEC.name
            )
            if candidates:
                return json.loads(candidates[0].read_text(encoding="utf-8"))
        return {}

    @classmethod
    def _load_project_ignores(cls, project_dir: Path | None) -> list[str]:
        if not project_dir:
            return []
        ignore_file = project_dir / cls.PROJECT_IGNORE_FILE
        if not ignore_file.exists():
            return []
        patterns: list[str] = []
        for line in ignore_file.read_text(encoding="utf-8").splitlines():
            clean = line.strip()
            if clean and not clean.startswith("#"):
                patterns.append(clean)
        return patterns

    @classmethod
    def get_ignore_patterns(
        cls,
        project_dir: Path | None = None,
        vcs: str | None = None,
        include_vcs_metadata: bool = True,
    ) -> tuple[str, ...]:
        default_spec = cls._load_default_spec()
        vcs_spec = cls._load_vcs_spec(vcs)

        patterns: list[str] = []
        patterns.extend(default_spec.get("global_ignore_patterns", []))
        patterns.extend(default_spec.get("vera_internal_patterns", []))
        patterns.extend(cls._load_project_ignores(project_dir))

        meta_dir = vcs_spec.get("metadata_dir")
        if include_vcs_metadata and meta_dir:
            patterns.append(meta_dir)

        return tuple(dict.fromkeys(patterns))

    @classmethod
    def create_version_snapshot(
        cls,
        src_dir: Path,
        version: str,
        i18n: I18n,
        log: Callable[[str], None],
        vcs: str | None = None,
    ) -> Path:
        folder_ver = version.replace(".", "-")
        target_dir = src_dir.parent / folder_ver

        if src_dir.resolve() == target_dir.resolve():
            log(i18n.t("snap_already_target", dir=target_dir))
            return src_dir

        default_spec = cls._load_default_spec()
        vcs_spec = cls._load_vcs_spec(vcs)

        meta_dir = vcs_spec.get("metadata_dir")
        preserve_vcs = bool(vcs_spec.get("preserve_on_update", True))
        prefixes = tuple(default_spec.get("preserve_filename_prefixes", []))
        suffixes = tuple(default_spec.get("preserve_filename_suffixes", []))

        existed = target_dir.exists()
        target_has_vcs = bool(meta_dir and (target_dir / meta_dir).exists())

        if existed:
            for item in target_dir.iterdir():
                is_vcs_meta = bool(meta_dir and item.name == meta_dir and preserve_vcs)
                is_preserved_cfg = (
                    (not prefixes or item.name.startswith(prefixes))
                    and (not suffixes or item.name.endswith(suffixes))
                    and bool(prefixes or suffixes)
                )
                if is_vcs_meta or is_preserved_cfg:
                    continue
                if item.is_dir() and not item.is_symlink():
                    shutil.rmtree(item)
                else:
                    item.unlink()

        ignore_list = cls.get_ignore_patterns(
            project_dir=src_dir,
            vcs=vcs,
            include_vcs_metadata=target_has_vcs,
        )

        shutil.copytree(
            src_dir,
            target_dir,
            ignore=shutil.ignore_patterns(*ignore_list),
            dirs_exist_ok=True,
        )

        if existed:
            log(i18n.t("snap_updated", dir=target_dir))
        else:
            log(i18n.t("snap_created", dir=target_dir))
        return target_dir

    @staticmethod
    def inject_placeholders(
        target_dir: Path,
        gh_user: str,
        repo_name: str,
        i18n: I18n,
        log: Callable[[str], None],
    ) -> None:
        engine = PlaceholderEngine(target_dir, gh_user, repo_name, i18n, log)
        engine.process_all()

