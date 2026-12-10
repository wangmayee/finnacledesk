"""Module 4 verification script"""
import sys

print("=" * 60)
print("MODULE 4 VERIFICATION")
print("=" * 60)

# 1. Import test
print("\n1. Testing import...")
try:
    from claim_rules import decide_claim
    print("   ✓ claim_rules.decide_claim imports successfully")
except Exception as e:
    print(f"   ✗ Import failed: {e}")
    sys.exit(1)

# 2. Run all 11 test cases
print("\n2. Running all 11 test cases...")
try:
    from datetime import date
    
    RULES = {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    TODAY = date(2026, 12, 9)
    
    def claim(amount=1200, expense_date="2026-12-07", vendor="Cafe Aroma", grade="3"):
        return {"employee_id": "E012", "grade": grade, "vendor": vendor, "expense_date": expense_date, "amount": amount}
    
    def decide(c, earlier=()):
        return decide_claim(c, RULES, list(earlier), TODAY)
    
    # Test all cases
    tests_passed = 0
    
    result = decide(claim())
    assert (result["decision"], result["decided_by"]) == ("approved", "AUTO-001")
    assert [c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]
    assert all(c["passed"] for c in result["checks"])
    tests_passed += 1
    
    assert decide(claim(amount=2500))["decision"] == "approved"
    tests_passed += 1
    
    result = decide(claim(amount=2501))
    assert (result["decision"], result["decided_by"]) == ("manager_review", "")
    assert not result["checks"][0]["passed"]
    tests_passed += 1
    
    assert decide(claim(amount=1800, grade="1"))["decision"] == "manager_review"
    assert decide(claim(amount=1800, grade="2"))["decision"] == "approved"
    tests_passed += 1
    
    assert decide(claim(grade=""))["decision"] == "manager_review"
    tests_passed += 1
    
    assert decide(claim(expense_date="2026-11-09"))["decision"] == "approved"
    tests_passed += 1
    
    result = decide(claim(expense_date="2026-11-08"))
    assert (result["decision"], result["decided_by"]) == ("refused", "FIN-003")
    tests_passed += 1
    
    earlier = [{"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}]
    result = decide(claim(vendor="Cafe  Aroma "), earlier)
    assert (result["decision"], result["decided_by"]) == ("refused", "FIN-008")
    tests_passed += 1
    
    earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-12-02"}]
    assert decide(claim(), earlier)["decision"] == "approved"
    tests_passed += 1
    
    earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-11-01"}]
    assert decide(claim(expense_date="2026-11-01"), earlier)["decided_by"] == "FIN-008"
    tests_passed += 1
    
    for check in decide(claim(amount=2600))["checks"]:
        assert check["checked"] and isinstance(check["passed"], bool)
    tests_passed += 1
    
    print(f"   ✓ All {tests_passed} tests passed")
    
except AssertionError as e:
    print(f"   ✗ Test failed after {tests_passed} tests")
    import traceback
    traceback.print_exc()
    sys.exit(1)
except Exception as e:
    print(f"   ✗ Error running tests: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 3. Check code quality
print("\n3. Checking code style...")
try:
    import ast
    with open("claim_rules.py", "r") as f:
        code = f.read()
    
    # Verify it parses
    ast.parse(code)
    
    # Check for the key elements
    if "datetime.strptime" in code or "datetime.date" in code:
        print("   ✓ Uses datetime.date for date comparison")
    else:
        print("   ⚠ Warning: May not be using datetime.date")
    
    if "earlier_set" in code or "set(" in code:
        print("   ✓ Uses set for duplicate detection")
    else:
        print("   ⚠ Warning: May not be using set for duplicates")
    
    if ".lower()" in code and ".split()" in code:
        print("   ✓ Normalizes vendor names")
    else:
        print("   ⚠ Warning: May not normalize vendor names")
        
except Exception as e:
    print(f"   ✗ Code quality check failed: {e}")

print("\n" + "=" * 60)
print("✅ MODULE 4 VERIFICATION COMPLETE")
print("=" * 60)
print("\nNext steps:")
print("  • Run: uv run pytest tests/test_module4.py")
print("  • Run: uv run pytest")
print("  • Run: uv run check.py")
print("  • Test integration: uv run ask.py --receipt receipts/RC-14.png --as E012")
