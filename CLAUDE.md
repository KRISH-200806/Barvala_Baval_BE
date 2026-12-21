# Sabhaya-Parivar-Backend

Django 4.2 LTS + DRF backend. Project config package is `main`, never `config`/`core`.

## Layout

- `src/sabhaya_parivar/main/` — settings, urls, celery, asgi/wsgi, middlewares, pagination, exceptions, fields, serializers, responses (`api_response`), translations (`get_translations`), notifications (OneSignal stub).
- `src/sabhaya_parivar/apps/` — domain apps (`apps.users` is the folder-structure reference implementation; the rest are the actual product domain).
- `src/sabhaya_parivar/translations/{en,gu}.json` — flat message catalogs, looked up via `main/translations.get_translations(request)` (`?language=en|gu` query param). `main/middlewares.LanguageMiddleware` activates Django i18n per-request from the same param.
- `tests/system/<app_name>/` — tests mirror app structure 1:1, not inside the app. Authoritative over the conflicting layout described in `docs/conventions/09-testing.md` — see the note at the top of that file.
- `docs/conventions/` — numbered convention docs (00 overview, 01-12 imported from the prior project). Read `08-folder-structure.md` before adding a new app.
- `docs/reference-only/` — carried over from the prior project (fintruck), business-specific (Plaid/banking/journal-entries), not active convention.

## Domain apps (community platform)

Ported from Sabhaya-Parivar-Backend-V2, restructured to match this repo's conventions. Every view returns `{status, message, ...}` via `main/responses.api_response`.

- `apps.geography` — District/SubDistrict/Area (Gujarat govt census hierarchy, seeded from `apps/geography/fixtures/gujarat_geography.json` via `python manage.py load_geography_data`). Public read endpoints under `/api/geography/`.
- `apps.members` — the core domain. `MemberEnglish`/`MemberGujarati` are **parallel per-language records for the same person** (not a translated-fields-on-one-model design) — `MemberGujarati.member` FKs to the canonical `MemberEnglish` row. **JWTs are always issued for the `MemberEnglish` record** regardless of which language the member logged in with (`apps/members/services/authenticate_member.py`) — `MemberJWTAuthentication` (`apps/members/authentication.py`) only ever resolves `request.user` to a `MemberEnglish` instance. Registration strips the community's default surname (`DEFAULT_SURNAME_EN`/`DEFAULT_SURNAME_GU` settings) from submitted names via exact match. Endpoints under `/api/members/`: register/login/logout/approve/pending-approvals/delete-account/forgot-password/verify-otp/reset-password/onesignal/version-control/send-message/unique-registered-locations/profile.
- `apps.business` — MainCategory/SubCategory (seeded from `apps/business/fixtures/business_categories.json` via `load_business_categories`) + `Business` (member-owned directory listings, approval workflow). Under `/api/business/`.
- `apps.events` — FunctionSchedule, Gallery/GalleryImage, Notification (admin-authored records, not push), Announcements (push-broadcasts on create). Under `/api/events/`.
- `apps.gallery` — PublicFolder/PublicImage (Google-Drive-backed public photo galleries) and SnehmilanYear/SnehmilanAsset (community reunion-year photo collections). Under `/api/gallery/`.
- `apps.results` — StudentStandard + UserResult (exam result PDF per member per Snehmilan year). Under `/api/results/`.

### Deferred integrations

- **OneSignal push** (`main/notifications.send_notification`): no-ops (logs only) until `ONESIGNAL_APP_ID`/`ONESIGNAL_API_KEY` env vars are set.
- **Google Drive sync** (`apps/gallery/services/sync_public_folders.py`, client in `apps/gallery/google_drive.py`): raises a clean 400 until `GOOGLE_DRIVE_CREDENTIALS_FILE`/`GOOGLE_DRIVE_TOKEN_FILE` are set. The client's `run_local_server` OAuth consent flow only works interactively on a machine with a browser — run it once locally to mint the token file, then deploy that file.
- **Snehmilan photo scraping**: scrapes images via headless Selenium from a hardcoded Sabhaya-specific URL (`playbook.com/s/sabhayafamily/snehmilan`). `POST /api/gallery/snehmilan/assets/create/` is the manual replacement (add one asset URL per year, idempotent).

### Deliberate deviations from the reference project (security/correctness fixes made during the port, not preserved)

- Passwords are hashed (`django.contrib.auth.hashers`) — the original stored them as plaintext `CharField`.
- `business-approve-decline` and `student-standard-*`/`user-delete-result` now require `IsAdminMember` (`apps/members/permissions.py`) — the original left `ApproveDeclineBusinessView` with no `authentication_classes` at all (anyone, unauthenticated, could approve/decline any business by ID).
- `Business` update/delete now check the requesting member owns the business (or is admin) — the original's delete had no ownership check.
- JWT `user_id` always resolves to `MemberEnglish` (see above) — the original keyed tokens to whichever language table matched login, which several endpoints then silently assumed was always the English PK.
- Function-schedule/gallery/notification "delete" now use HTTP `DELETE`, not `GET` — the original wired deletion to `GET` routes.

## Commands

```bash
source .venv/bin/activate
cd src/sabhaya_parivar
python manage.py migrate
python manage.py runserver
```

Or via `invoke`: `inv migrate`, `inv runserver`, `inv test`.

## Hard rules

- Views: class-based, `VerbNounView`, one per file, flat `views/`.
- Services: one action per file `verb_noun.py`, flat `services/`, pure kwarg-only functions, no HTTP objects, no `get_object_or_404`. Views pass explicit named kwargs, never `**validated_data`.
- Services raise plain `Exception` subclasses from the app's `exceptions.py` for anticipated errors; views catch them and convert to the appropriate DRF exception (`docs/conventions/02-exceptions.md`). Don't put DRF/HTTP exceptions in services.
- Serializers live in the same file as their view. Naming: `CreateXRequestSerializer` / `...ResponseSerializer` / `XListSerializer` / `XDetailSerializer`. GET-only `ModelSerializer`s set `read_only_fields = fields` (perf).
- Models: FK targets in quotes, no business logic, enums nested in the model, `AmountField` (`main/fields.py`) for money, never `Meta.ordering`.
- Model + its migration land in one commit.
- Celery tasks (once any exist): `verb_noun` names, idempotent, `bind=True, max_retries=...` with backoff, pass IDs not model instances (`docs/conventions/06-celery.md`).

## Known process gaps (not yet set up)

- No CI (`docs/conventions/10-pull-requests.md` assumes CircleCI + a ticket-id commit prefix — neither exists here yet).
- `terraform/` is empty; `docs/conventions/12-terraform.md` describes a `modules/`/`workspaces/` layout to adopt when infra work starts.

Full detail in `docs/conventions/`.
