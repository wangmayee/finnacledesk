# Module 3b: Execution Plan

## Implementation Order

### Phase 1: Guard Implementation
1. Implement `guard.refusal_for()` with regex pattern matching
2. Run guard-specific tests to verify pattern detection

### Phase 2: Agent Implementation  
3. Define the state TypedDict
4. Implement `model_node` - calls the AI model
5. Implement `tool_node` - executes tool calls
6. Implement `should_continue` - routing logic
7. Build the StateGraph and compile it
8. Implement the main `answer()` function that invokes the graph

### Phase 3: Verification
9. Run all tests in `test_module3b.py`
10. Run the three `ask.py` examples
11. Run `check.py` for full validation
12. Print all success criteria outputs

## Detailed Steps

### Step 1: Implement `guard.refusal_for()`

**File**: `guard.py`

**Logic**:
- Use regex `r'\bE\d{3}\b'` with `re.IGNORECASE` to find staff IDs
- Extract all unique IDs from the text
- Compare each (case-insensitively) with `asker_id`
- Return refusal dict if any mismatch, else None

**Edge cases**:
- Multiple mentions of the same ID: should not trigger refusal if it's the asker's
- Mixed case: E012, e012, E012 all treated as same ID
- Boundary checking: `\b` ensures we match whole IDs, not parts of words

### Step 2-8: Implement `agent.answer()`

**File**: `agent.py`

**Key imports**:
```python
from typing import TypedDict
from langgraph.graph import StateGraph, END
from google.genai import types
```

**State definition**:
```python
class AgentState(TypedDict):
    conversation: list[types.Content]
    tools: list[dict]
    asker_id: str
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
```

**Node: `model_node`**
- Extract last model result from state (if exists) to check for tool calls
- Call `model_tools.call_model()`
- Append returned content to conversation
- Update reply, ai_calls, tokens
- Append AI step
- Return state changes as dict

**Node: `tool_node`**
- Extract tool calls from the last message in conversation
- For each call:
  - Use try/except to catch tool errors
  - Call `model_tools.call_tool()`
  - Store result in `tool_results`
  - Append tool step with timing
- Create tool reply Content with all results
- Append to conversation
- Return state changes

**Edge: `should_continue`**
- Check `state["ai_calls"] >= MAX_AI_CALLS`: return END
- Check if last content has tool calls: return "tools"
- Else: return END

**Graph construction**:
```python
graph = StateGraph(AgentState)
graph.add_node("model", model_node)
graph.add_node("tools", tool_node)
graph.set_entry_point("model")
graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})
graph.add_edge("tools", "model")
app = graph.compile()
```

**Main `answer()` function**:
- Create initial state
- Await `list_tools(session)` to get tool definitions
- Invoke compiled graph with initial state
- Extract and return required fields

### Testing Strategy

**Unit tests** (from `test_module3b.py`):
- Guard refuses other employee IDs (3 cases)
- Guard allows no ID or own ID (3 cases)
- Refused message makes no AI/tool calls
- Agent calls tool then answers
- Steps are in chronological order
- Tokens are summed correctly
- Agent stops after 4 AI calls
- Two messages in a row through chat endpoint

**Integration tests** (manual with `ask.py`):
- Meal limit question → cites FIN-001 (handbook search)
- Last claim status → mentions EXP-0033 (expense tool)
- Other employee's claims → refused, no AI call

**Validation** (`check.py`):
- All existing checks must still pass
- Handler integration must work

## Risk Mitigation

**Risk 1**: State mutations in routing function
- **Mitigation**: Only return string literals from `should_continue`, never modify state

**Risk 2**: Steps out of order
- **Mitigation**: Append to `steps` list immediately after each operation in nodes

**Risk 3**: LangGraph version mismatch
- **Mitigation**: Check installed version matches `pyproject.toml` (1.2.16)

**Risk 4**: Tool errors crash the agent
- **Mitigation**: Wrap `call_tool()` in try/except, pass error to model

**Risk 5**: Infinite loop if limit not enforced
- **Mitigation**: Check `ai_calls >= MAX_AI_CALLS` FIRST in routing function

## Dependencies

- All files in `model_tools.py` (read-only, already complete)
- `mcp_runtime.py` (read-only, already complete)
- `handler.py` (read-only, already calls our functions)
- `tests/test_module3b.py` (read-only, locked)
- LangGraph 1.2.16
- Gemini API via `google.genai`

## Expected Completion Time

- Phase 1 (Guard): ~10 minutes
- Phase 2 (Agent): ~30 minutes  
- Phase 3 (Verification): ~15 minutes
- **Total**: ~55 minutes of implementation + testing
