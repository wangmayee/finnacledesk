# Module 4: Requirement Verification Questions

## Question 1: Date comparison boundary
When comparing the expense date against the 30-day deadline, should we:

A. Count calendar days inclusively (expense on Nov 9, today Dec 9 = exactly 30 days, passes)  
B. Count business days only  
C. Use a different calculation  
D. Other (please describe)

**Recommended:** A - The test `test_thirty_days_old_passes()` shows expense_date="2026-11-09" with today=2026-12-09 should pass, which is exactly 30 days.

**Reasoning:** The rule says "at most max_age_days old" and the test confirms 30 days passes, 31 fails.

[Answer]:A

---

## Question 2: Vendor normalization for duplicates
To normalize vendor names (ignore capitals and extra spaces), should we:

A. Convert to lowercase and collapse multiple spaces to one: "Cafe  Aroma " → "cafe aroma"  
B. Remove all spaces entirely: "Cafe  Aroma " → "cafearoma"  
C. Keep leading/trailing spaces but normalize internal spaces  
D. Other (please describe)

**Recommended:** A - The test shows "Cafe  Aroma " (with extra spaces and trailing space) matching "CAFE AROMA", so we normalize to lowercase and collapse spaces.

**Reasoning:** The docstring says "ignoring capitals and extra spaces", which means case-insensitive and space-normalized comparison.

[Answer]:A

---

## Question 3: Check result details
For the "checked" field in each check, should we show:

A. Both values being compared: "₹2,600 against limit ₹2,500 for grade 3"  
B. Just the fact being checked: "amount within grade 3 limit"  
C. Minimal detail: "FIN-001 check"  
D. Other (please describe)

**Recommended:** A - The test `test_each_check_says_what_was_compared()` requires that each check has a non-empty "checked" field, and `claim_decision.py` shows detailed comparisons like "₹1,200 against the limit of ₹2,000".

**Reasoning:** Detailed comparison helps the student (and managers) understand exactly what was evaluated.

[Answer]:A

---

## Question 4: Multiple rule failures
If a claim fails multiple rules (e.g., over limit AND duplicate), should we:

A. Report only the first failure encountered (order: FIN-001, then FIN-003, then FIN-008)  
B. Report the most severe failure (duplicates trump other failures)  
C. Report all failures in the checks array  
D. Other (please describe)

**Recommended:** C for checks (all checks run), B for decision - The test `test_a_duplicate_wins_over_the_deadline()` shows that when both FIN-008 (duplicate) and FIN-003 (deadline) fail, the decision is "refused" with decided_by "FIN-008".

**Reasoning:** All checks should run to provide full information, but the final decision/decided_by follows the priority (duplicate > deadline > over-limit).

[Answer]:C for checks, B for decision

---

## Question 5: Empty or missing grade handling
When an employee has an empty or missing grade (grade=""), should we:

A. Send to "manager_review" with decided_by ""  
B. Refuse with decided_by "FIN-001"  
C. Try to approve if other rules pass  
D. Other (please describe)

**Recommended:** A - The test `test_no_known_limit_for_the_grade_goes_to_the_manager()` shows grade="" results in "manager_review", and the docstring says "anything not clearly fine goes to a person, never to approval".

**Reasoning:** Without a known limit, we cannot verify FIN-001, so it's not clearly fine.

[Answer]:A

---

## Assumptions

1. **Date objects:** The `expense_date` field in claims is a string "YYYY-MM-DD", and `today` parameter is a `datetime.date` object. We'll parse the string to compare as dates.

2. **Earlier claims format:** Each claim in `earlier_claims` has at least "vendor" and "expense_date" fields with the same format as the current claim.

3. **Amount is numeric:** The `amount` field is already a number (int or float), not a string.

4. **Rules structure:** The `rules` dict has exactly the structure shown in the tests: `{"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}`.

5. **Check order matters:** The checks array should contain FIN-001, FIN-003, FIN-008 in that order, as shown in the test.

6. **All checks run:** Even if one check fails, we run all three checks and include all results in the checks array. The decision logic uses the results to determine the final decision.
