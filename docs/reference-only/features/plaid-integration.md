# Plaid Integration

Internal reference for how Plaid is wired into the Fintruck backend. Covers every moving part: Django app layout, models, Link flow, products, transaction sync, webhooks, background jobs, and known issues.

> **Status as of 2026-04-23** — Plaid SDK `plaid-python ^39.0.0`, Django 5.2. Integration lives in `src/fintruck/banking_plaid/` with related code in `banking_accounts/` and `apps/transaction/bank_plaid.py`.

---

## 1. Overview

Plaid is the only bank-connectivity provider currently integrated. It provides:

- **Transactions** (required) — the primary product; `/transactions/sync` is used for incremental updates.
- **Auth** (optional) — account + routing numbers, requested opportunistically.
- **Statements** (additional consented, **not exposed to users**) — declared in settings and consent screen but the request and download endpoints are commented out.
   
The user journey:

1. Frontend requests a **Link token** from our backend.
2. Plaid Link JS prompts the user, returns a **public token**.
3. Backend exchanges the public token for a long-lived **access token**, creates an `Item` row and `BankAccount` rows for each selected account.
4. Plaid pushes webhooks to our `/webhook/` endpoint — transaction sync runs as Celery tasks.
5. When an Item errors, status flips to `disconnected` and bank accounts flip to `inactive`.

---

## 2. Components

### Django apps

| App | Role |
|---|---|
| `src/fintruck/banking_plaid/` | Plaid-specific code: client, models, views, tasks, webhook handler. |
| `src/fintruck/banking_accounts/` | Provider-agnostic `BankAccount` model + `create_bank_accounts()` helper. |
| `src/fintruck/apps/transaction/bank_plaid.py` | Translates Plaid transaction payloads into our `Transaction` model + journal entries. |

### Key files

```
src/fintruck/banking_plaid/
├── models.py                 # Link, Item, WebhookEvent
├── plaid_client.py           # SDK wiring + API wrappers + SyncTransactionsReader
├── views.py                  # REST endpoints (link token, exchange, webhook, sync, remove)
├── serializers.py
├── tasks.py                  # Celery tasks: sync_transactions, sync_bank_account_transactions, emails
├── urls.py
├── services/notify_integration.py
└── management/commands/
    ├── bootstrap_bank_account_sync.py
    ├── sync_plaid_items.py
    ├── sync_plaid_accounts.py
    └── change_plaid_webhooks.py
```

### Settings

`src/fintruck/main/settings.py` (around lines 477–493):

```python
PLAID_ENVIRONMENT                        # "sandbox" | "development" | "production"
PLAID_CLIENT_ID                          # from env
PLAID_SECRET                             # from env
PLAID_CLIENT_NAME                        # "[Development] Fintruck" / "Fintruck"
PLAID_PRODUCTS                           = ["transactions"]
PLAID_OPTIONAL_PRODUCTS                  = ["auth"]
PLAID_ADDITIONAL_CONSENTED_PRODUCTS      = ["statements"]
PLAID_REQUIRED_IF_SUPPORTED_PRODUCTS     = []
```

`PLAID_ENVIRONMENT` maps to the Plaid host: `sandbox` and `development` both point at the **Sandbox** host; only `production` hits Production (`plaid_client.py:37-41`).

The Plaid client is constructed once at import time (`plaid_client.py:42-54`).

---

## 3. Data models

### `Link` — `banking_plaid/models.py:10-71`

A per-session record created when the frontend asks for a Link token. Holds the short-lived `link_token`, its `expiration`, the full Plaid `request_data` / `response_data`, the `client_user_id` (user UUID) and optionally `access_token` (populated only when the Link is created in **update mode**).

Key derived properties:
- `update_mode` — `True` iff `access_token` is non-empty.
- `days_requested` — from `transactions_start_date` (clamped 30–730).

### `Item` — `banking_plaid/models.py:74-156`

One row per bank connection. Owned by an `Entity` (and denormalized `Company`).

