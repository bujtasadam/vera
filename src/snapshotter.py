from pathlib import Path
import shutil
from typing import Callable

from .i18n import I18n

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
            ignore=shutil.ignore_patterns(".git", "__pycache__", "config.json"),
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
        candidates = list(target_dir.rglob("*.user.js"))
        license_file = target_dir / "LICENSE"
        if license_file.exists():
            candidates.append(license_file)

        for target_file in candidates:
            content = target_file.read_text(encoding="utf-8")
            updated = (
                content.replace("<USER>", gh_user)
                .replace("<USR>", gh_user)
                .replace("<REPO>", repo_name)
                .replace("<TE NEVED VAGY GITHUB FELHASZNÁLÓNEVED>", gh_user)
            )
            if updated != content:
                target_file.write_text(updated, encoding="utf-8")
                log(i18n.t("snap_placeholders", file=target_file.name))

