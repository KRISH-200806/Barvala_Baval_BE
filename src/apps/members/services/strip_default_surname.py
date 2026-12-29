import re

from django.conf import settings


def strip_default_surname(name: str, *, is_gujarati: bool = False) -> str:
    """Removes the community's default surname from a submitted name, if present.

    Simplified from the reference implementation: matches the configured surname
    exactly (case-insensitive for English), not a curated list of misspellings —
    we don't have real-world typo data for DEFAULT_SURNAME_EN/GU yet.
    """
    if not name:
        return name

    surname = settings.DEFAULT_SURNAME_GU if is_gujarati else settings.DEFAULT_SURNAME_EN
    if not surname:
        return name
    if is_gujarati:
        cleaned = name.replace(surname, "")
    else:
        pattern = re.compile(r"\b" + re.escape(surname) + r"\b", re.IGNORECASE)
        cleaned = pattern.sub("", name)

    return " ".join(cleaned.split()).strip()
