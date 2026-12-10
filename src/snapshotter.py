from pathlib import Path
import shutil
from typing import Callable

from .i18n import I18n
from .placeholder_engine import PlaceholderEngine

class Snapshotter:
    @staticmethod
    def create_version_snapshot(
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

        if target_dir.exists():
            log(i18n.t("snap_exists", dir=target_dir))
            return target_dir

        shutil.copytree(
            src_dir,
            target_dir,
            ignore=shutil.ignore_patterns("__pycache__", "config.json", "config-*.json"),
        )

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

