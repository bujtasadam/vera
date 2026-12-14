# Headless CLI & Automation Guide

VERA supports full terminal and CI/agent execution without starting the Tkinter GUI.

## Basic Usage

Run VERA from the directory containing your active `config-*.json` file:

```bash
printf '%s\n' "\$GPG_PASSPHRASE" | python3 main.py \
  --headless \
  --project vera \
  --action push \
  --passphrase-stdin
```

## Command-Line Flags

<!-- AUTO-REF:CLI:START -->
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
<!-- AUTO-REF:CLI:END -->

## Passphrase Resolution Priority

When `--headless` is active, VERA resolves the GPG master passphrase in the following order:

1. `--passphrase-stdin` (safest: never appears in `ps` or `/proc/<pid>/environ`)
2. `--passphrase-file <path>`
3. `VERA_PASSPHRASE` environment variable
4. Interactive terminal prompt (`getpass`)

## Exit Codes

- `0`: Operation completed successfully.
- `1`: Configuration missing/invalid, authentication failed, remote branch ahead, or VCS/API error (`[ERROR]` printed to `stderr`).

