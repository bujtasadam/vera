from pathlib import Path
import shutil
from typing import Callable

from .i18n import I18n
from .placeholder_engine import PlaceholderEngine


class Snapshotter:
    SENSITIVE_PATTERNS = (
        "__pycache__",
        "config.json",
        "config-*.json",
        ".env",
        ".env.*",
        "*.pem",
        "*.key",
        "*.p12",
        "*.pfx",
        "*.credentials.gpg",
    )

    @classmethod
    def create_version_snapshot(
        cls,
        src_dir: Path,
        version: str,
        i18n: I18n,
        log: Callable[[str], None],
    ) -> Path:
        folder_ver = version.replace(".", "-")
        target_dir = src_dir.parent / folder_ver

        if src_dir.resolve() == target_dir.resolve():
            log(i18n.t("snap_already_target", dir=target_dir))
            return src_dir

        existed = target_dir.exists()
        target_has_git = (target_dir / ".git").exists()
        if existed:
            for item in target_dir.iterdir():
                if item.name == ".git" or (item.name.startswith("config-") and item.suffix == ".json"):
                    continue
                if item.is_dir():
                    shutil.rmtree(item)
                else:
                    item.unlink()

        extra_ignores = (".git",) if target_has_git else ()
        shutil.copytree(
            src_dir,
            target_dir,
            ignore=shutil.ignore_patterns(*extra_ignores, *cls.SENSITIVE_PATTERNS),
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

