# 08 — Folder Structure

## Per-app layout

```
<app_name>/
├── __init__.py
├── apps.py
├── admin.py
├── urls.py
├── models/  (or models.py if small)
├── views/   (or views.py if small)
├── services/
├── serializers/  (or same file as view — see rule below)
├── migrations/
├── management/commands/
├── exceptions.py
└── permissions.py
```

Tests live under top-level `tests/system/<app_name>/` mirroring the app structure 1:1 — not inside the app itself.

## Hard rules

- Views: class-based only, name `VerbNounView`, one per file, file name `verb_noun.py`, flat `views/` (no nesting).
- Services: one action per file `verb_noun.py`, flat `services/`, pure functions, kwarg-only args, no HTTP/Request objects, no `get_object_or_404`.
- Serializers: defined in the same file as the view that uses them. Naming: `CreateXRequestSerializer` / `...ResponseSerializer` / `XListSerializer` / `XDetailSerializer`.
- Models: FK targets in quotes, no business logic on the model, enums nested inside the model class, `AmountField` (see `main/fields.py`) for money, never set `Meta.ordering`.
- A model change and its migration go in a single commit.

See `apps/users/` for a reference implementation of every rule above.
