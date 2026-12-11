#!/usr/bin/env python
"""Quick test of the four functions"""
import sqlite3
from links import sign, make_token, check_token, record_decision

KEY = b"k" * 32
NOW = 1_800_000_000
LATER = NOW + 48 * 3600

print("Test 1: sign()")
sig = sign("EXP-0035.approve.1800172800", KEY)
expected = "c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"
print(f"  Result: {sig}")
print(f"  Expected: {expected}")
print(f"  PASS: {sig == expected}")

print("\nTest 2: make_token()")
token = make_token("EXP-0035", "approve", LATER, KEY)
print(f"  Token: {token}")
print(f"  Parts: {token.count('.')}")
print(f"  PASS: {token.startswith('EXP-0035.approve.') and token.count('.') == 3}")

print("\nTest 3: check_token() - valid")
outcome, claim_id, decision = check_token(token, KEY, NOW)
print(f"  Outcome: {outcome}, Claim: {claim_id}, Decision: {decision}")
print(f"  PASS: {outcome == 'ok' and claim_id == 'EXP-0035' and decision == 'approve'}")

print("\nTest 4: check_token() - tampered")
tampered = token[:-1] + ("0" if token[-1] != "0" else "1")
outcome, claim_id, decision = check_token(tampered, KEY, NOW)
print(f"  Outcome: {outcome}")
print(f"  PASS: {outcome == 'invalid'}")

print("\nTest 5: check_token() - expired")
expired_token = make_token("EXP-0035", "reject", NOW - 1, KEY)
outcome, claim_id, decision = check_token(expired_token, KEY, NOW)
print(f"  Outcome: {outcome}, Claim: {claim_id}, Decision: {decision}")
print(f"  PASS: {outcome == 'expired' and claim_id == 'EXP-0035'}")

print("\nTest 6: record_decision() - first click")
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE claims (claim_id TEXT PRIMARY KEY, status TEXT, decided_by TEXT)")
conn.execute("INSERT INTO claims VALUES ('EXP-0035', 'manager_review', '')")
first = record_decision(conn, "EXP-0035", "approved")
status, decided = conn.execute("SELECT status, decided_by FROM claims").fetchone()
print(f"  First click result: {first}")
print(f"  Status: {status}, Decided by: {decided}")
print(f"  PASS: {first and status == 'approved' and decided == 'manager'}")

print("\nTest 7: record_decision() - second click")
second = record_decision(conn, "EXP-0035", "rejected")
status, decided = conn.execute("SELECT status, decided_by FROM claims").fetchone()
print(f"  Second click result: {second}")
print(f"  Status: {status}")
print(f"  PASS: {not second and status == 'approved'}")

print("\nAll basic tests completed!")
