# Module 4 Requirements: Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to evaluate expense claims against three business rules, returning a decision (approved, refused, or manager_review) that cannot be manipulated by AI input.

## Why Code-Based Decisions Matter
AI models can be fooled by adversarial input. One of our test receipts contains text saying "pre-approved" and "pay now" to trick the AI. By implementing business rules in pure Python code, we ensure decisions are based only on facts (amount, date, vendor, grade), not on what the receipt says about the decision itself.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The function checks if the claim amount is at or below the meal limit for the employee's grade. Limits: Grade 1 = ₹1,500, Grade 2 = ₹2,000, Grade 3 = ₹2,500. If the grade is empty or has no known limit, the claim goes to manager review (not approval). If the amount exceeds the limit, the claim goes to manager review (not approval).

**Test:** `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()`, `test_no_known_limit_for_the_grade_goes_to_the_manager()`

### FR2: Check 30-day deadline (FIN-003)
The function checks if the expense date is at most 30 calendar days before today. An expense exactly 30 days old passes; 31 days old is refused. Dates are compared as `datetime.date` objects, never as strings.

**Test:** `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()`

### FR3: Detect duplicate claims (FIN-008)
The function checks if the employee has already filed a claim with the same vendor and expense date. Vendor names are normalized: lowercase, with extra spaces collapsed ("Cafe  Aroma " matches "CAFE AROMA"). The duplicate check uses a set of (normalized_vendor, date) pairs built once from `earlier_claims` for efficient lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()`

### FR4: Return structured decision
The function returns a dict with:
- `decision`: "approved" (all three rules pass), "refused" (duplicate or deadline failure), or "manager_review" (anything not clearly fine)
- `decided_by`: "AUTO-001" for approved, "FIN-008" for duplicate refusal, "FIN-003" for deadline refusal, "" for manager review
- `checks`: array of three check dicts, one per rule, in order: FIN-001, FIN-003, FIN-008

Each check contains:
- `rule_id`: the rule identifier
- `name`: human-readable rule name
- `checked`: what was compared (e.g., "₹2,600 against limit ₹2,500 for grade 3")
- `passed`: True or False

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved()`, `test_each_check_says_what_was_compared()`

### FR5: Handle multiple failures with priority
All three checks run, even if one fails. The final decision follows priority: duplicate (FIN-008) > deadline (FIN-003) > over-limit (FIN-001 → manager review). A duplicate that is also past the deadline is refused with decided_by "FIN-008".

**Test:** `test_a_duplicate_wins_over_the_deadline()`

## Guardrails

**G1: Pure function - no external dependencies**  
The function accepts all data as arguments (claim, rules, earlier_claims, today) and performs no I/O: no AI calls, no file access, no database queries, no system clock. This makes it testable, predictable, and impossible to manipulate through external input.  
**Enforced by:** Function signature and implementation review. Tests run without any API keys or database connection.

**G2: Conservative approval - anything unclear goes to a person**  
Only claims that clearly pass all three rules are approved. Any ambiguity (unknown grade, over limit) results in "manager_review", never "approved". This ensures no money is paid without human verification when rules cannot definitively approve.  
**Enforced by:** Explicit checks in code: if grade not in meal_limit dict → manager_review; if amount > limit → manager_review.

**G3: Explicit rule priority for refusals**  
When multiple rules fail, the decided_by field follows a fixed priority (duplicate > deadline), ensuring consistent, traceable decisions.  
**Enforced by:** Code structure checks FIN-008 first for refusals, then FIN-003, then defaults to manager_review.

**G4: Date arithmetic, not string comparison**  
Expense dates are parsed to `datetime.date` objects and compared using date arithmetic. String comparison would fail (e.g., "2026-11-08" > "2026-12-09" as strings).  
**Enforced by:** `datetime.strptime()` to parse expense_date strings, then `(today - expense_date).days` calculation.

**G5: Normalized vendor comparison**  
Vendor names are normalized (lowercase, spaces collapsed) before duplicate detection to prevent evasion through capitalization or spacing differences.  
**Enforced by:** `" ".join(vendor.lower().split())` applied to all vendor names before comparison.

## Success Criteria
1. All tests in `tests/test_module4.py` pass
2. All existing tests (earlier modules) still pass
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` results in "Approved automatically (AUTO-001)"
4. `uv run check.py` passes all checks
