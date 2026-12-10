# VERA — Versioned Encrypted Release Automator

<!-- CURRENT_VERSION: v1.3.0 -->

**VERA** (*Versioned Encrypted Release Automator*) is a lightweight, zero-dependency Python tool for Linux that automates GitHub repository creation, local immutable version snapshotting, placeholder injection, and changelog-driven releases using GPG-encrypted credentials.

## Project Structure
```text
vera/
├── LICENSE
├── README.md
├── main.py
├── locales/
│   ├── en.json
│   └── hu.json
└── src/
    ├── __init__.py
    ├── config_manager.py
    ├── crypto_auth.py
    ├── github_sync.py
    ├── gui.py
    ├── i18n.py
    ├── readme_parser.py
    └── snapshotter.py
```

## Features
- **Modular Architecture:** Separated into configuration, GPG cryptography, README parsing, directory snapshotting, Git/GitHub API sync, localization (`i18n`), and Tkinter GUI modules.
- **Multi-Language Support (`en` / `hu`):** Auto-detects system locale on first run, stores all UI strings in `locales/*.json`, and allows instant switching via the HUD button (persisted in `config.json`).
- **GPG-Encrypted Credentials (`project-c`):** Stores GitHub usernames and Personal Access Tokens encrypted with AES-256 via `gpg`. Passes secrets to `git` through ephemeral `GIT_ASKPASS` scripts without touching disk in plaintext.
- **Immutable Version Snapshots:** Reads `CURRENT_VERSION` from `README.md` (e.g., `v2.1.1` -> `v2.1.2`) and creates a sibling snapshot directory (`v2-1-2`) while preserving all previous working versions intact.
- **Dynamic Placeholder Injection:** Automatically replaces `<USER>`, `<USR>`, and `<REPO>` placeholders in `*.user.js` files before pushing.
- **Automated Repo Creation & Changelog Commits:** Creates the public GitHub repository via REST API if missing, extracts the latest version section from `README.md` as the commit message, pushes changes, and tags the release.
- **GUI & Headless CLI Support:** Run interactively with Tkinter (`python3 main.py`) or automate via CLI (`python3 main.py --headless --project clara`).

## Version History

### v1.3.0
- **Internationalization (`locales/en.json`, `locales/hu.json`, `src/i18n.py`):** Extracted all hardcoded GUI strings into JSON dictionaries, added system locale auto-detection, persistent language storage in `config.json`, and a live `EN`/`HU` toggle button.

### v1.2.0
- **Project Naming (`VERA`):** Rebranded as *Versioned Encrypted Release Automator* and added MIT `LICENSE`.
- **Modular Refactoring (`src/`):** Split monolithic script into dedicated modules (`config_manager.py`, `crypto_auth.py`, `readme_parser.py`, `snapshotter.py`, `github_sync.py`, `gui.py`).
- **Bi-Directional Sync (`Pull`):** Added `git pull --rebase` support to fetch merged Pull Requests from GitHub.
- **Headless CLI Mode:** Added `--headless` and `--project` arguments for terminal and CI automation.

### v1.1.0
- **Immutable Snapshots & Placeholder Injection:** Added automatic sibling directory cloning (`vX-Y-Z`) and `<USER>` / `<REPO>` substitution in `.user.js` files.

### v1.0.0
- **Initial Release:** Basic Tkinter GUI with `config.json` management, GPG credential storage, and GitHub API repository creation.

## License
Distributed under the MIT License. See `LICENSE` for more information.

