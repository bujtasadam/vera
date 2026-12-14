# VERA — Versioned Encrypted Release Automator

VERA is a zero-dependency Python desktop and CLI tool designed for solo and home developers who manage project versions in side-by-side folders (`v1-0-0`, `v1-1-0`, ...) and want safe, reproducible releases without complex CI/CD setups.

## Features

- **Versioned Snapshot Releases:** Automatically creates or updates clean version snapshot folders (`vX-Y-Z`), injects `<USER>`, `<REPO>`, and `<PROJECT_STRUCTURE>` placeholders, and syncs releases via modular VCS and hosting platform drivers.
- **Automated Changelog Management:** Extracts legacy release notes from `README.md` when present and merges entries into a semantically sorted `CHANGELOG.md` (`v1.10.0` > `v1.9.0`), with inline release note entry in the UI and CLI.
- **Encrypted Credential Storage:** Stores repository credentials in AES-256 GPG-encrypted `.credentials.gpg` files with double-entry confirmation on setup and short-lived, cross-platform `GIT_ASKPASS` helpers (`.sh` and `.bat`).
- **Safe Remote Sync:** Uses `--force-with-lease`, checks whether the remote branch is ahead (`HEAD..origin/main`), and prevents silent tag overwrites on differing commits.
- **Built-In Secret & Ignore Filtering:** Automatically excludes sensitive files (`.env*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.credentials.gpg`, `config*.json`) using declarative `snapshotter/*.json` rules and optional per-project `.veraignore` files.
- **Community Standards Automation:** Populates missing repository health files (`CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `SECURITY.md`, `ACCESSIBILITY.md`, `PULL_REQUEST_TEMPLATE.md`, and `ISSUE_TEMPLATE/`) with automatic maintainer resolution.
- **Layered Localization & AI Mode:** Supports environment locale detection, layered dictionaries (`global`, `common`, `ui`/`cli`, `dialect`, `style`), optional language drivers (`hu` article agreement), and a token-efficient `ai` locale (`compact` and `kv` modes).
- **Sandboxed Tcl/ttk Themes:** Includes `vera_light` and `vera_dark` themes, safe sandbox validation for custom `.tcl` themes in `themes/`, themed modal dialogs, and a `Classic: ON/OFF` operation log toggle.
- **Headless CLI Mode:** Supports full terminal and automation workflows with `--headless`, `--project`, `--action`, `--version`, `--notes`, `--notes-file`, and `--contacts`.

## Requirements

- **Python:** 3.10+ (standard library only — `tkinter`, `json`, `urllib`, `importlib`, `subprocess`)
- **System Tools:** `git` and `gpg` available in `PATH`

## Quick Start

### GUI Mode

```bash
python3 main.py
```

1. On first launch, import an existing `config-*.json` or create a new configuration and add your first project (`project-name`, `project-loc`, `project-c`, hosting platform, VCS, and visibility).
2. Enter your repository username, Personal Access Token (confirmed twice), and GPG master passphrase (confirmed twice).
3. Optionally enter a new version (e.g., `v1.23.0`) and release notes in the bottom panel, then click **Create / Push Release**.

### Headless CLI Mode

```bash
VERA_PASSPHRASE="your-gpg-passphrase" python3 main.py \
  --headless \
  --project vera \
  --action push \
  --version v1.23.0 \
  --notes-file release_notes.txt \
  --contacts alice,bob
```

Pull remote changes in headless mode:

```bash
VERA_PASSPHRASE="your-gpg-passphrase" python3 main.py \
  --headless \
  --project vera \
  --action pull
```

## Customization

- **Custom Themes (`themes/`):** Drop valid `ttk` `.tcl` theme files (defining `ttk::style theme create <filename>`) into `themes/`. VERA validates them in an isolated Tcl sandbox before loading.
- **Per-Project Ignores (`.veraignore`):** Place a `.veraignore` file in your project root using gitignore-style filename patterns (one per line, `#` for comments) to exclude extra local files from snapshots and `<PROJECT_STRUCTURE>`.
- **Placeholders (`placeholders.json`):** Customize file patterns and mappings for `<USER>`, `<REPO>`, and `<PROJECT_STRUCTURE>`. Wrap placeholders in backticks or prefix with `\` to keep them literal.
- **AI Locale Profile:** Set `"language": "ai"` and `"style": "compact"` (or `"kv"`) in `config-*.json` for low-token output suited for LLM agents.

## Security Notes

- **Sensitive File Exclusions:** VERA excludes `config*.json`, `.env*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, and `*.credentials.gpg` during snapshotting and staging builds, though maintaining a project-level `.gitignore` is still recommended.
- **Headless Passphrase Handling:** `VERA_PASSPHRASE` avoids interactive GPG prompts in automation; ensure environment variables are scoped securely on shared systems.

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
│   ├── llms.json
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
│   │   ├── __init__.py
│   │   ├── changelog_processor.py
│   │   ├── llms_generator.py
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
├── llms.txt
├── main.py
├── placeholders.json
├── PULL_REQUEST_TEMPLATE.md
├── README.md
└── SECURITY.md
```

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for the full release history.

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

