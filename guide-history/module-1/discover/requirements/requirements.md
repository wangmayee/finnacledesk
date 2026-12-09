# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini AI and return answers with accurate token counts for cost tracking in LangSmith.

## Functional Requirements

### FR1: Send questions to Gemini and return answers
`call_gemini()` creates a Gemini client with the API key from environment variable `GEMINI_API_KEY`, sends the message text and system instruction to the model, and returns the AI's reply text.

**How tested:** Test `test_it_returns_the_answer` calls `call_gemini()` with a question and verifies the reply field contains Gemini's answer.

### FR2: Report real token counts
The function reads token counts from Gemini's response `usage_metadata` (prompt_token_count, candidates_token_count, total_token_count) and returns them as `input_tokens`, `output_tokens`, and `total_tokens`. These values are never estimated or invented - they come directly from Gemini's billing data.

**How tested:** Test `test_it_returns_the_real_token_counts` checks that the returned `usage_metadata` dict has the three token count fields with values from the response.

### FR3: Retry failed calls automatically
When a call to Gemini fails (network error, rate limit, server overload), the function retries automatically. It makes at most 3 attempts total, waiting longer between each try (1 second, then 2, then 4). After 3 failures, it raises `GeminiAPIError`.

**How tested:** Test `test_a_failure_is_retried` simulates one failure followed by success, verifying 2 calls were made. Test `test_it_gives_up_after_three_attempts` simulates 5 failures and verifies exactly 3 attempts before the exception.

### FR4: Pass message and system instruction correctly
The function calls Gemini with the specified model name, the user's question as `contents`, and the system instruction wrapped in `GenerateContentConfig`.

**How tested:** Test `test_it_sends_the_question_and_the_instruction` inspects the parameters sent to Gemini's API, verifying the model name, message text, and system instruction are present.

### FR5: Measure call duration
The function tracks how long the call takes, including any retry waits, and returns this as `duration` in seconds (float).

**How tested:** Test `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

## Guardrails

### G1: API key security
The API key is read from the `.env` file via environment variables only. The key is never printed to console, written to log files, or included in any committed code. The module relies on `load_dotenv()` already called at the top of `gemini_client.py`.

**How enforced:** Code uses only `os.getenv("GEMINI_API_KEY")` to read the key. The finish stage runs a grep check on staged files to verify no key patterns are present.

### G2: LangSmith tracing preserved
The existing `@traceable` decorator on `call_gemini()` must remain unchanged. It sends token counts and costs to LangSmith for observability. Any changes to this decorator would break cost tracking.

**How enforced:** The decorator line is marked as "given" in the module prompt. Code review and checklist verify it's not modified.

### G3: Use only module 1 files
Only `gemini_client.py` changes. The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `tests/test_module1.py`) are locked and work as-is.

**How enforced:** Execution plan lists only `gemini_client.py`. Checklist verifies no changes to locked files.

## Implementation Constraints

- Use `genai.Client(api_key=...)` and `client.models.generate_content(...)` as specified
- Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Keep library versions in `pyproject.toml` unchanged
- Return dict with keys: `reply` (string), `usage_metadata` (dict), `duration` (float)
