# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()` implementation
**Current state:** Function raises `NotImplementedError`

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the cleaned markdown text
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from the end of the heading to the start of the next heading (or end of document)
- Strip leading/trailing whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why:** This parses the handbook into 12 searchable passages that can be embedded and stored in Chroma.

### 2. `handbook_search.py` - Add `search()` implementation
**Current state:** Function raises `NotImplementedError`

**Changes:**
- Call `embed_question(question)` to convert question to vector
- Call `open_collection()` to get Chroma collection
- Query collection with the embedding, requesting `n_results=TOP_K`, `include=["metadatas", "documents", "distances"]`
- For each result, calculate score as `max(0, min(1, 1 - distance))`
- Build passage dict with rule_id, title, text, source from metadata, plus score
- Return list of passages sorted best-first (already sorted by Chroma)

**Why:** This finds the handbook rules most relevant to the question using semantic similarity.

### 3. `handbook_search.py` - Add `found_rule_ids()` implementation
**Current state:** Function raises `NotImplementedError`

**Changes:**
- Create set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in reply text
- Filter found IDs to keep only those in the passages set
- Remove duplicates while preserving first-mention order (use dict.fromkeys() or manual loop)
- Return list of verified rule IDs in reply order

**Why:** This prevents hallucinated rule IDs from appearing as sources in the UI.

## Tests to Run

### Unit tests (test_module2.py)
All tests use fake data, so no API key needed:
1. `test_the_handbook_splits_into_its_12_rules` - Verifies 12 rules extracted with valid IDs
2. `test_each_rule_has_its_id_title_and_text` - Checks FIN-001 content and boundaries
3. `test_the_closest_rule_comes_first` - Verifies search returns best match first
4. `test_passages_are_best_first_with_all_their_fields` - Checks scores and fields
5. `test_only_rule_ids_the_search_found_are_kept` - Tests filtering logic
6. `test_a_made_up_rule_is_never_shown_as_a_source` - End-to-end handler test
7. `test_live_the_meal_question_finds_fin_001` - Skipped (needs key and index)

### Integration tests
1. `uv run build_index.py` - Should end with "Rules indexed: 12"
2. `uv run ask.py "What is my meal limit?" --as E012` - Should cite FIN-001
3. `uv run ask.py "What does rule FIN-099 say?" --as E012` - Should not cite FIN-099
4. `uv run check.py` - All checks pass (linting, type checking)

## What Will NOT Be Done

1. **No changes to given helpers** - `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()` remain unchanged
2. **No changes to handler.py** - Already implements the search call and citation building
3. **No changes to main.py or ui/** - Chat interface already works
4. **No changes to test_module2.py** - Tests are locked
5. **No new features** - Only the three required functions, no extra error handling, logging, or caching
6. **No library changes** - Keep chromadb at 1.5.9 as pinned

## Order of Implementation

1. **First:** `split_into_rules()` - Foundation for everything else
2. **Second:** `search()` - Needs rules to be indexed first
3. **Third:** `found_rule_ids()` - Needs search results to filter

After each function:
- Run the relevant unit tests to verify correctness
- Fix any issues before moving to the next function

After all three functions:
- Run full test suite
- Build the index
- Test through CLI
- Run check.py
