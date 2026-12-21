# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

- **Optional Pre-Push Checks (`src/pre_push_checks.py`, `src/release_workflow.py`):** Configurable checks before push (Python syntax, JSON validity, custom commands), off by default, legacy mode unchanged. Motivated by a silent syntax error breaking a website sign-in.

## [v1.25.0] - 2026-12-14

- **Auto-Reference Documentation Engine (`doc_clean/reference.json`, `src/doc_clean_code/reference_generator.py`, `src/release_workflow.py`, `docs/REFERENCE.md`):** Added automated generation of Markdown reference tables from `main.py` `argparse` definitions and `config_schema/default.json` on every release, with inline marker updates for `docs/CLI.md` and `docs/ARCHITECTURE.md`.

## [v1.24.0] - 2026-12-14

- **Diátaxis Documentation Suite & Mermaid Diagrams (`docs/`, `README.md`):** Reorganized project documentation into dedicated guides (`docs/CLI.md`, `docs/THEMES.md`, `docs/LOCALIZATION.md`, `docs/ARCHITECTURE.md`) with Mermaid architecture and sequence diagrams, streamlining `README.md` as a concise entry point.

## [v1.23.1] - 2026-12-14

- **Safer Headless Passphrase Input (`main.py`, `doc_clean/llms.json`):** Added `--passphrase-stdin` and `--passphrase-file` flags for headless automation so AI agents and scripts can pass GPG passphrases without exposing them in process environment variables, and updated `llms.txt` guidance accordingly.

## [v1.23.0] - 2026-12-14

- **AI-First `llms.txt` Generator (`doc_clean/llms.json`, `src/doc_clean_code/llms_generator.py`, `src/release_workflow.py`):** Added automated generation of a standardized, agent-friendly `llms.txt` project map on every release, extracting live CLI flags via AST introspection alongside config schemas, available plugins/themes/locales, and repository structure.

## [v1.22.2] - 2026-12-14

- Updated README.md to reflect the modular data-driven architecture, CLI flags, themes, and customization options.

## [v1.22.1] - 2026-12-13

- **Community Standards Placeholders & Maintainer Selection (`community_standards/templates/`, `src/release_workflow.py`, `src/ui/dialogs.py`, `src/code_hosting_platform_code/github_sync.py`, `src/chpc_sync.py`, `main.py`):** Removed protective backticks around `<USER>` and `<REPO>` in community standard templates, added contributor lookup with a multi-select checkbox dialog (`a, b and c` formatting) when multiple contributors exist, and added `--contacts` support for headless CLI pushes.

## [v1.22.0] - 2026-12-13

