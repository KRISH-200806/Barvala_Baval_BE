import json
from functools import lru_cache

from django.conf import settings

SUPPORTED_LANGUAGES = ("en", "gu")


@lru_cache(maxsize=None)
def _load_catalog(language_code: str) -> dict:
    path = settings.BASE_DIR / "translations" / f"{language_code}.json"
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_request_language(request) -> str:
    """Resolve language ('en' or 'gu') from ?language= query param or Accept-Language header."""
    raw = (request.GET.get("language") or "").strip().lower()
    if raw in SUPPORTED_LANGUAGES:
        return raw
    accept_lang = (request.headers.get("Accept-Language") or "").strip().lower()
    if accept_lang:
        for token in accept_lang.split(","):
            code = token.split(";", 1)[0].strip().split("-", 1)[0]
            if code in SUPPORTED_LANGUAGES:
                return code
    return "en"


def get_translations(request) -> dict:
    return _load_catalog(get_request_language(request))
