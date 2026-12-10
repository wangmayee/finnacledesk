# Execution Plan - Module 3a

## Files to Add

### 1. `expense_claims.py` (new helper module)
A simple module that reads `data/expense_claims.csv` and returns claims for a given employee, sorted newest first. This follows the pattern of `handbook_search.py` - keep data access logic separate from the MCP tool declaration.

**Why:** Separates CSV reading logic from the tool, making the code testable and the tool function clean.

## Files to Change

### 2. `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This includes:
- An empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- The `@mcp.tool()` decorated function that:
  - Reads asker_id from `ctx.request_context.meta` using `getattr()`
  - Raises an error if asker_id is None
  - Calls the helper module to get claims
  - Returns claims as JSON string
- A detailed docstring describing the tool for the AI model

**Why:** This is the only file that needs to change to add an MCP tool, per the module requirements.

## Tests to Write

All tests already exist in the locked file `tests/test_module3a.py`. The seven tests cover:
- Tool exists in server's tool list
- Employee sees only their own claims
- Claims come newest first
- Each claim has all required fields
- Tool takes no inputs
- Call without asker is refused
- Unknown employee gets empty list

We'll verify these pass but won't modify the test file.

## What We Will NOT Do

- ❌ Modify `mcp_runtime.py` - it already passes asker_id correctly
- ❌ Modify `handler.py` - Module 3b will integrate the tool into the agent
- ❌ Change the locked test file `tests/test_module3a.py`
- ❌ Add caching or optimization - the dataset is tiny (6 claims)
- ❌ Add CSV validation beyond what's needed to pass tests
- ❌ Modify the existing `search_handbook` tool or its helper

## Execution Order

1. Create `expense_claims.py` with function to read and filter claims
2. Add the tool to `server.py` following the `search_handbook` pattern
3. Run `pytest tests/test_module3a.py` to verify all tests pass
4. Run `tools_check.py` commands to manually verify correct data
5. Run `check.py` to verify the full system still works

This is one small unit of work: adding one tool with its helper module.
