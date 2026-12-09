# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in build_index.py
- [x] Import any additional modules needed (none required beyond what's already imported)
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all heading matches
- [x] Convert matches to list to enable index-based access for text extraction
- [x] Loop through matches with enumeration to get current and next positions
- [x] For each match:
  - [x] Extract rule_id from match.group(1)
  - [x] Extract title from match.group(2)
  - [x] Find text start position: match.end() (after the heading)
  - [x] Find text end position: next match's start, or len(text) if last rule
  - [x] Extract and strip the text slice
  - [x] Build full_content string as f"{rule_id} {title}\n\n{text}"
  - [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts
- [ ] Run test: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [ ] Run test: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

## Step 2: Implement `search()` in handbook_search.py
- [ ] Call `embed_question(question)` to get the question vector
- [ ] Call `open_collection()` to get the Chroma collection
- [ ] Call `collection.query()` with:
  - [ ] `query_embeddings=[question_vector]` (list of embeddings)
  - [ ] `n_results=TOP_K` (request 5 results)
  - [ ] `include=["metadatas", "documents", "distances"]`
- [ ] Extract results from the query response (single query, so index [0])
- [ ] Loop through results using zip(ids, metadatas, distances):
  - [ ] Calculate score: max(0, min(1, 1 - distance))
  - [ ] Build passage dict with:
    - [ ] rule_id from metadata["rule_id"]
    - [ ] title from metadata["title"]
    - [ ] text from metadata["text"]
    - [ ] source from metadata["source"]
    - [ ] score (rounded to reasonable precision)
  - [ ] Append to results list
- [ ] Return the list of passages (already sorted best-first by Chroma)
- [ ] Run test: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [ ] Run test: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

## Step 3: Implement `found_rule_ids()` in handbook_search.py
- [ ] Create set of valid rule IDs: `passage_ids = {p["rule_id"] for p in passages}`
- [ ] Use `RULE_ID.findall(reply)` to extract all rule IDs from reply text
- [ ] Initialize empty list for result
- [ ] Loop through found IDs in order:
  - [ ] If ID is in passage_ids AND not already in result list:
    - [ ] Append to result list
- [ ] Return the filtered, deduplicated list
- [ ] Run test: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [ ] Run test: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

## Step 4: Run full test suite
- [ ] Run all module 2 tests: `uv run pytest tests/test_module2.py -v`
- [ ] Verify all tests pass except the live test (which is skipped)
- [ ] Check the summary line shows the correct count

## Step 5: Build the handbook index
- [ ] Run: `uv run build_index.py`
- [ ] Verify it completes without errors
- [ ] Verify the final line shows "Rules indexed: 12"
- [ ] Check that `chroma_data/` directory is created

## Step 6: Test through CLI
- [ ] Run: `uv run ask.py "What is my meal limit?" --as E012`
- [ ] Verify the reply mentions FIN-001
- [ ] Verify citations section lists FIN-001
- [ ] Verify no made-up rule IDs appear in citations
- [ ] Run: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [ ] Verify FIN-099 does NOT appear in citations section
- [ ] Verify reply indicates the rule doesn't exist or is not covered

## Step 7: Run code quality checks
- [ ] Run: `uv run check.py`
- [ ] Verify all checks pass (formatting, linting, type checking)
- [ ] Fix any issues that appear

## Step 8: Write test report
- [ ] Document test results with actual output quotes
- [ ] Include pytest summary line
- [ ] Include build_index.py final line
- [ ] Include ask.py output samples
- [ ] Include check.py results
