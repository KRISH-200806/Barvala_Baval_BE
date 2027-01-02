import hashlib
import json

from django.core.cache import cache
from rest_framework.response import Response


def etag_json_response(request, payload: dict, *, cache_control: str = "no-cache", max_age: int | None = None, public: bool = True):
    """Return JSON Response with ETag / 304 support and explicit Cache-Control."""
    etag = f'"{hashlib.md5(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()}"'
    if request.headers.get("If-None-Match") == etag:
        response = Response(status=304)
    else:
        response = Response(payload)

    if max_age is not None:
        directive = "public" if public else "private"
        response["Cache-Control"] = f"{directive}, max-age={max_age}"
    else:
        response["Cache-Control"] = cache_control
    response["ETag"] = etag
    return response


def cached_json_response(request, *, cache_key: str, max_age: int, builder, public: bool = True):
    """Return a cached JSON Response with Cache-Control and ETag support."""
    payload = cache.get(cache_key)
    if payload is None:
        payload = builder()
        if payload.get("status", True):
            cache.set(cache_key, payload, timeout=max_age)

    return etag_json_response(request, payload, max_age=max_age, public=public)


def invalidate_cache_keys(*keys: str) -> None:
    cache.delete_many(list(keys))
