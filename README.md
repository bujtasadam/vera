# VERA — Versioned Encrypted Release Automator

VERA is a zero-dependency Python desktop and CLI tool for solo developers and AI agents who manage project releases in versioned folders (`v1-0-0`, `v1-1-0`, ...) and want safe, repeatable publishing without complex CI/CD pipelines.

## Key Capabilities

- **Versioned Snapshots & Safe Sync:** Builds clean `vX-Y-Z` snapshots, injects placeholders, checks if the remote branch is ahead, and pushes safely using `--force-with-lease`.
- **Automated Documentation:** Migrates legacy `README.md` histories into a semantically sorted `CHANGELOG.md`, populates missing community health files, and generates an AI-first `llms.txt` map on every release.
- **Encrypted Credentials:** Stores repository tokens in AES-256 GPG-encrypted `.credentials.gpg` files with cross-platform `GIT_ASKPASS` helpers and `stdin`/file passphrase support.
- **Data-Driven Plugins:** Decouples hosting platforms, VCS commands, ignore rules, themes, and layered locales into external declarative files.

## Requirements

- **Python:** 3.10+ (standard library only)
- **System Tools:** `git` and `gpg` available in `PATH`

## Quick Start

```bash
# Launch GUI
python3 main.py

# Run headless release via stdin passphrase
printf '%s\n' "$GPG_PASSPHRASE" | python3 main.py \
  --headless \
  --project vera \
  --action push \
  --passphrase-stdin
```

## Documentation

- **[Headless CLI & Automation Guide](docs/CLI.md)** — Flags, passphrase resolution order, and exit codes.
- **[Custom Tcl/ttk Themes](docs/THEMES.md)** — Creating `.tcl` themes, sandbox validation, and Classic log mode.
- **[Layered Localization & AI Profile](docs/LOCALIZATION.md)** — Cascading dictionaries, optional drivers, and low-token `ai` modes (`compact` / `kv`).
- **[Architecture Overview](docs/ARCHITECTURE.md)** — Data-driven module map and release pipeline diagrams.
- **[AI Agent Map (`llms.txt`)](llms.txt)** — Auto-generated single-file context map for LLM agents.
- **[Auto-Generated Technical Reference](docs/REFERENCE.md)** — Live CLI flags and configuration schema tables generated from source.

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
│   ├── readme.json
│   └── reference.json
├── docs/
│   ├── ARCHITECTURE.md
│   ├── CLI.md
│   ├── LOCALIZATION.md
│   ├── reference.json
│   └── THEMES.md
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
│   │   ├── readme_processor.py
│   │   └── reference_generator.py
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

