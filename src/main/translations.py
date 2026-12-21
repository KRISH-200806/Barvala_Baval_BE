import json
from functools import lru_cache

from django.conf import settings


@lru_cache(maxsize=None)
def _load_catalog(language_code: str) -> dict:
    path = settings.BASE_DIR / "translations" / f"{language_code}.json"
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_translations(request) -> dict:
    language = request.GET.get("language", "en")
    return _load_catalog(language)
