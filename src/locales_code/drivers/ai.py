import re
from typing import Any

_PREFIX_DECOR_RE = re.compile(r"^\s*\[[+*=!]]\s*")
_NON_ASCII_SYMBOL_RE = re.compile(r"[^\x20-\x7E\n]")
_STOPWORDS = frozenset(
    {
        "a",
        "an",
        "are",
        "been",
        "for",
        "from",
        "has",
        "have",
        "in",
        "is",
        "now",
        "of",
        "on",
        "please",
        "successfully",
        "the",
        "to",
        "was",
        "were",
        "yet",
    }
)
_WORD_RE = re.compile(r"[A-Za-z0-9_./:-]+")
_MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")

def _format_kv_value(val: Any) -> str:
    raw = " ".join(str(val).splitlines()).strip()
    if not raw:
        return '""'
    if any(ch.isspace() or ch == "=" for ch in raw):
        escaped = raw.replace('"', '\\"')
        return f'"{escaped}"'
    return raw

def _to_kv(key: str, kwargs: dict[str, Any], fallback_text: str) -> str:
    base = key or _to_compact(fallback_text)
    if not kwargs:
        return base
    pairs = " ".join(f"{k}={_format_kv_value(v)}" for k, v in kwargs.items())
    return f"{base} {pairs}"

def _to_compact(text: str) -> str:
    lines: list[str] = []
    for line in text.splitlines():
        cleaned = _PREFIX_DECOR_RE.sub("", line)
        cleaned = _NON_ASCII_SYMBOL_RE.sub("", cleaned).strip()
        if not cleaned:
            continue
        tokens = _WORD_RE.findall(cleaned)
        kept = [tok for tok in tokens if tok.lower() not in _STOPWORDS]
        compact_line = " ".join(kept) if kept else cleaned
        compact_line = _MULTI_SPACE_RE.sub(" ", compact_line).strip()
        if compact_line:
            lines.append(compact_line)
    return "; ".join(lines) if lines else text.strip()

def postprocess(
    text: str,
    key: str = "",
    _rules: dict[str, Any] | None = None,
    **kwargs: Any,
) -> str:
    mode = (_rules or {}).get("ai_mode", "compact")
    if mode == "kv":
        return _to_kv(key, kwargs, text)
    return _to_compact(text)

