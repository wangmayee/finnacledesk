# Module 4: Code Generation Plan

## Implementation Steps for decide_claim()

### Step 1: Parse the expense date
- [x] Parse claim["expense_date"] string (format "YYYY-MM-DD") to a datetime.date object using datetime.strptime()
- [x] Handle the conversion in a single line for efficiency

### Step 2: Build the duplicate detection set
- [x] Create a set comprehension from earlier_claims
- [x] For each earlier claim, normalize the vendor: convert to lowercase and collapse spaces using " ".join(vendor.lower().split())
- [x] Store tuples of (normalized_vendor, expense_date) in the set
- [x] This set is built once, making each duplicate check O(1)

### Step 3: Normalize the current claim's vendor
- [x] Apply the same normalization to claim["vendor"]: " ".join(claim["vendor"].lower().split())
- [x] Store in a variable for reuse in the duplicate check

### Step 4: Check FIN-001 (meal limit)
- [x] Get the meal limit for claim["grade"] from rules["meal_limit"]
- [x] If grade not in rules["meal_limit"], limit is None
- [x] Compare claim["amount"] <= limit (passes if limit exists and amount within it)
- [x] Build check dict: rule_id="FIN-001", name="Meal limit for grade", checked=detailed comparison string, passed=bool
- [x] The "checked" string shows the amount, limit, and grade (e.g., "₹2,500 against limit ₹2,500 for grade 3")

### Step 5: Check FIN-003 (deadline)
- [x] Calculate age in days: (today - expense_date).days
- [x] Compare age <= rules["max_age_days"] (30 days passes, 31+ fails)
- [x] Build check dict: rule_id="FIN-003", name="Expense within 30 days", checked=age comparison string, passed=bool
- [x] The "checked" string shows the age in days and the limit

### Step 6: Check FIN-008 (duplicate)
- [x] Check if (normalized_vendor, claim["expense_date"]) is in the earlier claims set
- [x] passed = not in set (passes if NOT a duplicate)
- [x] Build check dict: rule_id="FIN-008", name="Not a duplicate claim", checked=description, passed=bool
- [x] The "checked" string describes the vendor and date being checked

### Step 7: Determine decision and decided_by
- [x] Check if FIN-008 failed (duplicate): decision="refused", decided_by="FIN-008"
- [x] Else if FIN-003 failed (deadline): decision="refused", decided_by="FIN-003"
- [x] Else if FIN-001 passed AND all checks passed: decision="approved", decided_by="AUTO-001"
- [x] Else (FIN-001 failed or grade unknown): decision="manager_review", decided_by=""
- [x] This implements the priority: duplicate > deadline > over-limit/unknown

### Step 8: Return the result dict
- [x] Return {"decision": decision, "decided_by": decided_by, "checks": [check1, check2, check3]}
- [x] Checks must be in order: FIN-001, FIN-003, FIN-008

## Verification After Implementation
- Run `uv run pytest tests/test_module4.py` to verify all 11 tests pass
- Run `uv run pytest` to ensure no regression in earlier modules
- Run the integration test with RC-14.png
- Run `uv run check.py` to verify code quality
