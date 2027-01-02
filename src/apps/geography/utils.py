from bson import ObjectId
from django.conf import settings


def get_allowed_village_name() -> str:
    return (getattr(settings, "ALLOWED_VILLAGE_NAME", "") or "").strip()


def resolve_geography(model, raw_id, **scope):
    """Resolve a geography model instance by ObjectId or 1-based positional integer ID."""
    if raw_id is None:
        return None
    raw = str(raw_id).strip()
    if not raw:
        return None
    if ObjectId.is_valid(raw):
        return model.objects.filter(pk=raw, **scope).first()
    if raw.isdigit():
        idx = int(raw)
        if idx < 1:
            return None
        obj = model.objects.order_by("id")[idx - 1 : idx].first()
        if obj and (not scope or all(getattr(obj, f"{k}_id", getattr(obj, k, None)) == v.pk for k, v in scope.items())):
            return obj
        if scope:
            return model.objects.filter(**scope).order_by("id")[idx - 1 : idx].first()
    return None