| Field | Notes |
|---|---|
| `item_id` | Plaid's immutable Item ID. |
| `access_token` | Long-lived Plaid token. **Stored in plaintext** (CharField, no encryption). |
| `public_token` | The original public token — kept for audit. |
| `status` | `connected` / `disconnected`. Flipped by error webhooks. |
| `institution_id`, `institution_name` | From Plaid. |
| `metadata`, `account_ids`, `item_data` | JSON blobs from Link completion / `/item/get`. |
| `transactions_sync_cursor` | **Legacy** item-level cursor. The new code path uses per-account cursors on `BankAccount`. |
| `last_synced_at` | Timestamp of last successful sync. |
| `error_code`, `error_message`, `error_type` | Populated from `ITEM/ERROR` webhooks. |
| `removed_at` | Set when `remove_item()` is called. |

### `WebhookEvent` — `banking_plaid/models.py:158-189`

Append-only audit log of every webhook Plaid sends us. Fields: `webhook_type`, `webhook_code`, `item_id`, `environment`, `error` (JSON), `payload` (full body). Three helper properties classify the event: `item_error_event`, `transactions_sync_event`, `accounts_update_event`.

### `BankAccount` — `banking_accounts/models.py:10-87`

Provider-agnostic account record. Plaid-specific fields:
- `integration` — FK to `Item` (`SET_NULL` on delete).
- `account_id`, `persistent_account_id`, `mask`.
- `account_type` (depository / credit / investment / loan / other) and `subtype`.
- `transactions_start_date` — earliest date to keep transactions for this account.
- `transactions_sync_cursor` — **new** per-account cursor. Enables parallel sync per account.
- `balances` (JSON), `current_balance`, `last_synced_at`.

Status lifecycle: `active` → `inactive` (on error or archival) → `archived`.

---

## 4. Link flow

### 4.1 Create Link token

`POST /api/v2/{company_id}/banking-plaid/link-token/` → `LinkTokenView` (`views.py:46-72`).

Backend calls `create_link_token_request_response()` (`plaid_client.py:73-99`) with:

```python
LinkTokenCreateRequest(
    client_name=settings.PLAID_CLIENT_NAME,
    country_codes=[CountryCode("US")],
    language="en",
    products=[transactions],
    optional_products=[auth],
    required_if_supported_products=[],
    webhook=webhook,
    user=LinkTokenCreateRequestUser(client_user_id=<user uuid>),
    transactions=LinkTokenTransactions(days_requested=730),
)
```

⚠️ **No account selection controls** are passed on initial Link creation. The frontend receives whatever accounts the user picks in Plaid Link; those `account_ids` are forwarded to us at exchange time.

### 4.2 Exchange public token

`POST /api/v2/{company_id}/banking-plaid/public-token/` → `PublicTokenView` (`views.py:146-203`).

1. Reject duplicate connections (same `entity` + `institution_id`, status `connected`).
2. `exchange_item_public_token(public_token)` → returns `{access_token, item_id}`.
3. Create `Item` row (plaintext access token, status `connected`).
4. `get_accounts(access_token, account_ids)` (filtered to the IDs the user selected).
5. `create_bank_accounts(entity, item, accounts, transactions_start_date)` (`banking_accounts/services.py:193-238`) — bulk creates `BankAccount` rows and their matching chart-of-accounts entries.
6. Dispatch the initial sync:
   - If waffle flag `newIntegrations` is active → `dispatch_sync_for_item(item)` (per-account group).
   - Otherwise → `sync_transactions.delay(item_id=...)` (item-level).
7. Send "integration connected" email.

### 4.3 Update mode (re-auth)

`POST /api/v2/{company_id}/banking-plaid/link-token/update/` → `UpdateLinkTokenView` (`views.py:75-99`).

Calls `update_link_token_request_response()` (`plaid_client.py:102-130`). This differs from initial Link in two important ways:

```python
LinkTokenCreateRequest(
    ...
    link_customization_name="consent_statements",
    access_token=access_token,                          # <- existing Item's token
    update=LinkTokenCreateRequestUpdate(
        account_selection_enabled=True,                 # <- lets user pick new accounts
    ),
)
```

`account_selection_enabled=True` is the key: after completing update mode Plaid will release transactions for whatever the user selects, **including newly opened accounts**.

### 4.4 Complete update-mode link

`POST /api/v2/{company_id}/banking-plaid/link-token/complete/` → `CompleteLinkTokenView` (`views.py:102-143`). Re-fetches `/accounts/get` and calls `create_bank_accounts()` again to pick up any new accounts. Does **not** dispatch a sync — that is expected to come from the next `SYNC_UPDATES_AVAILABLE` webhook.