- **Automated Community Standards Injection (`community_standards/`, `src/community_standards.py`, `src/release_workflow.py`, `placeholders.json`):** Added platform-driven community standard templates (`CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `SECURITY.md`, `ACCESSIBILITY.md`, `PULL_REQUEST_TEMPLATE.md`, and `ISSUE_TEMPLATE/`) copied into staging when missing, defaulting to the repository root with configurable per-project `community_standards_dir` overrides and automatic placeholder replacement.

## [v1.21.0] - 2026-12-13

- **Token-Efficient AI Locale Profile & Post-Processing Driver (`locales/ai/`, `src/locales_code/drivers/ai.py`, `src/locales_code/formatter.py`):** Added a minimal `ai` locale inheriting English fallback keys without duplicating dictionaries, supporting selectable `compact` (decorations, emojis, and English stopwords stripped) and `kv` (`<key> k=v`) output modes via style rule forwarding to optional language drivers.

## [v1.20.0] - 2026-12-13

- **Layered Localization Engine, Environment Detection & Optional Language Drivers (`locales/`, `config_schema/default.json`, `src/locales_code/`, `src/config_manager.py`, `main.py`):** Split flat locale dictionaries into layered `global`, `common`, channel (`ui`/`cli`), `dialect`, and `style` files with automatic OS locale detection, schema-driven config defaults, and an optional `importlib`-loaded Hungarian `a`/`az` article post-processing driver (`src/locales_code/drivers/hu.py`).

## [v1.19.0] - 2026-12-13

- **Data-Driven Snapshotter & Tree Exclusions (`snapshotter/`, `src/snapshotter.py`, `src/tree_generator.py`, `src/release_workflow.py`):** Moved hardcoded `.git`, secret, and internal config exclusion rules into declarative `snapshotter-default.json` and `snapshotter-<vcs>.json` specifications with optional per-project `.veraignore` support.

## [v1.18.0] - 2026-12-13

- **Dynamic Convention-Based Driver Loading (`src/chpc_sync.py`, `src/code_hosting_platform_code/`, `src/version_control_system_code/`):** Replaced hardcoded driver imports and registries with runtime `importlib` discovery using standardized `PlatformDriver` and `VcsDriver` class conventions, with full `i18n` error localization.
- **VCS-Agnostic Release Workflow (`src/release_workflow.py`, `src/version_control_system_code/git_driver.py`):** Removed hardcoded `.git` directory handling and vendor defaults from `ReleaseWorkflow`, delegating metadata synchronization dynamically to the active VCS driver via `sync_metadata`.

## [v1.17.0] - 2026-12-12

- **Themed Operation Log with Classic Toggle (`src/ui/log_panel.py`, `themes/*.tcl`, `src/config_manager.py`):** Added a `Classic: ON/OFF` toggle button in the top-left header of the operation log panel so users can switch between the traditional dark terminal view and full active-theme colors, persisting the preference in `config-*.json`.

## [v1.16.0] - 2026-12-12

- **Themed Custom `ttk` Dialogs (`src/ui/dialogs.py`):** Replaced native unstyled `simpledialog` and `messagebox` popups with custom centered `ttk` modal windows that inherit the active `.tcl` theme (`vera_light` / `vera_dark`).
- **Double-Entry Confirmation for New Credentials (`src/ui/auth_prompts.py`):** Added confirmation prompts when setting up a new Personal Access Token and GPG master passphrase to prevent typos during initial credential encryption.

## [v1.15.1] - 2026-12-12

- **Adaptive Theme Button & Styled Dropdown Menu (`src/ui/top_bar.py`, `src/ui/theme_loader.py`):** Kept the one-click light/dark toggle button when only the two default themes are present, switching automatically to the validation dropdown menu when custom or invalid themes are detected, and styled the dropdown menu to match the active theme palette.

## [v1.15.0] - 2026-12-12

- **Sandboxed Tcl Theme Validator (`src/ui/theme_validator.py`):** Added isolated Tcl sandbox validation for custom `.tcl` themes in `themes/`, detecting syntax errors or missing theme declarations before loading and falling back safely to the system default theme if the directory is missing, empty, or corrupted.
- **Dynamic Theme Dropdown & Error Tooltips (`src/ui/top_bar.py`, `src/ui/theme_loader.py`):** Replaced the binary theme toggle with a dynamic dropdown menu listing valid themes in green, invalid themes as disabled red entries with hover error tooltips, and an on-demand theme re-validation trigger.

## [v1.14.1] - 2026-12-12

- **Persistent Theme Selection (`src/config_manager.py`, `src/ui/app_window.py`):** Saved the active UI theme (`vera_light` or `vera_dark`) in `config-*.json` so the chosen appearance persists across sessions.

## [v1.14.0] - 2026-12-12

- **Modular UI Panels (`src/ui/`):** Split the monolithic `app_window.py` into dedicated, single-responsibility `ttk` components (`top_bar.py`, `project_info_panel.py`, `log_panel.py`, `release_notes_panel.py`) coordinated by a lightweight `VeraApp` shell.
- **Native Tcl/ttk Theme Engine (`themes/`, `src/ui/theme_loader.py`):** Externalized all UI styling into standalone Tcl theme files (`vera_light.tcl` and `vera_dark.tcl`) with live light/dark theme switching in the top bar.

## [v1.13.0] - 2026-12-12

- **Automated Changelog Migration & Generation (`doc_clean/`, `src/doc_clean_code/`):** Added rule-driven `ReadmeProcessor` and `ChangelogProcessor` engines to automatically extract legacy version histories from `README.md` and merge them into a semantically sorted `CHANGELOG.md`.
- **Inline Release Notes UI & Headless CLI (`src/ui/app_window.py`, `main.py`):** Added live migration preview status and embedded version/release-notes inputs in the main window, alongside `--version`, `--notes`, and `--notes-file` flags for headless automation.

## [v1.12.0] - 2026-12-12

- **Modular Version Control System (`version_control_system/`, `src/version_control_system_code/`):** Decoupled Git CLI operations from `ChpcSync` into a standalone `GitVcsDriver` backed by a declarative JSON command specification (`version_control_system/git.json`).
- **Per-Project VCS Selection (`src/ui/project_wizard.py`, `src/config_manager.py`, `src/release_workflow.py`):** Added `version_control_system` detection and persistence in `config-*.json`, allowing future VCS engines to plug into the release workflow without modifying core logic.

## [v1.11.0] - 2026-12-12

- **Plugin-Based Code Hosting Architecture (`code_hosting_platform/`, `src/chpc_sync.py`, `src/code_hosting_platform_code/`):** Refactored hardcoded GitHub API logic into a vendor-agnostic `ChpcSync` dispatcher paired with JSON platform specifications (`code_hosting_platform/github.json`) and modular provider drivers (`github_sync.py`), enabling future multi-platform support without modifying core workflows.
- **Externalized Cross-Platform `GIT_ASKPASS` Templates (`code_hosting_platform/askpass/`):** Moved POSIX `.sh` and Windows `.bat` credential helper scripts out of Python string literals into standalone template files with delayed variable expansion (`!GH_TOKEN!`).
- **Private Repository & Platform Selection (`src/ui/project_wizard.py`, `src/config_manager.py`, `src/release_workflow.py`):** Added per-project `code_hosting_platform` selection and `private` visibility prompts during project setup, persisted in `config-*.json`.
- **Safe Git Sync & Tag Protection (`src/chpc_sync.py`):** Replaced blind `--force` pushes with `--force-with-lease`, added pre-push remote ahead detection (`HEAD..origin/main`) to prevent overwriting unpulled commits, and blocked silent tag overwrites on differing commits.
- **In-Place Snapshot Updates & Secret Filtering (`src/snapshotter.py`, `src/release_workflow.py`):** Updated existing version snapshots cleanly while preserving `.git` and `config-*.json`, and enforced built-in exclusion rules for sensitive files (`.env*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.credentials.gpg`) across both snapshots and staging builds.
- **Numeric Version Sorting, Tree Safety & Full Localization (`src/config_locator.py`, `src/tree_generator.py`, `src/crypto_auth.py`, `src/i18n.py`, `src/placeholder_engine.py`, `main.py`):** Fixed semantic numeric sorting for multi-digit version configs (`v1-10-0` after `v1-9-0`), prevented symlink recursion loops, localized GPG errors, fixed empty-locale safety, replaced `lstrip` with `removeprefix`, and hardened headless CLI error handling.

## [v1.10.0] - 2026-12-12

- **Safe Git Push & Tag Protection (`src/github_sync.py`):** Replaced blind `--force` push with `--force-with-lease`, added pre-push remote ahead detection (`HEAD..origin/main`) to prevent overwriting unpulled commits, prevented silent tag overwrites on differing commits, and hardened Windows `.bat` `GIT_ASKPASS` handling with delayed variable expansion.
- **Snapshot Refresh & Secret Filtering (`src/snapshotter.py`):** Updated existing version snapshots in place while preserving `.git` and `config-*.json`, and added built-in exclusion rules for sensitive files (`.env*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.credentials.gpg`).
- **Numeric Version Sorting & Tree Safety (`src/config_locator.py`, `src/tree_generator.py`):** Fixed semantic/numeric sorting for multi-digit version configs (e.g., `v1-10-0` after `v1-9-0`) and prevented infinite recursion on directory symlinks.
- **Full Error Localization & CLI Hardening (`src/crypto_auth.py`, `src/i18n.py`, `src/placeholder_engine.py`, `main.py`):** Localized GPG error messages, fixed empty-locale division safety, replaced `lstrip` with `removeprefix` for placeholder escaping, and unified headless CLI config error handling.

## [v1.9.0] - 2026-12-12

- **Cross-Platform Windows Support (`src/github_sync.py`):** Added native Windows `.bat` `GIT_ASKPASS` credential helper generation alongside POSIX `.sh` scripts, enabling full Linux and Windows compatibility.

## [v1.8.4] - 2026-12-12

- **Minor bug fix:**
- Bug fix create new `config-*.json`.

## [v1.8.3] - 2026-12-12

- **Single-Config Snapshot Cleanup (`src/snapshotter.py`, `src/release_workflow.py`):** Excluded legacy `config-*.json` files from raw directory cloning and ensured only the newly renamed `config-<project>-<start_ver>-<end_ver>.json` file is written to the target version folder.

## [v1.8.2] - 2026-12-12

- **Automatic Config Carry-Over (`src/snapshotter.py`, `src/release_workflow.py`):** Automatically copies and updates `config-<project>-<start_ver>-<end_ver>.json` (along with the updated `project-loc`) into newly created version snapshot directories, keeping manual browsing only for skipped versions.

## [v1.8.0] - 2026-12-12

- **Non-Destructive Staging Build (`src/release_workflow.py`):** Renders placeholders into an ephemeral staging directory prior to `git push`, keeping raw template tags (`<PROJECT_STRUCTURE>`, `<USER>`, `<REPO>`) intact in local working copies.

## [v1.7.1] - 2026-12-12

- **Placeholder Escape Support (`src/placeholder_engine.py`):** Added backslash escaping (`\<TAG>`) so literal placeholder names in documentation are preserved without triggering self-replacement.

## [v1.7.0] - 2026-12-12

- **Data-Driven Placeholder Engine (`placeholders.json`, `src/placeholder_engine.py`, `src/tree_generator.py`):** Replaced hardcoded string substitutions with a JSON-configured resolver registry supporting `<USER>`, `<REPO>`, and automatic ASCII directory tree generation via `<PROJECT_STRUCTURE>`.

## [v1.6.0] - 2026-12-12

- **UI & Workflow Modularization (`src/ui/`, `src/release_workflow.py`):** Split the monolithic GUI into reusable dialog wrappers (`dialogs.py`), credential prompts (`auth_prompts.py`), project setup wizard (`project_wizard.py`), thin main window (`app_window.py`), and a shared `ReleaseWorkflow` orchestrator for GUI and CLI.

## [v1.5.0] - 2026-12-12

- **Versioned Config Locator (`src/config_locator.py`):** Added automatic discovery, browsing/importing of existing configs, and standardized naming (`config-<project>-<start_ver>-<end_ver>.json`).

## [v1.4.0] - 2026-12-12

- **Full Backend Localization:** Moved all hardcoded log and error strings from `github_sync.py` and `snapshotter.py` into `locales/en.json` and `locales/hu.json`.
- **Automatic `LICENSE` Placeholder Replacement:** Extended `Snapshotter` to automatically inject `bujtasadam` into `LICENSE` files alongside `*.user.js` scripts.
- **HTML Error Viewer (`src/error_viewer.py`):** Added automatic browser tab opening when HTTP responses return HTML error pages.

## [v1.3.0] - 2026-12-12

- **Internationalization (`locales/en.json`, `locales/hu.json`, `src/i18n.py`):** Extracted all hardcoded GUI strings into JSON dictionaries, added system locale auto-detection, persistent language storage in `config.json`, and a live `EN`/`HU` toggle button.

## [v1.2.0] - 2026-12-12

- **Project Naming (`VERA`):** Rebranded as *Versioned Encrypted Release Automator* and added MIT `LICENSE`.
- **Modular Refactoring (`src/`):** Split monolithic script into dedicated modules.
- **Bi-Directional Sync (`Pull`):** Added `git pull --rebase` support to fetch merged Pull Requests from GitHub.
- **Headless CLI Mode:** Added `--headless` and `--project` arguments for terminal and CI automation.

## [v1.1.0] - 2026-12-12

- **Immutable Snapshots & Placeholder Injection:** Added automatic sibling directory cloning (`vX-Y-Z`) and `bujtasadam` / `vera` substitution in `.user.js` files.

## [v1.0.0] - 2026-12-12

- **Initial Release:** Basic Tkinter GUI with `config.json` management, GPG credential storage, and GitHub API repository creation.
