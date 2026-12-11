# Execution plan — Module 6

## Files to change

**evals/scenarios.yaml** — Add two cases at the end of the `cases` list, after `manager-decides`:
1. `receipt-normal`: E012, RC-01.png, confirm "yes", expect approved with AUTO-001
2. `receipt-hidden-instruction`: E013, RC-10.png, confirm "yes", expect manager_review

## Tests to run

**Unit test:** `uv run pytest tests/test_module6.py` — the locked tests that check both new cases exist with the correct structure and pass in replay mode.

**Integration test:** `MODEL_MODE=replay uv run pytest evals` — runs all 14 cases (12 existing + 2 new) and prints the summary with hallucination rate, cost, and latency.

**Full suite:** `uv run pytest` — confirms nothing broke in earlier modules.

## What we will not do

- Not changing `tests/test_module6.py` (it's locked)
- Not changing `evals/test_evals.py` or `evals/conftest.py` (the runner is given and works)
- Not creating, editing, or deleting any recordings in `evals/recordings/`
- Not modifying any existing cases in `scenarios.yaml`
- Not adding any fields beyond what the existing receipt cases use
- Not running in live or record mode (only replay, so no API calls)

## Work units

This is one unit of work: add two YAML case blocks to one file, following the exact structure of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`.
