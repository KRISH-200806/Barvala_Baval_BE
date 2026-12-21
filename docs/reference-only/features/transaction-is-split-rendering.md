# Rendering transactions as split / not after FIN-2258

## Why this note exists

FIN-2258 changed how a 1:1 bill match is represented in the v2 transactions list
response. A 1:1 match (one bill, no custom journal entries) no longer produces a split-style
journal entry. Frontends that derived "this row is a bill match" from `is_split` plus
`split_lines` must follow the rule below instead.

This supersedes the FIN-2245 note (which made 1:1 matches split-style to keep them visible in
the list). The visibility problem is now solved differently — see below.

## What changed on the backend

A 1:1 bill match now modifies the transaction's **existing** non-bank journal entry line in
place — repointing it to Accounts Payable and linking it to the bill — exactly like the
bill-view direct-payment flow already did. No split line is created and the transaction's
`is_split` flag stays `false`.

Before FIN-2258, a 1:1 bill match returned:

```json
{ "is_split": true, "split_lines": [{ "bill": "<uuid>", ... }], "bill": { "id": "<uuid>", "bill_number": "..." } }
```

After FIN-2258, the same 1:1 match returns:

```json
{ "is_split": false, "split_lines": [], "bill": { "id": "<uuid>", "bill_number": "..." } }
```

The matched bill is exposed via the top-level `bill` object (serialized from the
representative journal entry line). `is_split` once again means "this transaction is a real
multi-allocation split," and the v2 representative-line picker finds the row through its
**normal** (non-split) branch, so the transaction stays visible in the list.

True splits are unchanged: a multi-bill match, or a bill + custom journal entry, still sets
`is_split: true` and populates `split_lines` with one entry per allocation.

## The rendering rule

Derive the display mode from `split_lines` length and the top-level `bill`:

```ts
type DisplayMode = "simple" | "bill-match" | "split";

function getDisplayMode(tx: TransactionRow): DisplayMode {
  if (tx.split_lines.length >= 2) return "split";
  if (tx.bill) return "bill-match";
  return "simple";
}
```

| Mode         | Predicate                                  | UI behavior (suggested)                                              |
| ------------ | ------------------------------------------ | ------------------------------------------------------------------- |
| `simple`     | `split_lines.length < 2 && !bill`          | Single-row categorization, single chart-of-account chip             |
| `bill-match` | `split_lines.length < 2 && bill`           | Single row, render bill chip instead of chart-of-account. No expand. |
| `split`      | `split_lines.length >= 2`                  | Split icon, expandable row showing each `split_lines[i]`            |

## Coverage matrix

| User action                                            | `is_split` | `split_lines.length` | top-level `bill` | Display     |
| ------------------------------------------------------ | ---------- | -------------------- | ---------------- | ----------- |
| Plain categorization (no match)                        | `false`    | `0`                  | `null`           | `simple`    |
| 1:1 bill match (full or partial pay, no custom JE)      | `false`    | `0`                  | set              | `bill-match`|
| Bill match + custom JE entry                            | `true`     | `2`                  | set              | `split`     |
| Multi-bill match                                        | `true`     | `>= 2`               | set              | `split`     |
| Manual GL split (no bill, two+ expense allocations)     | `true`     | `>= 2`               | `null`           | `split`     |

## Notes & gotchas

- **The `?is_split=true` filter is "true splits only" again.** After FIN-2258 it no longer
  returns 1:1 bill-matched transactions (they are `is_split: false`). The "Split" filter chip
  can key off `is_split` directly once more.
- **`split_amount` and `split_transaction` are a different concept** — they refer to the
  bank-side split feature, not JE splits. Don't conflate them with `is_split` / `split_lines`.
- **`is_finalized` is unchanged.** A bill-matched transaction is always `is_finalized: true`.
- **Reverting a 1:1 match.** Removing the bill payment (per-payment `DELETE
  .../payments/<id>/`, or `unlink-bill`, or re-matching) restores the line to
  `uncategorized_money_out` and clears `is_finalized` — the transaction returns to `simple`.
- **No backward compatibility.** Matches written before FIN-2258 keep their old split-style
  shape until they are re-matched; there is no data backfill. A pre-existing 1:1 row will read
  as `is_split: true` with a single `split_lines` entry, so it renders as `split` (an
  expandable single allocation) until edited. This is accepted.
