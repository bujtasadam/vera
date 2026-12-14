# Layered Localization & AI Profile

VERA uses a cascading dictionary architecture (`src/locales_code/`) with automatic OS locale detection (`env_detect.py`).

## Layer Resolution Order

When `i18n.t("key", **kwargs)` is called, layers are merged from lowest to highest priority (falling back to `en` if a key is missing):

1. `locales/global.json` — Language-agnostic symbols and constants.
2. `locales/<lang>/<lang>-common.json` — Shared strings across GUI and CLI.
3. `locales/<lang>/<lang>-ui.json` or `<lang>-cli.json` — Channel-specific messages.
4. `locales/<lang>/<lang>-dialect.json` — Regional overrides (e.g., `hu_HU`, `en_GB`).
5. `locales/<lang>/<lang>-style.json` — Tone overrides and declarative rules (e.g., `replace_suffix`).
6. **Optional Post-Processing Driver** — `src/locales_code/drivers/<lang>.py` (`postprocess(text, key=..., _rules=..., **kwargs)`), loaded via `importlib` when `"use_driver": true`.

## AI-Friendly Locale (`locales/ai/`)

For LLM agents and automated pipelines, set `"language": "ai"` in `config-*.json`:

- **`"style": "compact"`:** Inherits English keys dynamically, strips ASCII decorations (`[+]`, `[*]`), emojis, and English stopwords for ~60–80% fewer tokens.
- **`"style": "kv"`:** Emits canonical single-line key-value records (`dlg_push_done name=vera ver=v1.23.1`).

## Adding a New Human Language

1. Create `locales/<code>/` (e.g., `locales/de/`) with `de-common.json`, `de-ui.json`, and `de-cli.json`.
2. Any untranslated keys automatically fall back to `locales/en/`.
3. Optionally create `src/locales_code/drivers/de.py` and set `"use_driver": true` in `de-style.json` for grammar rules.

