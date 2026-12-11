# Module 4 Execution Plan

## Files to Change

### 1. `claim_rules.py` - Implement decide_claim()
Replace the `raise NotImplementedError` with the full implementation of the three business rules.

**Changes:**
- Parse expense_date string to datetime.date object
- Build a set of (normalized_vendor, date) tuples from earlier_claims for duplicate detection
- Check FIN-001: amount against meal_limit for the employee's grade
- Check FIN-003: expense date within max_age_days (30 days)
- Check FIN-008: (vendor, date) not in earlier claims set
- Build checks array with rule_id, name, checked, passed for each rule
- Determine decision and decided_by based on check results and priority
- Return dict with decision, decided_by, checks

## Tests to Run

### Module 4 tests
- `uv run pytest tests/test_module4.py` - All 11 tests must pass

### Integration tests
- `uv run pytest` - All earlier module tests must still pass
- `uv run ask.py --receipt receipts/RC-14.png --as E012` → then `uv run ask.py "Yes, file it" --as E012` - Should show "Approved automatically (AUTO-001)"

### Code quality
- `uv run check.py` - All checks must pass

## What We Will Not Do

- Change any other files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py`)
- Add additional features beyond the three rules
- Modify the function signature or return structure
- Add logging, database calls, or external dependencies
- Create additional validation beyond the three specified rules
