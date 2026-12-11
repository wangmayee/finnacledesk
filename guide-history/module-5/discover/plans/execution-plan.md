# Execution Plan - Module 5

## Files to Change

### 1. `links.py` (ONLY file changed)
Implement four functions:
- `sign(payload: str, key: bytes) -> str`
- `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`
- `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`
- `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`

**Imports needed:** Add `import hmac` and `import hashlib` at the top of the file.

## Implementation Order

### Step 1: Implement `sign()`
This is the foundation. It computes HMAC-SHA256 of a string payload.
- Encode payload to UTF-8 bytes
- Use `hmac.new(key, payload_bytes, hashlib.sha256)`
- Return `.hexdigest()` (automatically lowercase)

### Step 2: Implement `make_token()`
Builds on `sign()`. Assembles the four-part token.
- Concatenate `{claim_id}.{decision}.{expires_at}` as the payload
- Call `sign(payload, key)` to get the signature
- Return `{payload}.{signature}`

### Step 3: Implement `check_token()`
Most complex function. Validates format, signature, and expiry.
- Split token by `.` and check for exactly 4 parts
- Validate each part: claim ID pattern, decision values, expiry digits, signature length and hex characters
- Recompute signature of first three parts using `sign()`
- Compare with `hmac.compare_digest(computed, provided)` (constant-time comparison)
- If signature invalid, return `("invalid", "", "")`
- Parse expiry as int and compare with `now >= expires_at`
- If expired, return `("expired", claim_id, decision)`
- Otherwise return `("ok", claim_id, decision)`

### Step 4: Implement `record_decision()`
Atomic UPDATE with guarded WHERE clause.
- Execute `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Get `cursor.rowcount`
- Return `True` if rowcount is 1, `False` otherwise
- Do not commit

## Tests to Run

1. **Module 5 tests:** `uv run pytest tests/test_module5.py -v`
   - Validates all four functions with various edge cases
   - Expected: 9 tests pass

2. **All tests:** `uv run pytest`
   - Ensures we didn't break earlier modules
   - Expected: All tests pass

3. **Manual approval flow:** `uv run approvals.py list`
   - Shows waiting claims with Approve/Reject links
   - Expected: At least one claim (RC-10 as E013) waiting

4. **Decision recording:** `uv run approvals.py decide "<approve_link>"`
   - First run: "Decision recorded: approved"
   - Second run: "Decision already recorded"

5. **Code quality:** `uv run check.py`
   - Expected: All lines PASS

## What We Will NOT Do

- Change any file other than `links.py` (the given files work correctly)
- Modify `tests/test_module5.py` (it's locked)
- Add logging or printing of the secret key
- Add key rotation or management features
- Add extra validation beyond what the tests require
- Create new tables or modify the database schema
- Handle transaction management in `record_decision()` (caller owns it)

## Success Criteria

The module is complete when:
1. All 9 tests in `test_module5.py` pass
2. All existing tests still pass
3. Manual approval flow works (list shows links, decide works, second click fails gracefully)
4. `check.py` passes
5. No secrets in staged files
