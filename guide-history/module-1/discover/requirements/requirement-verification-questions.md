# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on different error types
Should the retry logic catch ALL exceptions from Gemini (network errors, rate limits, server errors, validation errors), or only specific transient errors like 503 or 429?

**Options:**
- A) Retry on all exceptions (simpler, more robust for unexpected issues)
- B) Retry only on specific HTTP status codes (503, 429, 500, etc.)
- C) Retry on all exceptions but log differently based on type
- D) Other (please describe)

**Recommended:** A
**Why:** The tests use generic `RuntimeError`, and in production any Gemini failure could be transient. Retrying all exceptions with exponential backoff is safer.

[Answer]: A, Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them

---

## Question 2: What to return when Gemini returns empty text?
If Gemini's response has no text (empty string or None), what should `call_gemini()` return?

**Options:**
- A) Return empty string "" for reply field
- B) Raise GeminiAPIError 
- C) Return a placeholder message like "No response"
- D) Other (please describe)

**Recommended:** A
**Why:** The test expects `result["reply"]` to be a string, and handler.py can display empty replies. It's not an error, just an unusual response.

[Answer]:A

---

## Question 3: Duration measurement scope
Should the duration field include only the successful call time, or the total time including all retry attempts?

**Options:**
- A) Total time including all retries (what the user actually waited)
- B) Only the successful call time
- C) Time of first attempt only
- D) Other (please describe)

**Recommended:** A
**Why:** The docstring says "the seconds the call took, including any retries", and this matters for LangSmith cost tracking and user experience.

[Answer]:A

---

## Question 4: GeminiAPIError message content
When all 3 retry attempts fail, what should the GeminiAPIError message say?

**Options:**
- A) Generic: "Gemini API failed after 3 attempts"
- B) Include the last error details: "Gemini API failed after 3 attempts: {error}"
- C) Just "API unavailable"
- D) Other (please describe)

**Recommended:** A
**Why:** The handler.py displays its own friendly message, so the error message is mainly for logging. Generic is cleaner and doesn't expose internals.

[Answer]:A

---

## Assumptions

1. **Tenacity import:** I assume tenacity's `@retry` decorator is the intended approach (it's already imported in gemini_client.py).

2. **Model name:** I'll use the given `MODEL_NAME = "gemini-3.5-flash-lite"` without changing it.

3. **Environment variable:** The API key is read from `GEMINI_API_KEY` via `os.getenv()`, loaded by `load_dotenv()` at module level.

4. **Token count mapping:** The response's `usage_metadata` fields map as:
   - `prompt_token_count` → `input_tokens`
   - `candidates_token_count` → `output_tokens`  
   - `total_token_count` → `total_tokens`

5. **LangSmith tracing:** The `@traceable` decorator stays exactly as given; I won't modify its parameters.

6. **Response structure:** Gemini's response object has `.text` for the answer and `.usage_metadata` for token counts.