### 4.5 Remove item

`remove_item(access_token)` (`plaid_client.py:149-155`) calls `/item/remove`. Corresponding view tears down the Item and flips accounts to `archived`, then sends an email.

---

## 5. Transaction sync

### 5.1 Two coexisting implementations

The codebase is mid-migration between two sync strategies. Which one runs is controlled by the waffle flag `newIntegrations` on the request.

| | **Legacy: item-level** | **New: per-account** |
|---|---|---|
| Task | `sync_transactions(item_id)` (`tasks.py:33-125`) | `sync_bank_account_transactions(bank_account_id)` (`tasks.py:129-216`) |
| Cursor storage | `Item.transactions_sync_cursor` | `BankAccount.transactions_sync_cursor` |
| Parallelism | One task per Item | One task per BankAccount, dispatched as a Celery `group` via `dispatch_sync_for_item()` (`tasks.py:219-231`). |
| Filtering | None — processes everything Plaid returns | Filters `added`/`modified`/`removed` arrays by `account_id == bank_account.account_id`. |

Both paths use the same `SyncTransactionsReader` (`plaid_client.py:199-242`), which iterates `/transactions/sync` pages until `has_more=False`.

### 5.2 Per-page processing

For each page the tasks split Plaid's response into three arrays and hand them to `apps/transaction/bank_plaid.py`:

- `save_transaction(added, entity)` — creates `Transaction` rows, applies categorization rules, creates journal entries.
- `update_transaction(modified)` — bulk update.
- `delete_transaction(removed)` — bulk delete + remove linked journal entries.

The per-account path additionally filters by `transactions_start_date` so we never backfill beyond what the user authorized.

### 5.3 Manual sync trigger

`POST /api/v2/{company_id}/banking-plaid/items/{item_id}/sync/` → `SyncItemView` (`views.py:340-378`). Clears cursors first (forcing a full re-read) and dispatches the appropriate task path.

### 5.4 Legacy `/transactions/get`

`GetTransactionsReader` exists in `plaid_client.py:245-310` but is **not wired into any task or view**. Kept for debugging / ad-hoc scripts.

---

## 6. Webhooks

Endpoint: `POST /api/v2/{company_id}/banking-plaid/webhook/` → `WebhookView` (`views.py:206-272`). `permission_classes = [AllowAny]` — Plaid calls it unauthenticated.

Flow: validate payload → persist `WebhookEvent` row → return **HTTP 202** immediately → dispatch side effects synchronously within the request (not ideal; see Known Issues).

### Handled webhooks

| `webhook_type` | `webhook_code` | Handled? | Behavior |
|---|---|---|---|
| `ITEM` | `ERROR` | ✅ | Flip `Item.status=disconnected`, store error, flip active accounts to `inactive`, log activity, send "disconnected" email. |
| `ITEM` | `NEW_ACCOUNTS_AVAILABLE` | ✅ | Delegates to `handle_new_accounts_available()` — creates rows for newly detected accounts, logs an activity entry, and emails the user to prompt reconnection via update mode (see §9.1). |
| `TRANSACTIONS` | `SYNC_UPDATES_AVAILABLE` | ✅ | Dispatches sync (per-account group if `newIntegrations` flag, else item-level task). |
| everything else (`DEFAULT_UPDATE`, `HISTORICAL_UPDATE`, `TRANSACTIONS_REMOVED`, `ITEM_LOGIN_REQUIRED`, `PENDING_EXPIRATION`, `USER_PERMISSION_REVOKED`, `LINK/*`) | — | ❌ | Logged as a `WebhookEvent` but nothing else happens. |

