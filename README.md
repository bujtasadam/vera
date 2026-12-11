# VERA — Versioned Encrypted Release Automator

<!-- CURRENT_VERSION: v1.9.0 -->

**VERA** (*Versioned Encrypted Release Automator*) is a lightweight, zero-dependency Python tool for Linux that automates GitHub repository creation, local immutable version snapshotting, placeholder injection, and changelog-driven releases using GPG-encrypted credentials.

## Project Structure
```text
vera/
├── locales/
│   ├── en.json
│   └── hu.json
├── src/
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── app_window.py
│   │   ├── auth_prompts.py
│   │   ├── dialogs.py
│   │   └── project_wizard.py
│   ├── __init__.py
│   ├── config_locator.py
│   ├── config_manager.py
│   ├── crypto_auth.py
│   ├── error_viewer.py
│   ├── github_sync.py
│   ├── i18n.py
│   ├── placeholder_engine.py
│   ├── readme_parser.py
│   ├── release_workflow.py
│   ├── snapshotter.py
│   └── tree_generator.py
├── .gitignore
├── LICENSE
├── main.py
├── placeholders.json
└── README.md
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

## Version History

### v1.9.0
- **Cross-Platform Windows Support (`src/github_sync.py`):** Added native Windows `.bat` `GIT_ASKPASS` credential helper generation alongside POSIX `.sh` scripts, enabling full Linux and Windows compatibility.

### v1.8.4
- **Minor bug fix:**
Bug fix create new `config-*.json`.

### v1.8.3
- **Single-Config Snapshot Cleanup (`src/snapshotter.py`, `src/release_workflow.py`):** Excluded legacy `config-*.json` files from raw directory cloning and ensured only the newly renamed `config-<project>-<start_ver>-<end_ver>.json` file is written to the target version folder.

### v1.8.2
- **Automatic Config Carry-Over (`src/snapshotter.py`, `src/release_workflow.py`):** Automatically copies and updates `config-<project>-<start_ver>-<end_ver>.json` (along with the updated `project-loc`) into newly created version snapshot directories, keeping manual browsing only for skipped versions.

### v1.8.0
- **Non-Destructive Staging Build (`src/release_workflow.py`):** Renders placeholders into an ephemeral staging directory prior to `git push`, keeping raw template tags (`<PROJECT_STRUCTURE>`, `<USER>`, `<REPO>`) intact in local working copies.

### v1.7.1
- **Placeholder Escape Support (`src/placeholder_engine.py`):** Added backslash escaping (`\<TAG>`) so literal placeholder names in documentation are preserved without triggering self-replacement.

### v1.7.0
- **Data-Driven Placeholder Engine (`placeholders.json`, `src/placeholder_engine.py`, `src/tree_generator.py`):** Replaced hardcoded string substitutions with a JSON-configured resolver registry supporting `<USER>`, `<REPO>`, and automatic ASCII directory tree generation via `<PROJECT_STRUCTURE>`.

### v1.6.0
- **UI & Workflow Modularization (`src/ui/`, `src/release_workflow.py`):** Split the monolithic GUI into reusable dialog wrappers (`dialogs.py`), credential prompts (`auth_prompts.py`), project setup wizard (`project_wizard.py`), thin main window (`app_window.py`), and a shared `ReleaseWorkflow` orchestrator for GUI and CLI.

### v1.5.0
- **Versioned Config Locator (`src/config_locator.py`):** Added automatic discovery, browsing/importing of existing configs, and standardized naming (`config-<project>-<start_ver>-<end_ver>.json`).

### v1.4.0
- **Full Backend Localization:** Moved all hardcoded log and error strings from `github_sync.py` and `snapshotter.py` into `locales/en.json` and `locales/hu.json`.
- **Automatic `LICENSE` Placeholder Replacement:** Extended `Snapshotter` to automatically inject `bujtasadam` into `LICENSE` files alongside `*.user.js` scripts.
- **HTML Error Viewer (`src/error_viewer.py`):** Added automatic browser tab opening when HTTP responses return HTML error pages.

### v1.3.0
- **Internationalization (`locales/en.json`, `locales/hu.json`, `src/i18n.py`):** Extracted all hardcoded GUI strings into JSON dictionaries, added system locale auto-detection, persistent language storage in `config.json`, and a live `EN`/`HU` toggle button.

### v1.2.0
- **Project Naming (`VERA`):** Rebranded as *Versioned Encrypted Release Automator* and added MIT `LICENSE`.
- **Modular Refactoring (`src/`):** Split monolithic script into dedicated modules.
- **Bi-Directional Sync (`Pull`):** Added `git pull --rebase` support to fetch merged Pull Requests from GitHub.
- **Headless CLI Mode:** Added `--headless` and `--project` arguments for terminal and CI automation.

### v1.1.0
- **Immutable Snapshots & Placeholder Injection:** Added automatic sibling directory cloning (`vX-Y-Z`) and `bujtasadam` / `vera` substitution in `.user.js` files.

### v1.0.0
- **Initial Release:** Basic Tkinter GUI with `config.json` management, GPG credential storage, and GitHub API repository creation.

## License
Distributed under the MIT License. See `LICENSE` for more information.

