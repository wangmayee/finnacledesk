# Requirements - Module 5: Signed Links and First Click Wins

## Goal
Implement four security functions in `links.py` that create and validate signed approval links, ensuring links cannot be forged and that manager decisions are recorded exactly once.

## Functional Requirements

### FR1: Sign payloads with HMAC-SHA256
`sign(payload: str, key: bytes) -> str` creates a cryptographic signature.
- Encode the payload string as UTF-8 bytes
- Compute HMAC-SHA256 using the provided key
- Return the signature as 64 lowercase hexadecimal characters
- **Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the exact signature for a known input, checks that different payloads and keys produce different signatures, and confirms all characters are hex digits.

### FR2: Create signed tokens
`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str` assembles a signed token.
- Build the payload: `{claim_id}.{decision}.{expires_at}`
- Append the signature: `{payload}.{sign(payload, key)}`
- Return the complete token with four dot-separated parts
- **Test:** `test_a_good_link_works()` verifies the token format and that it passes validation.

### FR3: Validate tokens
`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]` validates a token and returns `(outcome, claim_id, decision)`.
- **Format validation:** Token must have exactly 4 dot-separated parts; claim ID starts with "EXP-"; decision is "approve" or "reject"; expiry is 1-12 digits; signature is exactly 64 hexadecimal characters (lowercase or uppercase).
- **Signature validation:** Recompute the signature of the first three parts and compare with `hmac.compare_digest()` to prevent timing attacks. If invalid, return `("invalid", "", "")`.
- **Expiry validation:** If `now >= expires_at`, return `("expired", claim_id, decision)`.
- **Success:** Return `("ok", claim_id, decision)`.
- **Test:** `test_a_changed_letter_is_refused()` tests tampering detection; `test_a_link_signed_with_another_key_is_refused()` tests key validation; `test_a_badly_formed_token_is_refused()` tests format validation; `test_an_expired_link_is_refused()` tests expiry.

### FR4: Record decisions with first-click-wins
`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool` records the manager's decision atomically.
- Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Check the row count: 1 means this was the first click (return True); 0 means already decided (return False)
- Do not commit the transaction; the caller owns it
- **Test:** `test_the_first_click_records_the_decision()` verifies the first click updates the database; `test_a_second_click_changes_nothing()` verifies the second click returns False and leaves the database unchanged; `test_a_claim_that_is_not_waiting_is_never_changed()` verifies claims not in `manager_review` status are never modified.

## Guardrails

### G1: Prevent timing attacks on signatures
**Risk:** An attacker might forge signatures by measuring how long comparisons take to find matching characters.
**Mitigation:** Always use `hmac.compare_digest()` to compare signatures, never `==`. This function takes constant time regardless of where strings differ.
**Enforcement:** Code review and the locked test requirement.

### G2: Prevent race conditions in decision recording
**Risk:** Two clicks at the same moment might both see `status = 'manager_review'` and both update the database.
**Mitigation:** Use one atomic UPDATE with `WHERE status = 'manager_review'` in the WHERE clause. SQLite's row-level locking ensures only one UPDATE succeeds. The row count tells us which click was first.
**Enforcement:** The function uses a single guarded UPDATE, never read-then-write. The caller (`approvals.py`) wraps this in `BEGIN IMMEDIATE` for transaction isolation.

### G3: Never expose the secret key
**Risk:** Logging or printing the key would let an attacker forge links.
**Mitigation:** The key never appears in function parameters that might be logged, never in return values, never in print statements. `approvals.py` loads it from `data/approval.key` (which is in `.gitignore`) and passes it to functions only as a bytes parameter.
**Enforcement:** Code review and the finish checklist checks that no key patterns appear in staged files.

### G4: Fail fast on invalid signatures
**Risk:** Checking expiry on a token with an invalid signature might leak information to attackers.
**Mitigation:** `check_token()` validates signature before checking expiry. Invalid signatures return immediately without revealing whether the expiry was valid.
**Enforcement:** Implementation order in the function.

## Out of Scope
- Key rotation or key management (the key is created once by `approvals.py`)
- Link revocation (expired links simply fail validation)
- Audit logging of decision attempts (the caller handles logging)
- Input sanitization beyond format checks (SQL injection is impossible due to parameterized queries)
