# Banking Integrations App — Implementation Plan

## Goal

Create a new Django app for MX (and future aggregators / direct bank integrations). `banking_plaid` is left untouched — Plaid items and bank accounts continue to flow through it. The new app introduces a provider-neutral abstraction; Plaid can later be migrated into the same app, but that is out of scope for this work.

## App name

**`bank_integrations`** — `fintruck.bank_integrations`.

Reason: `fintruck.apps.integrations` already exists (OpenAI / PDF document parsing — `TaskLog` model, registered in `INSTALLED_APPS` at `settings.py:162`). Two apps with `app_label="integrations"` would collide on Django startup. `banking` was an option, but `bank_integrations` is more specific — this app is about aggregator/direct bank integrations, not generic banking.

## Architecture decisions

- **Provider isolation** — each provider's specific code lives in its own subpackage at the app root (`mx/` for now; future `plaid/` etc.).
- **Shared models** — all providers share a single `Connection` model. No per-provider tables.
- **Shared views** — generic views dispatch to provider modules via `connection_service`.
- **No `ProviderClient` ABC / registry yet** — with one provider (MX), an abstract base + registry would be ceremony without payoff. `connection_service` calls into `mx/` directly. Revisit once a second provider lands; if we cross ~5 integrations, formalise into a `providers/` package with an ABC and registry.
- **Provider-neutral `Connection` model** — one row per bank connection (equivalent to a Plaid `Item` or an MX `Member`).
- **Additive `BankAccount` change** — the existing `integration` FK to `banking_plaid.Item` stays as-is. A new `connection` FK to `bank_integrations.Connection` is added. Plaid accounts use `integration`; MX (and future provider) accounts use `connection`. Long-term, Plaid can be migrated onto `connection` and `integration` deprecated, but not in this PR.
- **URL conventions** — kebab-case to match the rest of `api_v2_urls` (`banking-plaid/`, `banking-accounts/`): mounted at `/api/v2/<company_id>/bank-integrations/`.

## Directory layout

```
src/fintruck/bank_integrations/
├── __init__.py
├── apps.py                         # BankIntegrationsConfig
├── admin.py
├── models.py                       # Connection, WebhookEvent
├── serializers.py
├── urls.py                         # mounted at /api/v2/<company_id>/bank-integrations/
├── tasks.py                        # provider-agnostic dispatch (Celery)
├── views/                          # generic: connect, list, sync, disconnect; per-provider: webhook
│   └── __init__.py
├── services/
│   ├── __init__.py
│   └── connection_service.py       # facade that calls into the right provider module
├── mx/                             # MX-specific code (sibling of services/)
│   ├── __init__.py
│   ├── client.py                   # MX SDK / HTTP wrapper
│   ├── webhook.py                  # MX webhook payload parser
│   └── sync.py                     # MX → Transaction sync logic
└── migrations/
```

Provider isolation is by directory only — when a second provider lands, it gets its own sibling package (e.g. `chase/`). If we ever cross ~5 integrations, fold them into a `providers/` package with a `ProviderClient` ABC and registry; until then, the duplication is cheaper than the abstraction.

## `Connection` model

Provider-neutral; lives in `bank_integrations/models.py`. Sketch:

