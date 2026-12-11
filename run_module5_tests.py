#!/usr/bin/env python
"""Run all test_module5.py tests manually"""
import sys
sys.path.insert(0, '.')

# Import test module
from tests.test_module5 import *

tests = [
    ("test_the_signature_is_hmac_sha256_in_hex", test_the_signature_is_hmac_sha256_in_hex),
    ("test_a_good_link_works", test_a_good_link_works),
    ("test_a_changed_letter_is_refused", test_a_changed_letter_is_refused),
    ("test_a_link_signed_with_another_key_is_refused", test_a_link_signed_with_another_key_is_refused),
    ("test_a_badly_formed_token_is_refused", test_a_badly_formed_token_is_refused),
    ("test_an_expired_link_is_refused", test_an_expired_link_is_refused),
    ("test_the_first_click_records_the_decision", test_the_first_click_records_the_decision),
    ("test_a_second_click_changes_nothing", test_a_second_click_changes_nothing),
    ("test_a_claim_that_is_not_waiting_is_never_changed", test_a_claim_that_is_not_waiting_is_never_changed),
]

passed = 0
failed = 0

for name, test_func in tests:
    try:
        test_func()
        print(f"✓ {name}")
        passed += 1
    except AssertionError as e:
        print(f"✗ {name}: {e}")
        failed += 1
    except Exception as e:
        print(f"✗ {name}: ERROR - {e}")
        failed += 1

print(f"\n{'='*60}")
print(f"Results: {passed} passed, {failed} failed out of {len(tests)} tests")
if failed == 0:
    print("All tests PASSED!")
    sys.exit(0)
else:
    print(f"{failed} test(s) FAILED")
    sys.exit(1)
