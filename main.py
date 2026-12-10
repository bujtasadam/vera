#!/usr/bin/env python3
import argparse
import getpass
import os
from pathlib import Path
import sys

from src.config_manager import ConfigManager
from src.crypto_auth import CryptoAuth
from src.github_sync import GitHubSync
from src.i18n import I18n
from src.readme_parser import ReadmeParser
from src.snapshotter import Snapshotter

APP_DIR = Path(__file__).resolve().parent
CONFIG_PATH = APP_DIR / "config.json"
LOCALES_DIR = APP_DIR / "locales"

def run_headless(cfg: ConfigManager, i18n: I18n, project_name: str, action: str) -> int:
    if not cfg.exists():
        print(f"[ERROR] Missing config.json: {CONFIG_PATH}", file=sys.stderr)
        return 1

    cfg.load()
    proj = cfg.get_project(project_name)
    if not proj:
        print(f"[ERROR] Project not found in config.json: {project_name}", file=sys.stderr)
        return 1

    passphrase = os.environ.get("VERA_PASSPHRASE") or getpass.getpass("GPG passphrase: ")
    gh_user, gh_token = CryptoAuth.decrypt_credentials(Path(proj["project-c"]), passphrase)
    src_dir = Path(proj["project-loc"])

    if action == "pull":
        GitHubSync.pull(src_dir, gh_user, gh_token, project_name, i18n, print)
        return 0

    version, changelog = ReadmeParser.parse(src_dir / "README.md")
    work_dir = Snapshotter.create_version_snapshot(src_dir, version, i18n, print) if version else src_dir
    if version:
        cfg.update_project_location(project_name, str(work_dir))

    Snapshotter.inject_placeholders(work_dir, gh_user, project_name, i18n, print)
    GitHubSync.ensure_repo(gh_user, gh_token, project_name, i18n, print)
    GitHubSync.push(work_dir, gh_user, gh_token, project_name, changelog, version, i18n, print)
    return 0

def main() -> int:
    parser = argparse.ArgumentParser(description="VERA — Versioned Encrypted Release Automator")
    parser.add_argument("--headless", action="store_true", help="Run without GUI in terminal mode")
    parser.add_argument("--project", type=str, help="Project name for headless mode")
    parser.add_argument("--action", choices=["push", "pull"], default="push", help="Action in headless mode")
    args = parser.parse_args()

    cfg = ConfigManager(CONFIG_PATH)
    if cfg.exists():
        try:
            cfg.load()
        except Exception:
            pass

    i18n = I18n(LOCALES_DIR, cfg.get_language())

    if args.headless:
        if not args.project:
            print("[ERROR] --project is required in --headless mode!", file=sys.stderr)
            return 1
        return run_headless(cfg, i18n, args.project, args.action)

    import tkinter as tk
    from src.gui import VeraApp

    root = tk.Tk()
    VeraApp(root, cfg, i18n)
    root.mainloop()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

