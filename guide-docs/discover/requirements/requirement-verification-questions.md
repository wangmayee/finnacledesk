# Requirements Verification Questions - Module 3a

## Questions

### Q1: CSV Reading Approach
The tool needs to read `data/expense_claims.csv` to fetch claims. Should we:
- **A) Read the CSV directly in the tool function using Python's csv module** (simple, follows the existing pattern)
- B) Create a separate data access module for reuse
- C) Use pandas for CSV reading
- D) Other (please describe)

**Recommended:** A
**Reason:** The `search_handbook` tool shows a simple pattern where helper modules handle data access. We should follow the same pattern: keep the tool function clean and delegate CSV reading to a simple helper.

[Answer]:A

---

### Q2: Empty Fields in CSV
Looking at the data, some fields like `decided_by` can be empty (for pending claims). Should we:
- **A) Return empty string as-is from CSV**
- B) Return None/null for empty fields in JSON
- C) Omit empty fields from the JSON output
- D) Other (please describe)

**Recommended:** A
**Reason:** Keep it simple and consistent - return exactly what's in the CSV. The AI model and frontend can handle empty strings.

[Answer]:A

---

### Q3: Date Format Validation
The CSV has dates in YYYY-MM-DD format already. Should we:
- **A) Return dates as strings exactly as stored in CSV** (simplest)
- B) Parse and validate dates, raising errors for invalid formats
- C) Convert to a different date format
- D) Other (please describe)

**Recommended:** A
**Reason:** The test file expects dates like "2026-12-07" as strings, and the CSV already has this format. No need to parse or validate unless data quality becomes an issue.

[Answer]:A

---

### Q4: Error Logging Detail
When the tool is called without an asker_id, we raise an error. What should we log?
- **A) Log to stderr that the tool was called without asker_id, then raise the error**
- B) Only raise the error, no logging
- C) Log full context including who attempted the call
- D) Other (please describe)

**Recommended:** A
**Reason:** Consistent with the existing `search_handbook` pattern which logs the asker. Logging helps debug issues while keeping the error message clear for the caller.

[Answer]:A

---

### Q5: Amount Field Representation
The CSV has amounts like 650, 900, etc. The description says "amounts in rupees". Should we:
- **A) Return as integer/float exactly as in CSV**
- B) Add currency symbol or suffix (e.g., "650 INR")
- C) Format with commas for thousands
- D) Other (please describe)

**Recommended:** A
**Reason:** Return raw numeric data. The AI model's prompt will explain the currency context. Adding symbols in the tool makes parsing harder.

[Answer]:A

---

### Q6: Performance Consideration
Should we cache the CSV data or read it fresh on every call?
- **A) Read CSV fresh on every call** (simple, correct)
- B) Cache CSV data in memory with a refresh mechanism
- C) Load CSV once at server startup
- D) Other (please describe)

**Recommended:** A
**Reason:** This is a learning module with 6 claims total. Reading a small CSV each time is simple and always correct. The MCP server starts fresh for each request anyway (see `mcp_runtime.py`), so caching wouldn't help.

[Answer]:A

---

## Assumptions

1. **CSV Structure:** The `data/expense_claims.csv` file structure won't change during this module (fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on).

2. **Sorting:** "Newest first" means sorting by `submitted_on` date in descending order, since that's when the claim entered the system.

3. **Non-existent Employee:** If an employee_id has no claims, return an empty list (not an error), as shown in the test `test_an_unknown_employee_gets_no_claims`.

4. **Data Types:** All CSV fields return as strings in JSON, except amount which should be numeric (int or float depending on the value).

5. **File Path:** The CSV is at `data/expense_claims.csv` relative to the project root, accessible from the MCP server's working directory.

6. **No Schema Changes:** We're only adding one tool to `server.py`, not modifying the existing infrastructure.
