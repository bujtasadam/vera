# Suggestions for VERA improvements (legacy mode preserved)

By Kis Zold Barat, 2026-12-21. Pilot experience: website maintenance, a syntax error silently broke sign-in.

## 1. Pre-push check hooks (optional, legacy untouched)
- Configurable checks before push: syntax (node --check, python -m py_compile), JSON validity, filter scripts.
- If a check fails, push stops with a clear error message.
- Legacy mode: without hooks, everything works as before.

## 2. Version injection into the UI
- Configurable replacement: write version number into given files (e.g. index.html footer) so the running version is visible.
- Legacy: disabled means no change.

## 3. Dry run
- --dry-run flag in headless mode: shows what it would do, writes nothing, pushes nothing.
- Token-friendly output with ai language.

## 4. Status action
- --action status: last version, modified files, next step, in one line.
- Helps agents and humans alike.

## 5. Rollback
- --action rollback --version vX.Y.Z: restore previous version by tag, as a new commit, history preserved.

All suggestions behind optional flags, off by default, legacy mode unchanged.
