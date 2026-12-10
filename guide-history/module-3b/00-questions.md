# Module 3b: Questions and Assumptions

## Questions for the facilitator

1. **Staff ID format**: Should the guard check for exact patterns (e.g., must be E followed by exactly 3 digits), or should it catch any pattern like E\d+ (E followed by any number of digits)?

2. **Multiple staff IDs**: If a message mentions multiple different employee IDs (e.g., "Compare E012's claims with E017's"), should it be refused if ANY of them is not the asker, or only if ALL of them are different?

3. **Case sensitivity**: The task mentions E012 and e012 - should we also catch partial patterns like "employee 012" or "staff 012"?

4. **LangGraph state typing**: Should the state be a TypedDict for type safety, or is a plain dict acceptable for this learning module?

5. **Tool error handling**: If a tool call fails (raises an exception), should the agent continue to the next AI call with the error message, or should it stop immediately?

## Assumptions I'm making

1. **Staff ID pattern**: I'll check for the pattern `E\d{3}` (E followed by exactly 3 digits) in both uppercase and lowercase, as that matches the examples (E012, e012, E013, E017).

2. **Multiple IDs**: If the message contains multiple staff IDs, I'll refuse it if ANY of them differs from the asker's ID. This is the most secure approach (fail-safe).

3. **Refusal wording**: I'll use plain, non-technical language like "You can only ask about your own expense claims" rather than "Access denied".

4. **LangGraph structure**: I'll use:
   - A TypedDict for the state to make the structure clear
   - `add_messages` as the reducer for the conversation (standard pattern)
   - Two nodes: `model_node` and `tool_node`
   - A conditional edge after the model that routes to tools, END, or END if limit reached
   - An unconditional edge from tools back to model

5. **State mutations**: All state changes (reply, steps, tokens, etc.) happen only inside the nodes, never in the routing function.

6. **Tool results storage**: I'll keep track of tool results in a list so `handler.py` can extract citations.

7. **Stop condition**: The agent stops when:
   - The model returns text without tool calls (normal finish), OR
   - 4 AI calls have been made (safety limit)

8. **Empty reply at limit**: If the agent hits the 4-call limit while the model is still requesting tools, the reply field will be empty string as per the docstring requirement.

## Ready to proceed

If these assumptions are correct, I'll proceed to write the requirements document. Otherwise, please let me know what should change.
