from datetime import datetime
from pathlib import Path
from typing import Any

from .env_detect import detect_environment_locale
from .formatter import format_message
from .loader import list_languages, load_layered_bundle


class LocaleEngine:
    def __init__(
        self,
        locales_dir: Path,
        saved_lang: str | None = None,
        channel: str = "ui",
        dialect: str | None = None,
        style: str | None = None,
    ):
        self.locales_dir = locales_dir
        self.channel = channel
        self.env_defaults = detect_environment_locale()
        self.supported = list_languages(locales_dir) or ["en"]

        env_lang = self.env_defaults["language"]
        if saved_lang and saved_lang in self.supported:
            self.lang = saved_lang
        elif env_lang in self.supported:
            self.lang = env_lang
        else:
            self.lang = self.supported[0]

        self.dialect = dialect or self.env_defaults["dialect"]
        self.style = style or self.env_defaults["style"]

        self._messages: dict[str, str] = {}
        self._fallback: dict[str, str] = {}
        self._style_rules: dict[str, Any] = {}
        self._use_driver = False
        self.reload()

    def reload(self) -> None:
        self._messages, self._style_rules, self._use_driver = load_layered_bundle(
            self.locales_dir,
            lang=self.lang,
            channel=self.channel,
            dialect=self.dialect,
            style=self.style,
        )
        self._fallback, _, _ = load_layered_bundle(
            self.locales_dir,
            lang="en",
            channel=self.channel,
            dialect="default",
            style="default",
        )

    def toggle(self) -> str:
        if not self.supported:
            return self.lang
        if self.lang not in self.supported:
            self.lang = self.supported[0]
        else:
            idx = (self.supported.index(self.lang) + 1) % len(self.supported)
            self.lang = self.supported[idx]
        self.reload()
        return self.lang

    def format_number(self, value: float, decimals: int = 2) -> str:
        raw = f"{value:,.{decimals}f}"
        tmp = raw.replace(",", "{TH}").replace(".", "{DC}")
        return tmp.replace("{TH}", self.env_defaults["thousands_sep"]).replace(
            "{DC}", self.env_defaults["decimal_sep"]
        )

    def format_datetime(self, dt: datetime) -> str:
        return dt.strftime(f"{self.env_defaults['date_format']} {self.env_defaults['time_format']}")

    def t(self, key: str, **kwargs: Any) -> str:
        template = self._messages.get(key)
        if template is None:
            template = self._fallback.get(key, key)
        return format_message(template, key, kwargs, self._style_rules, self.lang, self._use_driver)

