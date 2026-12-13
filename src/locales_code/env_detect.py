import locale


def detect_environment_locale() -> dict[str, str]:
    try:
        locale.setlocale(locale.LC_ALL, "")
    except locale.Error:
        pass

    loc_name = locale.getlocale()[0] or ""
    parts = loc_name.replace("-", "_").split("_")
    lang = parts[0][:2].lower() if parts and parts[0] else "en"
    dialect = f"{lang}_{parts[1].upper()}" if len(parts) > 1 and parts[1] else lang

    conv = locale.localeconv()
    currency = (conv.get("int_curr_symbol") or conv.get("currency_symbol") or "").strip() or "EUR"
    decimal_sep = conv.get("decimal_point") or "."
    thousands_sep = conv.get("thousands_sep") or ""

    date_fmt = locale.nl_langinfo(locale.D_FMT) if hasattr(locale, "D_FMT") else "%Y-%m-%d"
    time_fmt = locale.nl_langinfo(locale.T_FMT) if hasattr(locale, "T_FMT") else "%H:%M:%S"
    clock_mode = "12h" if "%I" in time_fmt or "%p" in time_fmt else "24h"

    return {
        "language": lang,
        "dialect": dialect,
        "style": "default",
        "currency": currency,
        "date_format": date_fmt,
        "time_format": time_fmt,
        "clock_mode": clock_mode,
        "decimal_sep": decimal_sep,
        "thousands_sep": thousands_sep,
    }

