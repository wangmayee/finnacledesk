# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should it include the rule's own heading line (e.g., "### FIN-001 Meals")?

**Options:**
- A. No, the text starts after the heading (the paragraph below it) and ends before the next heading
- B. Yes, include the heading as the first line of the text
- C. Include the heading but strip the markdown symbols (###)
- D. Other (please describe)

**Recommended:** A
**Reason:** The heading is already captured in rule_id and title fields, and full_content combines them. The text should be just the rule's content.

**[Answer]:A**

---

## Question 2: Whitespace in rule text
Should the extracted rule text preserve all original whitespace and line breaks, or should it be trimmed?

**Options:**
- A. Trim leading and trailing whitespace only (strip)
- B. Preserve all whitespace exactly as in the markdown
- C. Normalize all whitespace (collapse multiple spaces/newlines)
- D. Other (please describe)

**Recommended:** A
**Reason:** Trimming edges removes accidental spaces but preserves the rule's internal structure like lists and paragraphs.

**[Answer]:A**

---

## Question 3: Chroma query result count
When querying Chroma, should we request exactly TOP_K results (5) even if fewer rules exist?

**Options:**
- A. Yes, request TOP_K and let Chroma return what it has
- B. Check collection size first and request minimum of TOP_K and collection size
- C. Always request more than TOP_K and filter afterward
- D. Other (please describe)

**Recommended:** A
**Reason:** Chroma handles this gracefully by returning fewer results if the collection is smaller. No need for extra logic.

**[Answer]:A**

---

## Question 4: Score calculation edge case
If Chroma returns a negative distance (should not happen with cosine, but possible due to floating point), how should we calculate the score?

**Options:**
- A. Clamp the final score between 0 and 1 (max(0, min(1, 1 - distance)))
- B. Raise an error for invalid distances
- C. Treat negative distances as 0 distance (perfect match)
- D. Other (please describe)

**Recommended:** A
**Reason:** Defensive programming; handle floating point edge cases gracefully while keeping scores in the valid 0-1 range.

**[Answer]:A**

---

## Question 5: Rule ID matching in found_rule_ids
When scanning the reply for rule IDs, should we match them case-sensitively?

**Options:**
- A. Yes, match exactly as written (FIN-001 but not fin-001)
- B. No, match case-insensitively
- C. Match the pattern but normalize to uppercase
- D. Other (please describe)

**Recommended:** A
**Reason:** The RULE_ID pattern already specifies uppercase letters. Gemini should cite them correctly, and strict matching prevents false positives.

**[Answer]:A

---

## Question 6: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001... and FIN-001 again"), should it appear once or multiple times in the returned list?

**Options:**
- A. Each rule ID appears only once, in the order it was first mentioned
- B. Each occurrence is listed separately (duplicates allowed)
- C. Each rule ID appears only once, ordered by frequency of mention
- D. Other (please describe)

**Recommended:** A
**Reason:** The function returns "rule IDs... in the order the reply first names them" - this means first occurrence only, maintaining order.

**[Answer]:A**

---

## Assumptions

1. **Handbook structure is consistent**: Every rule follows the pattern `### **RULE-ID Title**` with no variations in formatting after cleaning.

2. **One rule per heading**: Each rule has exactly one heading, and there are no nested sub-headings within a rule.

3. **Collection metadata fields**: Chroma's query will return metadata with the fields "rule_id", "title", "text", and "source" as added by build_index.py.

4. **Embedding model consistency**: The same Gemini embedding model and task types are used for both indexing (RETRIEVAL_DOCUMENT) and querying (RETRIEVAL_QUERY).

5. **Distance metric**: Chroma collection uses cosine distance as configured in build_index.py's `metadata={"hnsw:space": "cosine"}`.

6. **No partial rule IDs**: The RULE_ID pattern `\b[A-Z]+-\d{3}\b` with word boundaries ensures we match complete rule IDs only, not substrings.
