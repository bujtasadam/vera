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

| Flag | Required | Description |
| :--- | :---: | :--- |
| `--headless` | Yes (CLI) | Runs VERA in non-interactive terminal mode. |
| `--project <name>` | Yes (CLI) | Target project name matching `projec-name` in `config-*.json`. |
| `--action <push\|pull>` | No | Release action (`push` by default, or `pull` to fetch remote changes). |
| `--version <vX.Y.Z>` | No | New version tag to record in `CHANGELOG.md` and create a snapshot for. |
| `--notes "<text>"` | No | Inline release notes text for the new version. |
| `--notes-file <path>` | No | Path to a Markdown or plain-text file containing release notes. |
| `--contacts <a,b,c>` | No | Comma-separated maintainer names formatted as `a, b and c` for `<USER>`. |
| `--passphrase-stdin` | Recommended | Reads the GPG passphrase from standard input (`stdin`). |
| `--passphrase-file <path>` | Optional | Reads the first line of a restricted-permission file (`chmod 600`) as passphrase. |

## Passphrase Resolution Priority

When `--headless` is active, VERA resolves the GPG master passphrase in the following order:

1. `--passphrase-stdin` (safest: never appears in `ps` or `/proc/<pid>/environ`)
2. `--passphrase-file <path>`
3. `VERA_PASSPHRASE` environment variable
4. Interactive terminal prompt (`getpass`)

## Exit Codes

- `0`: Operation completed successfully.
- `1`: Configuration missing/invalid, authentication failed, remote branch ahead, or VCS/API error (`[ERROR]` printed to `stderr`).