`ITEM_LOGIN_REQUIRED` being unhandled means we never proactively prompt users to re-auth. In practice Plaid converts it into an `ITEM/ERROR` shortly after, which our `item_error_event` branch catches — but the nuance (the user needs to re-auth, the Item isn't broken permanently) is lost.

---

## 7. Background jobs & management commands

### Celery tasks (`banking_plaid/tasks.py`)

| Task | Role | Retries |
|---|---|---|
| `sync_transactions` | Legacy item-level sync | `autoretry_for=(Exception,)`, default backoff |
| `sync_bank_account_transactions` | Per-account sync | No explicit retry policy |
| `dispatch_sync_for_item` | Not a task — a plain function that builds a Celery `group` | — |
| `send_integration_connected_email` / `send_integration_disconnected_email` / `send_integration_removed_email` | Transactional emails via `services/notify_integration.py` | `autoretry_for=(Exception,)`, exponential backoff, `max_retries=3` |

**No Celery Beat schedule is defined for Plaid** — all syncs are webhook- or user-triggered. The periodic refresh Plaid runs on its side is our only guarantee that `SYNC_UPDATES_AVAILABLE` fires regularly.

### Management commands

- `bootstrap_bank_account_sync [--dry-run]` — dispatches `sync_bank_account_transactions` for every active account on every connected Item. Used for backfills.
- `sync_plaid_items` — calls `/item/get` per Item and refreshes `item_data` / institution fields / error state.
- `sync_plaid_accounts` — calls `/accounts/get` per Item and refreshes balances, names, `persistent_account_id`.
- `change_plaid_webhooks` — bulk-updates the webhook URL registered with Plaid for existing Items (useful when the domain changes).

---

## 8. Configuration checklist

When setting up a new environment:

1. Set `PLAID_ENVIRONMENT`, `PLAID_CLIENT_ID`, `PLAID_SECRET` in the env.
2. Ensure the webhook URL is reachable: `https://<host>/api/v2/<company_id>/banking-plaid/webhook/` (route name `api:v2:banking-plaid:webhook`). Local dev needs a tunnel.
3. Confirm the waffle flag `newIntegrations` is set the way you expect — it controls which sync path runs.
4. If migrating existing Items to a new domain, run `change_plaid_webhooks` after DNS cutover.

---

## 9. Known issues & limitations

### 9.1 `NEW_ACCOUNTS_AVAILABLE` — new-account reconnection flow

**Background.** Plaid Link in our integration runs with account selection enabled (users pick which accounts to share). When a user later opens a new account or gets a new card at the same bank, Plaid:

1. Detects the new account server-side.
2. Fires `ITEM/NEW_ACCOUNTS_AVAILABLE`.
3. Returns metadata/balances for the new account on `/accounts/get`.
4. **Does not** release transactions for the new account on `/transactions/sync` until the user completes Link **update mode** with `account_selection_enabled=true` and explicitly authorizes it.

**Handler.** `views.py` WebhookView delegates to `handle_new_accounts_available(item)` in `banking_plaid/services/new_accounts.py`:

1. Calls `/accounts/get` for the Item's access token.
2. Calls `create_bank_accounts()` — which deduplicates by `account_id` and returns only the newly created `BankAccount` rows. The `transactions_start_date` is inherited from the earliest existing account on the Item so new accounts match the user's original backfill intent.
3. If any new accounts were created:
   - Writes an `INTEGRATION_NEW_ACCOUNTS_DETECTED` activity entry listing the new accounts.
   - Enqueues `send_integration_new_accounts_email` — an in-app notification plus the `bank_integration_new_accounts_detected.html` email prompting users to reconnect.
4. If the diff produced nothing new, the handler no-ops (idempotent — safe to receive the same webhook twice).

**User journey after the prompt:**

1. User clicks "Reconnect" → frontend calls `UpdateLinkTokenView` → gets a Link token built with `account_selection_enabled=true`.
2. User completes Link in update mode, re-authorizing the new accounts.
3. Frontend calls `CompleteLinkTokenView`. In addition to refreshing account metadata, this view now **dispatches a sync** (`dispatch_sync_for_item` under the `newIntegrations` waffle flag, else `sync_transactions.delay(...)`) so transactions for the newly authorized accounts start flowing immediately instead of waiting for the next periodic `SYNC_UPDATES_AVAILABLE`.

**Key files:**
- `banking_plaid/services/new_accounts.py` — the service function
- `banking_plaid/views.py` — WebhookView delegation + CompleteLinkTokenView sync dispatch
- `banking_plaid/tasks.py` — `send_integration_new_accounts_email` Celery task
- `banking_plaid/services/notify_integration.py` — `notify_integration_new_accounts_detected`
- `notifications/services/bank_integration_email.py` — `send_bank_integration_new_accounts_detected`
- `templates/emails/bank_integration_new_accounts_detected.html` — email template
- `activities/migrations/0020_alter_activitylog_action.py` — adds the new activity action

### 9.2 Statements product is declared but not used

- `statements` is listed in `PLAID_ADDITIONAL_CONSENTED_PRODUCTS`.
- The Plaid Link flow uses a custom consent screen (`link_customization_name="consent_statements"` in update mode).
- But the `LinkTokenCreateRequestStatements(...)` argument and the `/statements/list` + `/statements/download` calls are **commented out** (`plaid_client.py:79-91` and `108-117`).
- There is no model to store statements, no storage for PDF blobs, no job to fetch them.

Effect: users can consent to statements, but nothing is ever retrieved. Institution coverage for statements is also limited on Plaid's side — historically why this was parked.

### 9.3 Access tokens stored in plaintext

`Item.access_token` is a plain `CharField`. No application-level encryption. Defense relies entirely on the database (RDS encryption at rest + least-privilege roles). Field-level encryption (e.g. `django-encrypted-model-fields` with a KMS-backed key) would be a straightforward hardening step.

### 9.4 Webhook handler runs work in-request

`WebhookView.post()` performs DB writes, account creation, and external HTTP calls (`get_accounts`) synchronously before returning 202. Plaid retries aggressively if we're slow; moving the dispatch step into a task would be more robust.

### 9.5 Dual sync paths

Item-level (`sync_transactions`) and per-account (`sync_bank_account_transactions`) both live in `tasks.py` and are toggled by the `newIntegrations` waffle flag. The legacy path should eventually be deleted once the flag is fully rolled out.

### 9.6 `ITEM_LOGIN_REQUIRED` is not handled distinctly

Only `ITEM/ERROR` is caught; the more specific login-required webhook is absorbed into "disconnected" semantics. Users are emailed after Plaid converts it to `ERROR`, which can take longer than desirable.

---

## 10. Endpoint reference

All routes are under `api:v2:banking-plaid` in `banking_plaid/urls.py`.

| Method | Path | View | Purpose |
|---|---|---|---|
| `POST` | `link-token/` | `LinkTokenView` | Create a Link token for the frontend. |
| `POST` | `link-token/update/` | `UpdateLinkTokenView` | Create a Link token in update mode for an existing Item. |
| `POST` | `link-token/complete/` | `CompleteLinkTokenView` | Finish an update-mode flow (refreshes accounts). |
| `POST` | `public-token/` | `PublicTokenView` | Exchange public token → access token, create Item + accounts. |
| `POST` | `webhook/` | `WebhookView` | Receive Plaid webhooks (public endpoint). |
| `GET` | `items/` | `ListItemView` | List connected Items. |
| `GET` | `items/{id}/` | `ItemDetailView` | Fetch a single Item. |
| `POST` | `items/{id}/sync/` | `SyncItemView` | Force a re-sync from cursor zero. |
| `DELETE` | `items/{id}/` | `RemoveItemView` | Call `/item/remove` and archive accounts. |

---

## 11. File index (quick jump)

- `banking_plaid/plaid_client.py:37-54` — SDK client init
- `banking_plaid/plaid_client.py:73-99` — initial Link token request
- `banking_plaid/plaid_client.py:102-130` — update-mode Link token (`account_selection_enabled=True`)
- `banking_plaid/plaid_client.py:199-242` — `SyncTransactionsReader` (cursor-based paging)
- `banking_plaid/views.py:146-203` — public token exchange
- `banking_plaid/views.py` — `WebhookView` (webhook dispatcher) and `CompleteLinkTokenView` (dispatches sync after update mode)
- `banking_plaid/services/new_accounts.py` — `handle_new_accounts_available()` (see §9.1)
- `banking_plaid/tasks.py:33-125` — legacy item-level sync
- `banking_plaid/tasks.py:129-216` — per-account sync
- `banking_plaid/tasks.py:219-231` — `dispatch_sync_for_item`
- `banking_accounts/services.py:193-238` — `create_bank_accounts`
- `apps/transaction/bank_plaid.py` — transaction save / update / delete
- `main/settings.py:477-493` — Plaid env + product configuration
