#!/usr/bin/env python3
import argparse
import getpass
import os
from pathlib import Path
import sys

from src.config_locator import ConfigLocator
from src.config_manager import ConfigManager
from src.crypto_auth import CryptoAuth
from src.i18n import I18n
from src.release_workflow import ReleaseWorkflow

APP_DIR = Path(__file__).resolve().parent
LOCALES_DIR = APP_DIR / "locales"


def _resolve_headless_passphrase(args: argparse.Namespace) -> str:
    if args.passphrase_stdin:
        return sys.stdin.readline().rstrip("\r\n")
    if args.passphrase_file:
        if not args.passphrase_file.exists():
            raise FileNotFoundError(f"Passphrase file not found: {args.passphrase_file}")
        return args.passphrase_file.read_text(encoding="utf-8").splitlines()[0].rstrip("\r\n")
    env_pw = os.environ.get("VERA_PASSPHRASE")
    if env_pw:
        return env_pw
    return getpass.getpass("GPG passphrase: ")


def run_headless(
    cfg: ConfigManager,
    cfg_error: Exception | None,
    i18n: I18n,
    project_name: str,
    action: str,
    passphrase: str,
    new_version: str | None = None,
    new_notes: str | None = None,
    contacts: list[str] | None = None,
) -> int:
    if not cfg.exists():
        print(f"[ERROR] No config-*.json found in: {APP_DIR}", file=sys.stderr)
        return 1
    if cfg_error is not None:
        print(f"[ERROR] Failed to load config: {cfg_error}", file=sys.stderr)
        return 1

    proj = cfg.get_project(project_name)
    if not proj:
        print(f"[ERROR] Project not found in config: {project_name}", file=sys.stderr)
        return 1

    try:
        username, token = CryptoAuth.decrypt_credentials(Path(proj["project-c"]), passphrase, i18n)

        workflow = ReleaseWorkflow(APP_DIR, cfg, i18n, print)
        if action == "pull":
            workflow.execute_pull(proj, username, token)
        else:
            workflow.execute_push(
                proj,
                username,
                token,
                new_version=new_version,
                new_notes=new_notes,
                contacts=contacts,
                headless=True,
            )
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="VERA — Versioned Encrypted Release Automator")
    parser.add_argument("--pre-push-checks", action="store_true", help="Run optional pre-push checks before push")
    parser.add_argument("--headless", action="store_true", help="Run without GUI in terminal mode")
    parser.add_argument("--project", type=str, help="Project name for headless mode")
    parser.add_argument("--action", choices=["push", "pull"], default="push", help="Action in headless mode")
    parser.add_argument("--version", type=str, help="New release version (e.g. v1.23.1) for headless push")
    parser.add_argument("--notes", type=str, help="Release notes text for headless push")
    parser.add_argument("--notes-file", type=Path, help="Path to a text/markdown file containing release notes")
    parser.add_argument(
        "--contacts",
        type=str,
        help="Comma-separated maintainer names for headless push (e.g. alice,bob)",
    )
    parser.add_argument(
        "--passphrase-stdin",
        action="store_true",
        help="Read GPG passphrase from standard input (recommended for automation)",
    )
    parser.add_argument(
        "--passphrase-file",
        type=Path,
        help="Read GPG passphrase from a restricted-permission file",
    )
    args = parser.parse_args()

    found_cfg = ConfigLocator.find_in_dir(APP_DIR)
    cfg = ConfigManager(found_cfg)
    cfg_error: Exception | None = None
    if cfg.exists():
        try:
            cfg.load()
        except Exception as exc:
            cfg_error = exc

    channel = "cli" if args.headless else "ui"
    i18n = I18n(
        LOCALES_DIR,
        saved_lang=cfg.get_language(),
        channel=channel,
        dialect=cfg.get_dialect(),
        style=cfg.get_style(),
    )
    cfg.ensure_locale_defaults(i18n.env_defaults)

    if args.headless:
        if not args.project:
            print("[ERROR] --project is required in --headless mode!", file=sys.stderr)
            return 1

        notes_text = args.notes
        if args.notes_file:
            if not args.notes_file.exists():
                print(f"[ERROR] Notes file not found: {args.notes_file}", file=sys.stderr)
                return 1
            notes_text = args.notes_file.read_text(encoding="utf-8")

        contacts_list = (
            [item.strip() for item in args.contacts.split(",") if item.strip()]
            if args.contacts
            else None
        )

        try:
            passphrase = _resolve_headless_passphrase(args)
        except Exception as exc:
            print(f"[ERROR] {exc}", file=sys.stderr)
            return 1

        return run_headless(
            cfg,
            cfg_error,
            i18n,
            args.project,
            args.action,
            passphrase=passphrase,
            new_version=args.version,
            new_notes=notes_text,
            contacts=contacts_list,
        )

    import tkinter as tk
    from src.ui.app_window import VeraApp

    root = tk.Tk()
    VeraApp(root, APP_DIR, cfg, i18n)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

