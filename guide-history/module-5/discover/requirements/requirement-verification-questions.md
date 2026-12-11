# Requirement Verification Questions - Module 5

## Question 1: Token validation ordering
When check_token() finds an invalid signature, should it still validate the expiry time?

A. Check signature first, return "invalid" immediately if wrong (don't reveal expiry to attacker)  
B. Check expiry first, return "expired" if past, then check signature  
C. Check both and return whichever is "worse"  
D. Other (please describe)

**Recommended:** A - Fail fast on signature to avoid giving attackers timing information about expiry.

**Reasoning:** A wrong signature means the request is malicious or corrupted. Checking expiry on a bad signature wastes time and might leak whether the token format was at least partially correct.

[Answer]:A

---

## Question 2: Token component validation detail
When validating token format in check_token(), which validation should happen?

A. Exact format: claim ID matches EXP-\d{4}, decision is exactly "approve" or "reject", expiry is 10 digits, signature is 64 lowercase hex  
B. Loose format: claim ID starts with EXP-, decision is approve/reject, expiry is digits, signature is 64 hex chars  
C. Very loose: just split on dots and check there are 4 parts  
D. Other (please describe)

**Recommended:** B - The tests show EXP-0035 (not 4 digits), and reasonable flexibility helps with future changes.

**Reasoning:** Test shows "EXP-0035" which is \d+ not \d{4}. The docstring says "claim IDs look like EXP-0035" and validates decision, expiry digits, and 64 hex chars. This is specific enough for security without being brittle.

[Answer]:B

---

## Question 3: Race condition handling in record_decision()
If two clicks happen at exactly the same moment on different connections, what should record_decision() ensure?

A. Use BEGIN IMMEDIATE or similar to serialize the transactions completely  
B. Rely only on the guarded UPDATE with WHERE status='manager_review' to pick one winner  
C. Add an exclusive table lock before the UPDATE  
D. Other (please describe)

**Recommended:** B - The guarded UPDATE in SQLite is atomic; approvals.py already manages BEGIN IMMEDIATE.

**Reasoning:** approvals.py's decide() function already wraps record_decision() in `BEGIN IMMEDIATE`, which locks the database. The UPDATE with WHERE ensures atomicity. We shouldn't duplicate transaction control since the docstring says "approvals.py runs this inside its own transaction."

[Answer]:B

---

## Question 4: Empty string decision handling
Should record_decision() validate that new_status is not empty?

A. Yes, raise ValueError if empty  
B. No, let the database handle it (trust the caller)  
C. Yes, but just return False instead of raising  
D. Other (please describe)

**Recommended:** B - Trust the caller (approvals.py controls the input from DECISIONS dict).

**Reasoning:** The function signature accepts `new_status: str` with no mention of validation. approvals.py maps "approve"→"approved" and "reject"→"rejected" through the DECISIONS dictionary, so invalid values won't reach this function. Keep it simple.

[Answer]:B

---

## Question 5: Signature key encoding
The key is bytes, but should sign() accept only bytes for the payload or convert strings?

A. Accept str and encode as UTF-8 (as the docstring says)  
B. Accept only bytes  
C. Accept both str and bytes  
D. Other (please describe)

**Recommended:** A - The docstring says "payload (as UTF-8)", so convert str to UTF-8 bytes.

**Reasoning:** The docstring for sign() explicitly states: "The HMAC-SHA256 of payload (as UTF-8)". The payload parameter is `payload: str`, so we should encode it to UTF-8 before hashing.

[Answer]:A

---

## Question 6: Token expiry boundary condition
When check_token() compares now vs expires_at, should expiry be inclusive or exclusive?

A. now >= expires_at means expired (at or after the expiry second counts as expired)  
B. now > expires_at means expired (the expiry second itself is still valid)  
C. Other (please describe)

**Recommended:** A - The test shows `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, so NOW == expires_at is expired.

**Reasoning:** The locked test file has: `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`. This proves that when now equals expires_at, the token is considered expired. The docstring also says "now is at or after the expiry".

[Answer]:A

---

## Assumptions

1. **HMAC output format:** The signature must be lowercase hexadecimal (64 characters). Python's hmac.hexdigest() returns lowercase by default.

2. **Thread safety:** SQLite's row-level locking and the guarded UPDATE WHERE clause together provide the atomicity needed for "first click wins" without additional Python-level locking.

3. **Error handling:** Functions should not raise exceptions for invalid input; check_token() returns ("invalid", "", "") and record_decision() returns False for bad cases.

4. **Claim ID format:** Based on the tests, claim IDs follow the pattern "EXP-" followed by one or more digits (EXP-0035, EXP-0036), not a fixed four-digit format.

5. **Decision values:** The only valid decisions in tokens are "approve" and "reject" (lowercase). The status values stored in the database are "approved" and "rejected" (past tense), which approvals.py handles via its DECISIONS mapping.

6. **No logging:** The functions should not log anything, especially not the key. They are pure logic functions that approvals.py calls.
