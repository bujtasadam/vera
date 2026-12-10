import json
import locale
from pathlib import Path


class I18n:
    def __init__(self, locales_dir: Path, saved_lang: str | None = None):
        self.locales_dir = locales_dir
        self.dictionaries: dict[str, dict[str, str]] = {}
        for file in sorted(locales_dir.glob("*.json")):
            self.dictionaries[file.stem.lower()] = json.loads(file.read_text(encoding="utf-8"))

        self.supported = list(self.dictionaries.keys()) or ["en"]
        self.lang = self._detect(saved_lang)

    def _detect(self, saved_lang: str | None) -> str:
        if saved_lang and saved_lang in self.supported:
            return saved_lang
        sys_lang = (locale.getlocale()[0] or "en")[:2].lower()
        return sys_lang if sys_lang in self.supported else "en"

    def toggle(self) -> str:
        idx = (self.supported.index(self.lang) + 1) % len(self.supported)
        self.lang = self.supported[idx]
        return self.lang

    def t(self, key: str, **kwargs) -> str:
        text = self.dictionaries.get(self.lang, {}).get(key)
        if text is None:
            text = self.dictionaries.get("en", {}).get(key, key)
        return text.format(**kwargs) if kwargs else text

