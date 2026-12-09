# Code Generation Plan - Module 1

## Step 1: Add retry decorator to call_gemini function
- [x] Import retry components from tenacity (already imported, verify)
- [x] Add `@retry` decorator above the function (below `@traceable`)
- [x] Configure with `stop_after_attempt(3)` - maximum 3 total attempts
- [x] Configure with `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between attempts

**Why:** This handles all retry logic automatically. If any exception occurs during the function, tenacity will catch it, wait, and retry up to 3 times total.

## Step 2: Create timing wrapper
- [x] Record start time using `time.time()` at the beginning of the function
- [x] Keep this outside the try block so it captures total elapsed time including retries

**Why:** We need to measure the full duration including retry waits, not just the successful call.

## Step 3: Initialize Gemini client
- [x] Create `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] This happens inside the function, so each retry gets a fresh client if needed

**Why:** The client needs the API key from the environment. Creating it inside allows tenacity to retry if initialization fails.

## Step 4: Call Gemini API
- [x] Create config object: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Store the response object for processing

**Why:** This is the actual API call. The config wraps the system instruction as Gemini expects.

## Step 5: Extract reply text
- [x] Get reply text: `reply = response.text if response.text else ""`
- [x] Handle None case with empty string fallback

**Why:** Gemini might return an empty response. We return "" rather than None to match expected string type.

## Step 6: Extract token counts
- [x] Access `response.usage_metadata` object
- [x] Map to dict: `{"input_tokens": response.usage_metadata.prompt_token_count, "output_tokens": response.usage_metadata.candidates_token_count, "total_tokens": response.usage_metadata.total_token_count}`

**Why:** These are the real billing counts from Gemini. LangSmith reads this dict for cost tracking.

## Step 7: Calculate duration
- [x] Record end time: `end_time = time.time()`
- [x] Calculate duration: `duration = end_time - start_time`

**Why:** This captures total wall-clock time including retries and waits.

## Step 8: Return result dict
- [x] Return dict with three keys: `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

**Why:** This is the contract expected by handler.py and the tests.

## Step 9: Wrap retry exhaustion in GeminiAPIError
- [x] After tenacity exhausts retries, it will raise the last exception
- [x] Catch this with try/except around the whole function body
- [x] Re-raise as `GeminiAPIError("Gemini API failed after 3 attempts")`

**Why:** handler.py expects GeminiAPIError specifically to show the friendly message to users.

## Step 10: Run tests and verify
- [x] Run `uv run pytest tests/test_module1.py`
- [x] Verify all 6 non-live tests pass
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify it prints a reply with real token counts > 0
- [x] Run `uv run check.py`
- [x] Verify all 7 checks pass
