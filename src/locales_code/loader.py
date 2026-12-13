import json
from pathlib import Path
from typing import Any


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def list_languages(locales_dir: Path) -> list[str]:
    if not locales_dir.exists():
        return []
    langs = [
        p.name.lower()
        for p in sorted(locales_dir.iterdir())
        if p.is_dir() and any(p.glob(f"{p.name.lower()}-*.json"))
    ]
    return langs


def load_layered_bundle(
    locales_dir: Path,
    lang: str,
    channel: str = "ui",
    dialect: str | None = None,
    style: str | None = None,
) -> tuple[dict[str, str], dict[str, Any], bool]:
    merged: dict[str, str] = {}
    style_rules: dict[str, Any] = {}
    use_driver = False

    # 1. Globális, nyelven átívelő szótár
    for k, v in _read_json(locales_dir / "global.json").items():
        if isinstance(v, str):
            merged[k] = v

    lang_dir = locales_dir / lang
    if not lang_dir.exists():
        return merged, style_rules, use_driver

    # 2. Közös alapréteg
    common_data = _read_json(lang_dir / f"{lang}-common.json")
    if common_data.get("use_driver") is True:
        use_driver = True
    for k, v in common_data.items():
        if isinstance(v, str):
            merged[k] = v

    # 3. Csatornaréteg (ui vagy cli)
    chan_key = "cli" if channel == "cli" else "ui"
    for k, v in _read_json(lang_dir / f"{lang}-{chan_key}.json").items():
        if isinstance(v, str):
            merged[k] = v

    # 4. Dialektusréteg
    dialect_data = _read_json(lang_dir / f"{lang}-dialect.json")
    dialects_map = dialect_data.get("dialects", {})
    selected_dialect = dialects_map.get(dialect or "default") or dialects_map.get("default") or {}
    if isinstance(selected_dialect, dict):
        for k, v in selected_dialect.items():
            if isinstance(v, str):
                merged[k] = v

    # 5. Stílusréteg
    style_data = _read_json(lang_dir / f"{lang}-style.json")
    if style_data.get("use_driver") is True:
        use_driver = True
    styles_map = style_data.get("styles", {})
    selected_style = styles_map.get(style or "default") or styles_map.get("default") or {}
    if isinstance(selected_style, dict):
        for k, v in selected_style.get("overrides", {}).items():
            if isinstance(v, str):
                merged[k] = v
        rules = selected_style.get("rules", {})
        if isinstance(rules, dict):
            style_rules = rules

    return merged, style_rules, use_driver

