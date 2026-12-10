import os
import sys

# Simple syntax check
try:
    import claim_rules
    print("✓ claim_rules.py imports successfully")
    
    # Test a simple case
    from datetime import date
    result = claim_rules.decide_claim(
        {"employee_id": "E012", "grade": "3", "vendor": "Test", "expense_date": "2026-12-07", "amount": 1000},
        {"meal_limit": {"3": 2500.0}, "max_age_days": 30},
        [],
        date(2026, 12, 9)
    )
    print(f"✓ Function returns: {result['decision']}")
    print("✓ No syntax errors")
    sys.exit(0)
except SyntaxError as e:
    print(f"✗ Syntax error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"✗ Runtime error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
