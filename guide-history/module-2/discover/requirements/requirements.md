# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show verifiable sources: only handbook rules that the search actually found can appear as citations. Made-up rule IDs like FIN-099 must never be shown.

## Functional Requirements

### FR1: Split handbook into searchable rules
**What:** Parse the Finance handbook markdown into 12 individual rule passages, each with its rule ID, title, text content, and a combined full_content string for embedding.

**How it works:** Use the given `RULE_ID_PATTERN` regex to find headings like `### FIN-001 Meals`. Extract the rule ID (FIN-001) and title (Meals) from the heading. The rule's text starts after the heading and runs until the next heading (or end of document), with leading and trailing whitespace trimmed.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that 12 rules are extracted with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" in its text but not "FIN-003" (which is a later rule).

### FR2: Search handbook by semantic similarity
**What:** Given a question, return the TOP_K (5) most relevant handbook passages, ranked by similarity score from 0 (unrelated) to 1 (perfect match).

**How it works:** Convert the question to a vector using `embed_question()` (Gemini embeddings with RETRIEVAL_QUERY task type). Query the Chroma collection using `open_collection()` with cosine distance. Calculate each passage's score as `1 - distance`, clamped between 0 and 1. Return passages sorted best-first with their metadata (rule_id, title, text, source) and score.

**Test:** `test_the_closest_rule_comes_first()` checks that FIN-003 (the fake embedder's target) comes first. `test_passages_are_best_first_with_all_their_fields()` verifies descending scores, valid score range, and required fields.

### FR3: Filter citations to verified rules only
**What:** From a Gemini reply, extract only the rule IDs that both (a) the reply mentions AND (b) the search actually found, in the order the reply first mentions them.

**How it works:** Use the `RULE_ID` regex pattern to find all rule IDs in the reply text. Create a set of rule IDs from the passages the search returned. Keep only the IDs that appear in both lists, preserving the reply's first-mention order and removing duplicates.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 is filtered out but FIN-001 is kept. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies end-to-end that handler.py's citations list excludes FIN-099.

## Guardrails

### G1: No rule text overlap
**Risk:** If a rule's text extends past the next heading, it swallows content from other rules, making search results inaccurate.

**Prevention:** `split_into_rules()` stops each rule's text at the next heading match. The test verifies FIN-001 doesn't contain "FIN-003".

### G2: Score always between 0 and 1
**Risk:** Invalid scores (negative or > 1) due to floating point errors would break confidence calculations in handler.py.

**Prevention:** `search()` clamps the calculated score using `max(0, min(1, 1 - distance))`.

### G3: Never show fake rule IDs
**Risk:** If Gemini hallucinates a rule ID like FIN-099, showing it as a source would mislead users and damage trust.

**Prevention:** `found_rule_ids()` creates a set of passage rule IDs and filters the reply's IDs against it. Only IDs the search actually found are returned. Handler.py uses this list to build citations.

### G4: No API keys in code or logs
**Risk:** Accidentally exposing the Gemini API key in code, logs, or version control.

**Prevention:** Keys stay in `.env`. No function prints or logs the key. The finish checklist includes a key check on staged files.

## How Testing Proves Each Requirement

| Requirement | Test | Pass Criteria |
|-------------|------|---------------|
| FR1 | `test_the_handbook_splits_into_its_12_rules()` | Returns exactly 12 rules with valid IDs |
| FR1 | `test_each_rule_has_its_id_title_and_text()` | FIN-001 contains "2,500", not "FIN-003" |
| FR2 | `test_the_closest_rule_comes_first()` | FIN-003 is first, score > 0.99 |
| FR2 | `test_passages_are_best_first_with_all_their_fields()` | Descending scores, all in [0,1], all fields present |
| FR3 | `test_only_rule_ids_the_search_found_are_kept()` | Returns ["FIN-001"], not FIN-099 |
| FR3 | `test_a_made_up_rule_is_never_shown_as_a_source()` | Handler citations list = ["FIN-001"] only |
| G2 | `test_passages_are_best_first_with_all_their_fields()` | All scores satisfy `0.0 <= s <= 1.0` |
| G3 | `test_a_made_up_rule_is_never_shown_as_a_source()` | FIN-099 not in citations despite being in reply |

Additionally:
- **Build verification:** `uv run build_index.py` must end with "Rules indexed: 12"
- **CLI verification:** `uv run ask.py "What is my meal limit?"` cites FIN-001; `uv run ask.py "What does rule FIN-099 say?"` shows no citation for FIN-099
- **Code quality:** `uv run check.py` passes all linting and type checks
