# JournalEntryLine Deletion Report

## Executive Summary

This report identifies all cases where `JournalEntryLine` records are deleted in the Fintruck backend codebase. The analysis covers both direct deletions of JournalEntryLine instances and cascade deletions triggered by parent JournalEntry deletions.

**Key Findings:**
- 1 direct deletion case in API views
- 4 cascade deletion cases via JournalEntry deletion in service layer
- All deletions occur in production code (excluding test files)
- Cascade deletions are configured via Django's `on_delete=models.CASCADE`

---

## Deletion Cases

### 1. Direct JournalEntryLine Deletion - Manual Journal Entry Updates

**Location:** [src/fintruck/journal_entries/views/retrieve_update_journal_entry.py](src/fintruck/journal_entries/views/retrieve_update_journal_entry.py#L95)

**When:** When updating a manual journal entry via API (PUT/PATCH request)

**Where:** `UpdateJournalEntrySerializer.update()` method

**How:**
```python
# Delete lines that are not in the incoming data
for line_id in existing_line_ids - sent_line_ids:
    JournalEntryLine.objects.filter(id=line_id).delete()
```

**Why:**
- User is updating a journal entry and has removed some lines from the entry
- The serializer compares existing lines with incoming lines and deletes any that are no longer present
- This is a standard "replace collection" pattern in REST APIs

**Context:**
- Triggered by: User editing a journal entry in the UI and removing line items
- Frequency: On-demand, whenever users update journal entries
- Impact: Individual line deletions based on user action
- Related code: Lines 86-96 in the serializer's update method

**Business Logic:**
Manual journal entries can have their lines added/removed freely, so deleted lines represent user intent to remove those accounting entries.

---

### 2. Cascade Deletion - Invoice Journal Entry Recreation

**Location:** [src/fintruck/journal_entries/services.py](src/fintruck/journal_entries/services.py#L136)

**When:** When regenerating journal entries for an invoice

**Where:** `JournalEntryService.entry_for_invoice()` method

**How:**
```python
def entry_for_invoice(
    self,
    invoice: Invoice,
    truck: Truck | None = None,
    trailer: Trailer | None = None,
    driver: StakeHolder | None = None,
    dispatch: StakeHolder | None = None,
    loan: Loan | None = None,
) -> None:
    JournalEntry.objects.filter(invoice=invoice, event_type=JournalEntryLine.EventType.INVOICE).delete()
    self._create_for_invoice(invoice, truck, trailer, driver, dispatch, loan)
```

**Why:**
- Invoice data has changed (amount, items, or metadata)
- System needs to regenerate journal entries to reflect current invoice state
- Deletes old entries completely before creating new ones (delete-and-recreate pattern)

**Cascade Mechanism:**
The JournalEntryLine model has:
```python
journal_entry = models.ForeignKey(
    "journal_entries.JournalEntry",
    on_delete=models.CASCADE,  # This triggers cascade deletion
    related_name="lines",
)
```

When `JournalEntry.delete()` is called, Django automatically deletes all related `JournalEntryLine` records.

**Context:**
- Triggered by: Invoice updates that affect accounting (amount changes, line item changes)
- Frequency: Whenever invoice data is modified
- Impact: All journal entry lines for the invoice are deleted and recreated
- Related foreign key: `invoice` field in JournalEntry model

**Business Logic:**
Invoices generate double-entry bookkeeping records. When invoice data changes, the old accounting entries are no longer accurate and must be replaced.

---

### 3. Cascade Deletion - Bill Journal Entry Recreation

**Location:** [src/fintruck/journal_entries/services.py](src/fintruck/journal_entries/services.py#L212)

**When:** When regenerating journal entries for a bill

**Where:** `JournalEntryService.entry_for_bill()` method

**How:**
```python
def entry_for_bill(
    self,
    bill: Bill,
    truck: Truck | None = None,
    trailer: Trailer | None = None,
    driver: StakeHolder | None = None,
    dispatch: StakeHolder | None = None,
    loan: Loan | None = None,
    vendor: Vendor | None = None,
) -> None:
    JournalEntry.objects.filter(bill=bill, event_type=JournalEntryLine.EventType.BILL).delete()
    self._create_for_bill(bill, truck, trailer, driver, dispatch, loan, vendor)
```

**Why:**
- Bill data has changed (amount, items, vendor, or metadata)
- System needs to regenerate journal entries to reflect current bill state
- Uses same delete-and-recreate pattern as invoices

**Cascade Mechanism:**
Same as invoice case - cascade deletion via `on_delete=models.CASCADE` on the `journal_entry` foreign key.

**Context:**
- Triggered by: Bill updates that affect accounting
- Frequency: Whenever bill data is modified
- Impact: All journal entry lines for the bill are deleted and recreated
- Related foreign key: `bill` field in JournalEntry model

**Business Logic:**
Bills generate accounts payable entries. When bill data changes, the old accounting records are invalid and must be regenerated.

---

### 4. Cascade Deletion - Transaction Journal Entry Update

**Location:** [src/fintruck/journal_entries/services.py](src/fintruck/journal_entries/services.py#L375)

**When:** When updating journal entries for a bank transaction

**Where:** `JournalEntryService.delete_journal_entry_for_transaction()` method (called by `update_journal_entry_for_transaction`)

**How:**
```python
@staticmethod
def delete_journal_entry_for_transaction(transaction: Transaction) -> None:
    JournalEntry.objects.filter(transaction=transaction, event_type=JournalEntryEventType.TRANSACTION).delete()
```

Called from:
```python
def update_journal_entry_for_transaction(self, transaction: Transaction, chart_of_account: ChartOfAccount) -> str:
    self.delete_journal_entry_for_transaction(transaction)
    return self.create_journal_entry_for_transaction(transaction, chart_of_account)
```

**Why:**
- Transaction categorization has changed (different chart of account)
- Transaction amount or date may have been corrected
- Uses delete-and-recreate pattern

**Cascade Mechanism:**
Same cascade deletion via `on_delete=models.CASCADE` on the `journal_entry` foreign key.

**Context:**
- Triggered by: Transaction recategorization, amount corrections, or transaction updates
- Frequency: When users recategorize transactions or correct transaction data
- Impact: All journal entry lines for the transaction are deleted and recreated
- Related foreign key: `transaction` field in JournalEntry model

**Business Logic:**
Bank transactions generate journal entries when categorized. Recategorization requires deleting old entries and creating new ones with the correct chart of account.

---

### 5. Cascade Deletion - Bulk Transaction Journal Entry Update

**Location:** [src/fintruck/journal_entries/services.py](src/fintruck/journal_entries/services.py#L379)

**When:** When bulk updating journal entries for multiple transactions

**Where:** `JournalEntryService.bulk_delete_journal_entry_for_transaction()` method

**How:**
```python
@staticmethod
def bulk_delete_journal_entry_for_transaction(transactions: models.QuerySet[Transaction]) -> None:
    JournalEntry.objects.filter(transaction__in=transactions, event_type=JournalEntryEventType.TRANSACTION).delete()
```

Called from:
```python
def bulk_update_entry_for_transaction(
    self, transactions: models.QuerySet[Transaction], chart_of_accounts: list[ChartOfAccount]
) -> None:
    with atomic():
        self.bulk_delete_journal_entry_for_transaction(transactions)
        self.bulk_create_journal_entry_for_transaction(transactions, chart_of_accounts)
```

**Why:**
- Bulk operation for efficiency when updating multiple transactions at once
- Same delete-and-recreate pattern but optimized for multiple records
- Wrapped in atomic transaction for data consistency

**Cascade Mechanism:**
Same cascade deletion via `on_delete=models.CASCADE` on the `journal_entry` foreign key.

**Context:**
- Triggered by: Bulk transaction recategorization or rule application
- Frequency: When users apply rules to multiple transactions or bulk edit
- Impact: All journal entry lines for multiple transactions are deleted and recreated in one operation
- Performance consideration: Uses `transaction__in` for bulk deletion efficiency

**Business Logic:**
When applying categorization rules or bulk updates to transactions, all affected journal entries are regenerated to maintain accounting accuracy.

---

## Model Relationships & Cascade Behavior

### JournalEntry → JournalEntryLine Relationship

```python
# In JournalEntryLine model
journal_entry = models.ForeignKey(
    "journal_entries.JournalEntry",
    on_delete=models.CASCADE,  # ← CASCADE DELETION CONFIGURED HERE
    related_name="lines",
    null=True,
    blank=True,
)
```

**Cascade Effect:**
- When a `JournalEntry` is deleted, Django automatically deletes all related `JournalEntryLine` records
- This is database-enforced behavior
- No explicit `.delete()` call needed on JournalEntryLine

### Entity → JournalEntryLine Relationship

```python
# In JournalEntryLine model
entity = models.ForeignKey("entities.Entity", on_delete=models.CASCADE)
```

**Potential Cascade:**
- If an Entity is deleted, all JournalEntryLine records for that entity would be deleted
- However, Entity deletion is likely rare/restricted in production
- Not actively used in current codebase

### Protected Relationships

The following relationships use `on_delete=models.PROTECT`, preventing deletion:
- `transaction`
- `invoice`
- `bill`
- `loan`
- `fixed_asset`
- `chart_of_account`
- `stakeholder`, `vendor`, `truck`, `trailer`, `driver`, `dispatcher`

These prevent accidental data loss by requiring journal entries to be handled before deleting related records.

---

## Deletion Patterns Summary

### Pattern 1: Direct Line Deletion (User-Initiated)
- **Scope:** Individual lines
- **Trigger:** User editing journal entries
- **Frequency:** Low-medium (user-driven)
- **Data volume:** 1-N lines per operation

### Pattern 2: Delete-and-Recreate (System-Initiated)
- **Scope:** All lines for a journal entry
- **Trigger:** Invoice/Bill/Transaction updates
- **Frequency:** Medium-high (automatic)
- **Data volume:** All lines for affected journal entries
- **Rationale:** Ensures accounting accuracy after source data changes

### Pattern 3: Bulk Delete-and-Recreate
- **Scope:** All lines for multiple journal entries
- **Trigger:** Bulk operations (rules, bulk edits)
- **Frequency:** Low-medium (batch operations)
- **Data volume:** Multiple journal entries at once

---

## Soft Delete Implementation Considerations

### High Priority Areas

1. **Manual Journal Entry Updates** (retrieve_update_journal_entry.py)
   - Direct deletion of user-created data
   - High audit value (who deleted what line and when)
   - Recommendation: Implement soft delete immediately

2. **Transaction Journal Entry Updates** (services.py)
   - Frequent operation (transaction recategorization)
   - Historical tracking valuable for auditing
   - Recommendation: Soft delete for audit trail

### Medium Priority Areas

3. **Invoice Journal Entry Recreation** (services.py)
   - Delete-and-recreate pattern
   - Consider: Do we need history of incorrect entries?
   - Recommendation: Soft delete if regulatory compliance requires it

4. **Bill Journal Entry Recreation** (services.py)
   - Similar to invoice case
   - Recommendation: Same as invoice

5. **Bulk Transaction Updates** (services.py)
   - Large volume operations
   - Recommendation: Soft delete for consistency with single transaction updates

### Implementation Requirements

To implement soft delete, you'll need to:

1. **Add `deleted_at` field to JournalEntryLine model:**
   ```python
   deleted_at = models.DateTimeField(null=True, blank=True, db_index=True)
   ```

2. **Add custom QuerySet/Manager:**
   ```python
   class JournalEntryLineQuerySet(models.QuerySet):
       def active(self):
           return self.filter(deleted_at__isnull=True)

       def soft_delete(self):
           return self.update(deleted_at=timezone.now())
   ```

3. **Update all deletion points:**
   - Replace `.delete()` with `.soft_delete()`
   - Add `.active()` filter to all queries to exclude soft-deleted records
   - Consider cascade behavior: should deleting a JournalEntry soft-delete its lines?

4. **Update serializers and views:**
   - Filter out soft-deleted records in querysets
   - Add admin interface to view/restore deleted records

5. **Database migration considerations:**
   - Existing deleted data is already gone (can't be recovered)
   - Add index on `deleted_at` for query performance

### Cascade Deletion Considerations

When implementing soft delete for JournalEntryLine, you need to decide:

- **Option A:** Change `on_delete=models.CASCADE` to `on_delete=models.PROTECT` or `on_delete=models.SET_NULL`
  - Pros: Prevents accidental hard deletion of lines
  - Cons: Breaks current delete-and-recreate pattern

- **Option B:** Override JournalEntry's `delete()` method to soft-delete lines
  - Pros: Maintains current API
  - Cons: More complex implementation

- **Option C:** Keep hard deletes for JournalEntry cascade, soft delete only direct line deletions
  - Pros: Simpler migration, focuses on user-initiated deletions
  - Cons: Inconsistent deletion behavior

### Data Volume Considerations

- Current deletion volume: Unknown (needs monitoring)
- Soft delete will increase database size
- Consider adding cleanup policy (e.g., permanently delete records older than 7 years)
- Add database indexes on `deleted_at` for performance

---

## Test Coverage

**Note:** Test files also contain JournalEntryLine deletions but are excluded from this report as they're test data cleanup:

- [tests/system/transactions/views/transactions/test_list_transaction_v2.py](tests/system/transactions/views/transactions/test_list_transaction_v2.py#L287)
  - `JournalEntryLine.objects.all().delete()` - Test data cleanup

---

## Recommendations

1. **Implement soft delete for manual journal entry line deletions** (retrieve_update_journal_entry.py)
   - Highest audit value
   - Direct user action that should be tracked

2. **Add audit logging** for all journal entry operations
   - Track who deleted what and when
   - Essential for financial compliance

3. **Review delete-and-recreate pattern**
   - Consider if soft delete is necessary for system-generated deletions
   - May want to keep recreated entries for complete audit trail
   - Balance audit requirements vs. database size

4. **Add monitoring**
   - Track deletion frequency and volume
   - Alert on unusual deletion patterns
   - Monitor database growth after soft delete implementation

5. **Consider versioning** instead of soft delete
   - For invoice/bill/transaction entries, consider versioning the journal entries
   - Keeps current state clean while maintaining history
   - More complex but may be better for reporting

---

## Related Files for Review

- Model definitions: [src/fintruck/journal_entries/models.py](src/fintruck/journal_entries/models.py)
- Service layer: [src/fintruck/journal_entries/services.py](src/fintruck/journal_entries/services.py)
- API views: [src/fintruck/journal_entries/views/retrieve_update_journal_entry.py](src/fintruck/journal_entries/views/retrieve_update_journal_entry.py)

---

**Report Generated:** January 23, 2026
**Codebase:** fintruck/backend
**Branch:** copilot/validate-transaction-entry-lines
