# VERA — Versioned Encrypted Release Automator

<!-- CURRENT_VERSION: v1.12.0 -->

**VERA** (*Versioned Encrypted Release Automator*) is a lightweight, zero-dependency Python tool for Linux that automates GitHub repository creation, local immutable version snapshotting, placeholder injection, and changelog-driven releases using GPG-encrypted credentials.

## Project Structure
```text
vera/
├── code_hosting_platform/
│   ├── askpass/
│   │   ├── askpass.bat
│   │   └── askpass.sh
│   ├── __init__.py
│   └── github.json
├── community_standards/
│   ├── templates/
│   │   ├── ISSUE_TEMPLATE/
│   │   │   ├── bug_report.md
│   │   │   └── feature_request.md
│   │   ├── ACCESSIBILITY.md
│   │   ├── CODE_OF_CONDUCT.md
│   │   ├── CONTRIBUTING.md
│   │   ├── PULL_REQUEST_TEMPLATE.md
│   │   └── SECURITY.md
│   └── github.json
├── config_schema/
│   └── default.json
├── doc_clean/
│   ├── __init__.py
│   ├── changelog.json
│   └── readme.json
├── ISSUE_TEMPLATE/
│   ├── bug_report.md
│   └── feature_request.md
├── locales/
│   ├── ai/
│   │   ├── ai-common.json
│   │   └── ai-style.json
│   ├── en/
│   │   ├── en-cli.json
│   │   ├── en-common.json
│   │   ├── en-dialect.json
│   │   ├── en-style.json
│   │   └── en-ui.json
│   ├── hu/
│   │   ├── hu-cli.json
│   │   ├── hu-common.json
│   │   ├── hu-style.json
│   │   └── hu-ui.json
│   └── global.json
├── snapshotter/
│   ├── snapshotter-default.json
│   └── snapshotter-git.json
├── src/
│   ├── code_hosting_platform_code/
│   │   ├── __init__.py
│   │   └── github_sync.py
│   ├── doc_clean_code/
│   │   ├── changelog_processor.py
│   │   └── readme_processor.py
│   ├── locales_code/
│   │   ├── drivers/
│   │   │   ├── ai.py
│   │   │   └── hu.py
│   │   ├── __init__.py
│   │   ├── engine.py
│   │   ├── env_detect.py
│   │   ├── formatter.py
│   │   └── loader.py
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── app_window.py
│   │   ├── auth_prompts.py
│   │   ├── dialogs.py
│   │   ├── log_panel.py
│   │   ├── project_info_panel.py
│   │   ├── project_wizard.py
│   │   ├── release_notes_panel.py
│   │   ├── theme_loader.py
│   │   ├── theme_validator.py
│   │   └── top_bar.py
│   ├── version_control_system_code/
│   │   ├── __init__.py
│   │   └── git_driver.py
│   ├── __init__.py
│   ├── chpc_sync.py
│   ├── community_standards.py
│   ├── config_locator.py
│   ├── config_manager.py
│   ├── crypto_auth.py
│   ├── error_viewer.py
│   ├── i18n.py
│   ├── placeholder_engine.py
│   ├── readme_parser.py
│   ├── release_workflow.py
│   ├── snapshotter.py
│   └── tree_generator.py
├── themes/
│   ├── vera_dark.tcl
│   └── vera_light.tcl
├── version_control_system/
│   ├── __init__.py
│   └── git.json
├── ACCESSIBILITY.md
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE
├── main.py
├── placeholders.json
├── PULL_REQUEST_TEMPLATE.md
├── README.md
└── SECURITY.md
```

## Features
- **Modular Architecture:** Separated into configuration, GPG cryptography, HTML error viewer, README parsing, directory snapshotting, Git/GitHub API sync, localization (`i18n`), and Tkinter GUI modules.
- **Full Multi-Language Support (`en` / `hu`):** Auto-detects system locale on first run, stores all UI and backend log messages in `locales/*.json`, and allows instant switching via the HUD button.
- **GPG-Encrypted Credentials (`project-c`):** Stores GitHub usernames and Personal Access Tokens encrypted with AES-256 via `gpg`. Passes secrets to `git` through ephemeral `GIT_ASKPASS` scripts without touching disk in plaintext.
- **Immutable Version Snapshots:** Reads `CURRENT_VERSION` from `README.md` (e.g., `v1.3.0` -> `v1.4.0`) and creates a sibling snapshot directory (`v1-4-0`) while preserving all previous working versions intact.
- **Dynamic Placeholder & License Injection:** Automatically replaces `bujtasadam`, `<USR>`, and `vera` placeholders in `*.user.js` and `LICENSE` files before pushing.
- **Automated Repo Creation & Changelog Commits:** Creates the public GitHub repository via REST API if missing, extracts the latest version section from `README.md` as the commit message, pushes changes, and tags the release.
- **GUI & Headless CLI Support:** Run interactively with Tkinter (`python3 main.py`) or automate via CLI (`python3 main.py --headless --project clara`).

## Requirements
- **Python 3.10+** (includes `tkinter` by default on Windows; on Linux install `python3-tk` if missing)
- **Linux:** `git` and `gpg`
- **Windows:** [Git for Windows](https://git-scm.com) (includes both `git.exe` and `gpg.exe` — ensure `usr\bin` is in your system `PATH`, or install [Gpg4win](https://gpg4win.org))

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for the full release history.

## Security Notes

- **Sensitive Files:** VERA automatically excludes `config*.json`, `.env*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, and `*.credentials.gpg` during snapshotting, though maintaining a project-level `.gitignore` is still recommended.
- **Headless Automation:** In CI/headless mode, setting `VERA_PASSPHRASE` bypasses interactive GPG prompts; ensure environment variables are scoped securely, as process environments may be visible to same-user processes on shared systems.

## License
Distributed under the MIT License. See `LICENSE` for more information.


