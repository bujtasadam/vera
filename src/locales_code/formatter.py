import importlib
from typing import Any

def apply_style_rules(text: str, rules: dict[str, Any]) -> str:
    rep_suffix = rules.get("replace_suffix")
    if isinstance(rep_suffix, dict):
        src = rep_suffix.get("from", "")
        dst = rep_suffix.get("to", "")
        if src and text.endswith(src):
            text = text[: -len(src)] + dst
    return text

def apply_optional_driver(
    lang: str,
    use_driver: bool,
    text: str,
    key: str,
    kwargs: dict[str, Any],
    style_rules: dict[str, Any],
) -> str:
    if not use_driver:
        return text
    try:
        mod = importlib.import_module(f"src.locales_code.drivers.{lang}")
    except ModuleNotFoundError:
        return text
    fn = getattr(mod, "postprocess", None)
    if callable(fn):
        return fn(text, key=key, _rules=style_rules, **kwargs)
    return text

def format_message(
    template: str,
    key: str,
    kwargs: dict[str, Any],
    style_rules: dict[str, Any],
    lang: str,
    use_driver: bool,
) -> str:
    text = template.format(**kwargs) if kwargs else template
    text = apply_style_rules(text, style_rules)
    return apply_optional_driver(lang, use_driver, text, key, kwargs, style_rules)