```python
class Connection(AbstractUUIDModel, AbstractTimestampModel):
    class Provider(models.TextChoices):
        MX = "mx", "MX"

    class Status(models.TextChoices):
        CONNECTED = "connected", "Connected"
        DISCONNECTED = "disconnected", "Disconnected"

    company = ForeignKey("companies.Company", on_delete=PROTECT, related_name="bank_connections")
    entity = ForeignKey("entities.Entity", on_delete=PROTECT, related_name="bank_connections")

    provider = CharField(choices=Provider.choices)
    external_id = CharField()                  # MX `member_guid` (provider-side connection id)
    provider_user_id = CharField(blank=True)   # MX `user_guid` (provider-side user id)
    credentials = JSONField(default=dict, blank=True)
        # Per-connection secrets when the provider issues them (e.g. Plaid `access_token`).
        # MX does not issue per-connection tokens — its API key is global, so this stays
        # empty for MX connections.

    institution_id = CharField()
    institution_name = CharField()

    status = CharField(choices=Status.choices, default=Status.CONNECTED)
    metadata = JSONField(default=dict, blank=True)         # input from the Link/connect flow
    provider_data = JSONField(default=dict, blank=True)    # snapshot from provider's "get" endpoints

    last_synced_at = DateTimeField(null=True, blank=True)
    last_error = JSONField(null=True, blank=True)
        # Free-form error blob. Shape depends on provider; typically {"code", "message", "type"}.
    removed_at = DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            UniqueConstraint(
                fields=["provider", "external_id"],
                name="bank_integrations_connection_provider_external_id_unique",
            ),
        ]
        indexes = [
            Index(fields=["company", "provider", "status"]),
            Index(fields=["entity", "status"]),
        ]
```

Note: `credentials` is intentionally generic — MX does not need it, but Plaid (when migrated) will. Keeping the field avoids another migration later.

## `WebhookEvent` model

Single shared table with a `provider` discriminator. No FK to `Connection` — webhooks may arrive before the connection row exists or after it has been removed. Lookup by `(provider, external_id)` mirrors `banking_plaid.WebhookEvent`'s loose-coupling-by-`item_id` approach.

```python
class WebhookEvent(AbstractUUIDModel, AbstractTimestampModel):
    provider = CharField(choices=Connection.Provider.choices)
    external_id = CharField(blank=True)        # provider connection id (member_guid, etc.) when present
    event_type = CharField()
    event_code = CharField(blank=True)
    payload = JSONField(default=dict)
    error = JSONField(null=True, blank=True)

    class Meta:
        indexes = [
            Index(fields=["provider", "external_id"]),
            Index(fields=["provider", "event_type", "event_code"]),
        ]
```

## URL surface

Mounted in `main/urls.py` `api_v2_urls`:

```python
path("<shortid:company_id>/bank-integrations/", include(("fintruck.bank_integrations.urls", "bank-integrations")))
```

Routes:

| Method | Path | View | Purpose |
|---|---|---|---|
| `POST` | `connect/` | `ConnectView` | Body has `provider="mx"`. Dispatches to provider client. |
| `GET` | `connections/` | `ConnectionListView` | List connections for the company/entity. |
| `GET` | `connections/<id>/` | `ConnectionDetailView` | Single connection. |
| `POST` | `connections/<id>/sync/` | `SyncConnectionView` | Force-trigger sync (dispatches to provider). |
| `POST` | `connections/<id>/disconnect/` | `DisconnectConnectionView` | Remove connection on provider side, mark disconnected. |
| `POST` | `webhooks/mx/` | `MXWebhookView` | MX webhook receiver. Provider in URL because each provider's payload format differs. |

Asymmetry is intentional: outbound calls (`connect`, `sync`, `disconnect`) put the provider in the body since they're our control plane; webhooks put the provider in the URL since the URL is what the provider is configured against.

## `BankAccount` change (`banking_accounts` app)

```python
# Existing — left as-is, used by Plaid:
integration = ForeignKey("banking_plaid.Item", on_delete=SET_NULL, null=True, blank=True, related_name="bank_accounts")

# New — used by MX (and future providers):
connection = ForeignKey(
    "bank_integrations.Connection",
    on_delete=SET_NULL,
    null=True, blank=True,
    related_name="bank_accounts",
)
```

A `BankAccount` row will have exactly one of these two FKs populated (or neither, for `is_manual=True` accounts). Code that reads "which integration owns this account" must check both — a thin helper property on `BankAccount` (e.g. `source_connection`) is a candidate, but not required for this PR.

## Provider dispatch

