import re
from typing import Any

_VOWELS = frozenset("aáeéiíoóöőuúüű")
_LEADING_DIGITS_VOWEL = ("1", "5")
_ARTICLE_PATTERN = re.compile(r"\b([aA])(z?)\s+(['\"„”«»(\[]*)([^\s'\"„”«»)\]]+)")


def _starts_with_vowel_sound(word: str) -> bool:
    clean = word.lstrip("._-").lower()
    if not clean:
        return False
    if clean[0] in _VOWELS:
        return True
    if clean[0].isdigit():
        return clean[0] in _LEADING_DIGITS_VOWEL
    return False


def _replace_article(match: re.Match[str]) -> str:
    raw_a = match.group(1)
    quote_prefix = match.group(3)
    next_word = match.group(4)

    article = f"{raw_a}z" if _starts_with_vowel_sound(next_word) else raw_a
    return f"{article} {quote_prefix}{next_word}"


def postprocess(text: str, key: str = "", **kwargs: Any) -> str:
    return _ARTICLE_PATTERN.sub(_replace_article, text)

