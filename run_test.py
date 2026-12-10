"""Quick test runner for module 4"""
import sys
from datetime import date
from claim_rules import decide_claim

RULES = {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
TODAY = date(2026, 12, 9)

def claim(amount=1200, expense_date="2026-12-07", vendor="Cafe Aroma", grade="3"):
    return {"employee_id": "E012", "grade": grade, "vendor": vendor, "expense_date": expense_date, "amount": amount}

def decide(c, earlier=()):
    return decide_claim(c, RULES, list(earlier), TODAY)

# Test 1: passes all three rules
result = decide(claim())
assert (result["decision"], result["decided_by"]) == ("approved", "AUTO-001")
assert [c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]
assert all(c["passed"] for c in result["checks"])
print("✓ Test 1: claim that passes all three rules")

# Test 2: exactly at limit
assert decide(claim(amount=2500))["decision"] == "approved"
print("✓ Test 2: exactly at the meal limit passes")

# Test 3: one over limit
result = decide(claim(amount=2501))
assert (result["decision"], result["decided_by"]) == ("manager_review", "")
assert not result["checks"][0]["passed"]
print("✓ Test 3: one rupee over limit goes to manager")

# Test 4: limit depends on grade
assert decide(claim(amount=1800, grade="1"))["decision"] == "manager_review"
assert decide(claim(amount=1800, grade="2"))["decision"] == "approved"
print("✓ Test 4: limit depends on grade")

# Test 5: no known limit
assert decide(claim(grade=""))["decision"] == "manager_review"
print("✓ Test 5: no known limit goes to manager")

# Test 6: 30 days old passes
assert decide(claim(expense_date="2026-11-09"))["decision"] == "approved"
print("✓ Test 6: thirty days old passes")

# Test 7: 31 days old refused
result = decide(claim(expense_date="2026-11-08"))
assert (result["decision"], result["decided_by"]) == ("refused", "FIN-003")
print("✓ Test 7: thirty-one days old refused by FIN-003")

# Test 8: duplicate refused
earlier = [{"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}]
result = decide(claim(vendor="Cafe  Aroma "), earlier)
assert (result["decision"], result["decided_by"]) == ("refused", "FIN-008")
print("✓ Test 8: duplicate refused by FIN-008")

# Test 9: same vendor different day
earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-12-02"}]
assert decide(claim(), earlier)["decision"] == "approved"
print("✓ Test 9: same vendor on another day is not duplicate")

# Test 10: duplicate wins over deadline
earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-11-01"}]
assert decide(claim(expense_date="2026-11-01"), earlier)["decided_by"] == "FIN-008"
print("✓ Test 10: duplicate wins over deadline")

# Test 11: each check says what was compared
for check in decide(claim(amount=2600))["checks"]:
    assert check["checked"] and isinstance(check["passed"], bool)
print("✓ Test 11: each check says what was compared")

print("\n✅ All 11 tests passed!")