With one provider, `services/connection_service.py` calls into `mx/` directly — a `match` on `connection.provider` (or just `if provider == "mx"`) is enough. Generic views call into `connection_service`, which routes to the provider module.

When a second provider lands, the call-site shape stays the same; the dispatch grows another branch. Once we cross ~5 integrations (or sooner if the branching gets unwieldy), introduce a `ProviderClient` ABC + registry under `providers/` and migrate the modules into it. The deferral is deliberate: an ABC + registry costs ~50 lines plus an import-time hook, and pays off only when the registry has multiple entries.

Sketch of the eventual contract (kept here as design intent, **not** code shipping in this PR):

```python
class ProviderClient(abc.ABC):
    name: ClassVar[str]

    @abc.abstractmethod
    def connect(self, *, entity, company, payload: dict) -> Connection: ...
    @abc.abstractmethod
    def sync(self, connection: Connection) -> None: ...
    @abc.abstractmethod
    def disconnect(self, connection: Connection) -> None: ...
    @abc.abstractmethod
    def handle_webhook(self, payload: dict, headers: Mapping[str, str]) -> WebhookEvent: ...
```

## Settings / env

New env vars (added in `main/settings.py`, scoped to `bank_integrations`):

```python
MX_CLIENT_ID = env("MX_CLIENT_ID", default="")
MX_API_KEY = env("MX_API_KEY", default="")
MX_ENVIRONMENT = env("MX_ENVIRONMENT", default="int")   # "int" (sandbox) or "production"
MX_WEBHOOK_SECRET = env("MX_WEBHOOK_SECRET", default="")  # for HMAC verification
```

Webhook signature verification is the responsibility of the provider's `handle_webhook` — `MXWebhookView` rejects (HTTP 401) on bad signature before persisting `WebhookEvent`.

## Implementation steps

1. **App scaffold** — directory, `apps.py`, `__init__.py`, `admin.py`, `urls.py`, `views/`, `services/`, `mx/` skeleton files.
2. **Models** — `Connection`, `WebhookEvent`. Add `"fintruck.bank_integrations"` to `INSTALLED_APPS`.
3. **Initial migration** — `python manage.py makemigrations bank_integrations`.
4. **`BankAccount.connection` FK** — edit `banking_accounts/models.py`, generate migration in `banking_accounts/`.
5. **URL wiring** — add include to `main/urls.py` `api_v2_urls`.
6. **`connection_service`** — facade that routes to the right provider module (one branch for MX today).
7. **MX client skeleton** — `mx/client.py`. Methods raise `NotImplementedError` initially; filled in subsequent PRs.
8. **Generic views** — `connect`, `list`, `detail`, `sync`, `disconnect`. Each calls `connection_service`.
9. **MX webhook view** — separate route, delegates to `mx/webhook.py`.
10. **MX settings + env** — add the four `MX_*` settings.
11. **Tests** — minimal smoke tests: app boots, generic views authenticate and route to a stub provider.

## Out of scope (explicit)

- Touching `banking_plaid/`. Plaid integration is not refactored in this PR.
- Migrating existing `BankAccount.integration` rows onto `Connection`.
- Filling in real MX SDK calls beyond stubs.
- Building MX-specific transaction sync (`mx/sync.py` is a stub).
- Webhook retry/dead-letter handling. The endpoint persists `WebhookEvent` and dispatches a Celery task; failed task handling stays as the framework default.

## Open questions

1. **MX SDK choice** — use the official `mx-platform-python` SDK, or hand-rolled HTTP client (`httpx`)? SDK is convenient but adds a dependency we'd need to vet; hand-rolled gives us control and matches how `banking_plaid` wraps Plaid's SDK.
2. **Test layout** — create `src/tests/system/bank_integrations/` to mirror the new app, or keep the smoke tests under an existing module?
3. **Webhook URL secrecy** — Plaid endpoint is `AllowAny` and authenticated by Plaid signing the body. MX should follow the same pattern (HMAC verification inside the view). Confirm this is the intended posture before implementation.
