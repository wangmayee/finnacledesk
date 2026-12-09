# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
Fill in the body of `call_gemini(message_text, system_instruction)` function. The imports, constants, error class, and `@traceable` decorator are already in place and won't change.

**What I'll add:**
- Timing logic to measure call duration including retries
- Gemini client initialization with API key from environment
- API call using `client.models.generate_content()` with proper parameters
- Token count extraction from response `usage_metadata`
- Return dict with `reply`, `usage_metadata`, and `duration`
- Retry decorator with exponential backoff (3 attempts max)
- Exception handling to raise `GeminiAPIError` after retry exhaustion

**What stays unchanged:**
- All imports at the top
- `MODEL_NAME` constant
- `GeminiAPIError` class definition
- The `@traceable` decorator line
- Function signature and docstring

## Tests to Run

### Existing tests (must all pass)
1. `uv run pytest tests/test_module1.py` - all 7 tests except the live one
   - Basic answer return
   - Real token count extraction
   - Correct parameters sent to Gemini
   - Duration measurement
   - Single retry on failure
   - Three attempts then error

2. Manual test via CLI: `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Should print JSON response with reply and usage showing real token counts > 0

3. `uv run check.py` - all 7 checks must pass
   - Environment settings
   - Chat page loads
   - Employees endpoint works
   - Chat endpoint returns reply, steps, usage
   - Gemini API responds
   - LangSmith tracing configured
   - Handler function returns reply

### Live test (optional)
- `uv run pytest tests/test_module1.py::test_live_gemini_answers -m live` with RUN_LIVE=1
- Only runs if environment variable is set

## What I Will NOT Do

- Change any files other than `gemini_client.py`
- Modify the locked test file `tests/test_module1.py`
- Alter `handler.py`, `main.py`, `ask.py`, `check.py` or `ui/` folder
- Change library versions in `pyproject.toml`
- Modify the `@traceable` decorator
- Add new dependencies
- Change the function signature or docstring
- Create additional modules or refactor existing code
- Add extra features beyond the core requirements

## Implementation Approach

This is a single unit of work: implementing one function body. The strategy is:
1. Use Python's `time.time()` to track start and end for duration
2. Apply tenacity's `@retry` decorator for automatic retries
3. Create the Gemini client and call `generate_content()` inside the function
4. Extract text using `.text` attribute (or empty string if None)
5. Map usage_metadata fields to the expected dict structure
6. Let tenacity handle the retries; catch final failure and raise GeminiAPIError
7. Return the dict with all three required fields
