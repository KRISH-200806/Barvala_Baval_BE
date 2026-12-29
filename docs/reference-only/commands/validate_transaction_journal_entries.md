# Validate Transaction Journal Entries

## Overview

This management command validates the integrity of transaction journal entries in the database. It ensures that each transaction has at least 2 journal entry lines, following double-entry bookkeeping principles where every transaction must have both debit and credit entries.

## Usage

### Basic Validation (Read-Only)

To check for data integrity issues without making any changes:

```bash
poetry run manage validate_transaction_journal_entries
```

This will output:

- A success message if all data is valid
- A list of transactions with invalid journal entry line counts (0 or 1 lines)

### Fix Mode

To automatically fix issues by creating missing journal entry lines:

```bash
poetry run manage validate_transaction_journal_entries --fix
```

In fix mode, the command will:

- **Create both debit and credit lines** for transactions with 0 journal entry lines
- **Create the missing offsetting line** for transactions with 1 journal entry line

The fix logic respects accounting rules based on transaction type:

- **MONEY_IN transactions**: Bank account is debited, other account is credited
- **MONEY_OUT transactions**: Other account is debited, bank account is credited

## Command Options

- `--fix`: Enable fix mode to automatically create missing journal entry lines

## What the Command Checks

### Transactions with Less Than 2 Journal Entry Lines

In double-entry bookkeeping, every transaction must have at least 2 journal entry lines (one debit and one credit). This check identifies all transactions that have fewer than 2 lines, including:

- Transactions with 0 journal entry lines
- Transactions with exactly 1 journal entry line

**Example Output:**
```
✗ Found 3 transaction(s) with less than 2 journal entry lines:
  - Transaction abc-123 (ID: 123e4567-e89b-12d3-a456-426614174000): 0 line(s)
  - Transaction def-456 (ID: 223e4567-e89b-12d3-a456-426614174000): 1 line(s)
  - Transaction ghi-789 (ID: 323e4567-e89b-12d3-a456-426614174000): 0 line(s)
```

**Fix Action:** Creates missing journal entry lines

#### For transactions with 0 lines:

- Uses the existing `journal_entry_service.create_journal_entry_for_transaction()` method
- Creates both debit and credit lines following standard accounting rules
- Uses the transaction's assigned chart of account or falls back to uncategorized accounts

#### For transactions with 1 line:

- Analyzes the existing line's balance type (debit or credit)
- Creates the offsetting line with the opposite balance type
- Uses the bank account's chart of account for the offsetting entry
- Maintains the same `entry_id`, `event_type`, and `journal_entry` reference

## When to Run This Command

Run this command:

1. **After data imports** - To ensure imported transactions have proper journal entries
2. **During data cleanup** - To fix incomplete accounting records
3. **Before financial reports** - To ensure all transactions are properly recorded
4. **After bulk operations** - When batch processing might have created incomplete entries
5. **When investigating issues** - To identify and fix transactions with missing journal entries

## Implementation Details

The command uses Django ORM annotations to efficiently count journal entry lines for each transaction:

```python
transactions.annotate(
    line_count=models.Count("journal_entry_lines")
).filter(line_count__lt=2)
```

### Fix Strategy

**For transactions with 0 lines:**

- Delegates to `journal_entry_service.create_journal_entry_for_transaction()`
- Uses the transaction's `chart_of_account` field or uncategorized account
- Creates properly balanced debit and credit entries

**For transactions with 1 line:**

- Analyzes the existing line to determine what's missing
- Creates the offsetting entry using the bank account's chart of account
- Ensures amounts are balanced (opposite signs for debit/credit)
- For MONEY_IN: if existing line is DEBIT (bank), creates CREDIT (other); if existing line is CREDIT (other), creates DEBIT (bank)
- For MONEY_OUT: if existing line is DEBIT (other), creates CREDIT (bank); if existing line is CREDIT (bank), creates DEBIT (other)

**Note:** Transactions without a bank account chart of account will be skipped with a warning message.

## Testing

Comprehensive test coverage is available in:
```
src/tests/system/transactions/commands/test_validate_transaction_journal_entries.py
```

Run the tests with:
```bash
poetry run pytest src/tests/system/transactions/commands/test_validate_transaction_journal_entries.py -v
```

## Related Models

- `Transaction` - Located in `fintruck.apps.transaction.models.transaction`
- `JournalEntryLine` - Located in `fintruck.journal_entries.models`
- `ChartOfAccount` - Located in `fintruck.apps.chart_of_account.models`
- Relationship: `Transaction.journal_entry_lines` (reverse foreign key)

## Related Services

- `JournalEntryService` - Handles journal entry creation logic
- `journal_entry_service.create_journal_entry_for_transaction()` - Creates balanced journal entries
- `journal_entry_service.get_chart_of_account_for_transaction()` - Determines appropriate chart of account

## See Also

- [Transaction Model Documentation](../../src/fintruck/apps/transaction/models/transaction.py)
- [Journal Entry Models](../../src/fintruck/journal_entries/models.py)
- [Journal Entry Service](../../src/fintruck/journal_entries/services.py)
- [Double-Entry Bookkeeping Principles](https://en.wikipedia.org/wiki/Double-entry_bookkeeping)
