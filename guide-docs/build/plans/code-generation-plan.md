# Code Generation Plan - Module 3a

## Steps

### Step 1: Create `expense_claims.py` helper module
- [x] Create new file `expense_claims.py` in the project root
- [x] Import `csv` and `pathlib` modules
- [x] Add function `get_claims_for(employee_id: str) -> list[dict]` that:
  - Opens `data/expense_claims.csv` using csv.DictReader
  - Filters rows where `employee_id` matches the parameter
  - Converts `amount` field from string to float for each claim
  - Sorts claims by `submitted_on` date in descending order (newest first)
  - Returns list of claim dictionaries
  - Returns empty list if employee has no claims

**Why this order:** We need the helper function before we can call it from the tool.

### Step 2: Add empty Pydantic input model to `server.py`
- [x] After the existing `SearchHandbookInput` class, add `GetMyExpenseClaimsInput(BaseModel)` with no fields
- [x] Add docstring: "The checked input of get_my_expense_claims (which takes no input)."

**Why this order:** Define the input model before the tool function that uses it.

### Step 3: Add the tool function to `server.py`
- [x] Import `expense_claims` module at the top of the file
- [x] After the `search_handbook` tool, add the `@mcp.tool()` decorated function `get_my_expense_claims`
- [x] Function signature: `get_my_expense_claims(ctx: Context) -> str:` (no input parameters)
- [x] Add comprehensive docstring for the AI model that includes:
  - What the tool returns (employee's own expense claims)
  - That it takes no input
  - List of all 8 fields returned with their formats
  - Date format (YYYY-MM-DD)
  - Amount format (rupees, as numbers)
- [x] Function body:
  - Get asker_id: `asker = getattr(ctx.request_context.meta, "asker_id", None)`
  - If asker is None: `raise ValueError("get_my_expense_claims requires an asker_id in request meta")`
  - Log the call: `logger.info("get_my_expense_claims called by %s", asker)`
  - Get claims: `claims = expense_claims.get_claims_for(asker)`
  - Return JSON: `return json.dumps(claims, ensure_ascii=False)`

**Why this order:** Implement the tool following the exact pattern of `search_handbook`.

### Step 4: Run tests and verify
- [ ] Run `uv run pytest tests/test_module3a.py` and confirm all 7 tests pass
- [ ] Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033
- [ ] Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 and EXP-0027 (in that order)
- [ ] Run `uv run check.py` and confirm all checks pass

**Why this order:** Verify the implementation meets all requirements before marking complete.

## Technical Decisions

**CSV Reading:** Use Python's built-in `csv.DictReader` which returns each row as a dictionary - simple and matches what we need to return as JSON.

**Sorting:** Parse the `submitted_on` field as a string and sort - since the dates are in YYYY-MM-DD format, string sorting gives correct chronological order.

**Amount Conversion:** Convert to `float` to handle any decimal amounts (like 1840.50), though current data has integers.

**Error Message:** Include "asker" in the ValueError message to make the error searchable and clear (required by test).

**Logging:** Use `logger.info()` exactly like `search_handbook` does - writes to stderr, includes who called the tool.

**No Input Validation:** The empty Pydantic model and Context-only signature mean there's nothing for the model to pass, so no validation needed beyond checking asker_id.
