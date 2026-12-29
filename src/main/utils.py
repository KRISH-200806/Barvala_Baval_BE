from pathlib import Path

from django.conf import settings
from PIL import Image, ImageOps


def get_full_media_url(file_field_or_url, request=None) -> str:
    """
    Return full URL for a media file or URL string.
    Uses settings.BASE_URL if configured, otherwise falls back to request.build_absolute_uri().
    """
    if not file_field_or_url:
        return ""

    if hasattr(file_field_or_url, "url"):
        try:
            url_str = file_field_or_url.url
        except ValueError:
            return ""
    else:
        url_str = str(file_field_or_url)

    if not url_str:
        return ""

    # If already a full http/https URL, return as is
    if url_str.startswith("http://") or url_str.startswith("https://"):
        return url_str

    base_url = getattr(settings, "BASE_URL", "").rstrip("/")
    rel_path = url_str if url_str.startswith("/") else f"/{url_str}"

    if base_url:
        return f"{base_url}{rel_path}"
    elif request:
        return request.build_absolute_uri(rel_path)

    return rel_path


def get_thumbnail_url(file_field_or_url, size: tuple[int, int] = (128, 128), request=None) -> str:
    """Return URL for a cached JPEG thumbnail variant, falling back to full media URL."""
    if not file_field_or_url or not hasattr(file_field_or_url, "path"):
        return get_full_media_url(file_field_or_url, request)

    try:
        src_path = Path(file_field_or_url.path)
        if not src_path.is_file():
            return get_full_media_url(file_field_or_url, request)

        w, h = size
        thumb_name = f"{src_path.stem}_{w}x{h}.jpg"
        thumb_path = src_path.parent / "thumbs" / thumb_name
        if not thumb_path.is_file():
            thumb_path.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(src_path) as img:
                img = ImageOps.exif_transpose(img).convert("RGB")
                img.thumbnail(size, Image.Resampling.LANCZOS)
                img.save(thumb_path, format="JPEG", quality=82, optimize=True)

        media_root = Path(settings.MEDIA_ROOT)
        rel_thumb = thumb_path.relative_to(media_root).as_posix()
        media_url = settings.MEDIA_URL.rstrip("/")
        return get_full_media_url(f"{media_url}/{rel_thumb}", request)
    except Exception:
        return get_full_media_url(file_field_or_url, request)
