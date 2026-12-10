# Requirements - Module 3a: Employee Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims. The tool enforces data privacy: an employee can only see their own claims, never another employee's data.

## Functional Requirements

### FR1: Tool Returns Employee's Own Claims
The tool reads `data/expense_claims.csv` and returns only the claims where `employee_id` matches the asker's ID. Each claim includes all CSV fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, and submitted_on.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033.

### FR2: Claims Sorted Newest First
Claims are sorted by `submitted_on` date in descending order (newest claim first).

**Test:** `test_claims_come_newest_first` verifies E012's claims return as [EXP-0031, EXP-0027], matching their submission dates.

### FR3: Tool Has No Inputs
The tool accepts no arguments. The Pydantic input model has no fields, preventing the AI model from specifying which employee's data to fetch.

**Test:** `test_the_tool_takes_no_inputs` checks the tool's inputSchema has no properties.

### FR4: Unknown Employee Returns Empty List
If the asker's employee_id has no claims in the CSV, return an empty JSON array (not an error).

**Test:** `test_an_unknown_employee_gets_no_claims` verifies E999 gets [].

### FR5: All Fields Present in Output
Each claim in the JSON output includes all eight fields from the CSV, with dates as YYYY-MM-DD strings and amounts as numbers in rupees.

**Test:** `test_each_claim_has_the_described_fields` verifies the structure and date format.

### FR6: Tool Exists and Is Callable
The tool appears in the MCP server's tool list as `get_my_expense_claims`.

**Test:** `test_the_tool_exists` checks the tool is listed by the server.

## Guardrails

### G1: Asker Identity from System Only
**What must never happen:** The AI model must never control which employee's claims are returned.

**How code enforces it:**
- The tool has zero inputs (enforced by an empty Pydantic model)
- The asker's employee_id comes from `ctx.request_context.meta.asker_id`, set by the desk's infrastructure (`mcp_runtime.py`), not from tool arguments
- This field is read with `getattr(ctx.request_context.meta, "asker_id", None)`

**Test:** `test_the_tool_takes_no_inputs` confirms no arguments exist. The pattern itself prevents the model from accessing other employees' data.

### G2: Calls Without Asker Are Refused
**What must never happen:** The tool must not return data when the caller's identity is unknown.

**How code enforces it:**
- If `asker_id` is None or missing, the tool raises an error immediately
- The error message includes the word "asker" to make the problem clear

**Test:** `test_a_call_with_no_asker_is_refused` verifies the tool returns `isError=True` and mentions "asker" in the error text.

### G3: No Logging to Standard Output
**What must never happen:** The MCP server must not break its JSON protocol by printing to stdout.

**How code enforces it:**
- All logging uses Python's `logging` module with `logger.info()` or `logger.error()`, which write to stderr
- No `print()` statements in the tool code

**Test:** Manual verification during development. The MCP protocol breaks immediately if anything prints to stdout, so pytest would fail to connect.

## Summary
This tool gives the desk its first access to private employee data. The security model is simple: the tool learns who is asking from the system (the `_meta` field), never from the AI model. The model cannot supply arguments, so it cannot name an employee. This pattern will extend to other private-data tools in later modules.
