# Auto-Generated Technical Reference

This document is automatically generated during release from `main.py` (`argparse`) and `config_schema/default.json`.

## Headless CLI Flags (`main.py`)

| Flag | Required | Description |
| :--- | :---: | :--- |
| `--headless` | Yes (CLI) | Run without GUI in terminal mode |
| `--project` | Yes (CLI) | Project name for headless mode |
| `--action` | No (`push`) | Action in headless mode (choices: `push`, `pull`) |
| `--version` | No | New release version (e.g. v1.23.1) for headless push |
| `--notes` | No | Release notes text for headless push |
| `--notes-file` | No | Path to a text/markdown file containing release notes |
| `--contacts` | No | Comma-separated maintainer names for headless push (e.g. alice,bob) |
| `--passphrase-stdin` | No (`false`) | Read GPG passphrase from standard input (recommended for automation) |
| `--passphrase-file` | No | Read GPG passphrase from a restricted-permission file |

## Configuration Root Keys (`config-*.json`)

| Key | Default | Description |
| :--- | :--- | :--- |
| `language` | `null` | Active locale code (e.g. `hu`, `en`, `ai`) or `null` for OS auto-detect. |
| `dialect` | `null` | Regional dialect override (e.g. `hu_HU`, `en_GB`) or `default`. |
| `style` | `null` | Tone/style preset (e.g. `default`, `friendly`, `cat`, `compact`, `kv`). |
| `theme` | `"vera_light"` | Active Tcl/ttk theme stem from `themes/` (e.g. `vera_light`, `vera_dark`). |
| `log_classic` | `true` | When `true`, keeps the operation log in classic dark terminal colors. |
| `projects` | `[]` | List of managed project definitions. |

## Project Entry Keys (`projects[]`)

| Logical Field | JSON Key | Default / Required | Description |
| :--- | :--- | :---: | :--- |
| `name` | `projec-name` | Required | Project and remote repository identifier. |
| `loc` | `project-loc` | Required | Local filesystem path to the active project or latest version snapshot. |
| `cred_path` | `project-c` | Required | Path to the AES-256 GPG-encrypted credentials file (`.credentials.gpg`). |
| `code_hosting_platform` | `code_hosting_platform` | `null` | Target hosting provider matching `code_hosting_platform/<vendor>.json`. |
| `version_control_system` | `version_control_system` | `null` | Target VCS driver matching `version_control_system/<vcs>.json`. |
| `private` | `private` | `false` | Creates the remote repository as private when `true`. |
