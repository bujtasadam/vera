from pathlib import Path
import shutil
from typing import Callable


class Snapshotter:
    @staticmethod
    def create_version_snapshot(
        src_dir: Path,
        version: str,
        log: Callable[[str], None],
    ) -> Path:
        folder_ver = version.replace(".", "-")  # v2.1.1 -> v2-1-1
        target_dir = src_dir.parent / folder_ver

        if src_dir.resolve() == target_dir.resolve():
            log(f"[=] Már a célverzió mappájában dolgozol: {target_dir}")
            return src_dir

        if target_dir.exists():
            log(f"[=] A verzió-pillanatkép mappa már létezik (érintetlenül hagyva): {target_dir}")
            return target_dir

        shutil.copytree(
            src_dir,
            target_dir,
            ignore=shutil.ignore_patterns(".git", "__pycache__"),
        )
        log(f"[+] Új verzió-pillanatkép létrehozva: {target_dir}")
        return target_dir

    @staticmethod
    def inject_placeholders(
        target_dir: Path,
        gh_user: str,
        repo_name: str,
        log: Callable[[str], None],
    ) -> None:
        for js_file in target_dir.rglob("*.user.js"):
            content = js_file.read_text(encoding="utf-8")
            updated = (
                content.replace("<USER>", gh_user)
                .replace("<USR>", gh_user)
                .replace("<REPO>", repo_name)
            )
            if updated != content:
                js_file.write_text(updated, encoding="utf-8")
                log(f"[+] <USER>/<REPO> helyőrzők behelyettesítve: {js_file.name}")

