# Code Generation Plan - Module 5

## Pre-implementation

- [x] Add required imports to `links.py`: `import hmac` and `import hashlib`

## Step 1: Implement `sign()`

- [x] Encode the payload string to UTF-8 bytes: `payload_bytes = payload.encode('utf-8')`
- [x] Create HMAC-SHA256: `h = hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return hex digest: `return h.hexdigest()`
- [x] The hexdigest() method automatically returns lowercase hex

## Step 2: Implement `make_token()`

- [x] Build the payload string by concatenating with dots: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Call sign() to get the signature: `signature = sign(payload, key)`
- [x] Return the complete token: `return f"{payload}.{signature}"`

## Step 3: Implement `check_token()`

This is the most complex function with multiple validation steps.

### Format validation
- [x] Strip whitespace from token and split by dot: `parts = token.strip().split('.')`
- [x] Check for exactly 4 parts: if `len(parts) != 4`, return `("invalid", "", "")`
- [x] Unpack parts: `claim_id, decision, expiry_str, provided_sig = parts`

### Component validation
- [x] Validate claim_id starts with "EXP-": if not `claim_id.startswith("EXP-")`, return `("invalid", "", "")`
- [x] Validate decision is "approve" or "reject": if `decision not in ("approve", "reject")`, return `("invalid", "", "")`
- [x] Validate expiry is 1-12 digits: if not `expiry_str.isdigit()` or `len(expiry_str) < 1` or `len(expiry_str) > 12`, return `("invalid", "", "")`
- [x] Validate signature is exactly 64 hex characters: if `len(provided_sig) != 64` or not all chars in "0123456789abcdefABCDEF", return `("invalid", "", "")`

### Signature validation (before expiry check to fail fast)
- [x] Reconstruct payload from first three parts: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures using constant-time comparison: `if not hmac.compare_digest(expected_sig, provided_sig.lower()):`
- [x] If signatures don't match, return `("invalid", "", "")`

### Expiry validation
- [x] Parse expiry as integer: `expires_at = int(expiry_str)`
- [x] Check if expired (now is at or after expiry): `if now >= expires_at:`
- [x] If expired, return `("expired", claim_id, decision)`

### Success case
- [x] Return `("ok", claim_id, decision)`

## Step 4: Implement `record_decision()`

- [x] Execute guarded UPDATE with parameterized query: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Check row count to determine if this was the first click: `first_click = cursor.rowcount == 1`
- [x] Return the boolean: `return first_click`
- [x] Do NOT call `conn.commit()` - the caller manages the transaction

## Post-implementation Testing

- [ ] Run module tests: `uv run pytest tests/test_module5.py -v`
- [ ] Run all tests: `uv run pytest`
- [ ] Run check.py: `uv run check.py`
- [ ] Manual test: `uv run approvals.py list`
- [ ] Manual test: `uv run approvals.py decide "<approve_link>"` twice

## Verification Points

- [ ] `hmac.compare_digest()` is used for signature comparison (never `==`)
- [ ] `record_decision()` uses one guarded UPDATE with WHERE clause including `status = 'manager_review'`
- [ ] `record_decision()` does not call `commit()`
- [ ] No logging or printing of the key
- [ ] Only `links.py` is modified
