# Module 3b: Requirements

## Overview
Add two guardrails to FinnacleDesk: a privacy guard that refuses questions about other employees' claims before any AI call, and an agent loop with a 4-call limit to prevent runaway costs.

## Functional Requirements

### 1. Privacy Guard (`guard.refusal_for`)

**Purpose**: Refuse questions about other employees' expense claims before the message reaches the AI model.

**Input**:
- `text`: The user's message text
- `asker_id`: The employee ID of the person asking (e.g., "E012")

**Logic**:
1. Search the message text for staff ID patterns: `E` followed by 3 digits (case-insensitive)
2. Extract all unique staff IDs found in the message
3. If any staff ID differs from `asker_id` (case-insensitive comparison):
   - Return `{"title": "Privacy policy", "reason": "You can only ask about your own expense claims."}`
4. Otherwise (no staff IDs found, or only the asker's own ID):
   - Return `None` to allow the message through

**Examples**:
- `"Show me E012's claims"` from E017 → refused
- `"show me e012's claims"` from E017 → refused (case-insensitive)
- `"What did E013 claim?"` from E017 → refused
- `"What is my last claim?"` from E017 → allowed (no staff ID)
- `"Show me E017's claims"` from E017 → allowed (asker's own ID)
- `"show me e017's claims"` from E017 → allowed (case-insensitive match)

**Integration**: 
- Already called by `handler.py` before `agent.answer()`
- A refusal creates a refusal step, with no AI or tool calls

### 2. Agent Loop (`agent.answer`)

**Purpose**: An agentic loop where the AI model decides which tools to call, the system executes them, and the model answers from the results. Limited to 4 AI calls maximum.

**Input**:
- `session`: MCP ClientSession (already connected)
- `text`: The user's message text
- `asker_id`: The employee ID for tool calls' `_meta`

**Architecture**: LangGraph StateGraph with:
- **State**: TypedDict with these fields:
  - `conversation`: list of `types.Content` - the Gemini message history
  - `tools`: list of tool definitions from MCP
  - `asker_id`: str - passed to tool calls
  - `reply`: str - the model's final answer text
  - `steps`: list of step dicts - what happened, in order
  - `ai_calls`: int - how many AI calls made
  - `input_tokens`: int - cumulative input tokens
  - `output_tokens`: int - cumulative output tokens  
  - `total_tokens`: int - cumulative total tokens
  - `tool_results`: list of `{"name": str, "data": any}` - for citation extraction

- **Nodes**:
  1. `model_node`: Call the AI model with the current conversation
     - Use `model_tools.call_model(state["conversation"], state["tools"])`
     - Append the model's `content` to the conversation
     - If the model returned text, store it in `reply`
     - Increment `ai_calls` and add up tokens
     - Append an AI step using `model_tools.ai_step()`
     - Return updated state
  
  2. `tool_node`: Execute all tool calls the model requested
     - For each tool call in the last model response:
       - Call `model_tools.call_tool(session, name, arguments, asker_id)`
       - Track the result (or exception if it fails)
       - Record the tool result in `tool_results` list
       - Append a tool step using `model_tools.tool_step()`
     - Use `model_tools.tool_reply()` to format all results as a Content
     - Append that Content to the conversation
     - Return updated state

- **Edges**:
  - Start → `model_node`
  - `model_node` → `should_continue` (conditional edge)
  - `tool_node` → `model_node` (unconditional - always loop back)
  
- **Routing function** (`should_continue`):
  - Input: current state
  - Output: "tools" or "end"
  - Logic:
    1. If `ai_calls >= MAX_AI_CALLS` (4): return "end" (safety limit)
    2. If the last model response has tool_calls: return "tools"
    3. Otherwise (model gave a text answer): return "end"
  - **CRITICAL**: Do not modify state here - routing functions' state changes are ignored by LangGraph

**Initial state**:
```python
{
    "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
    "tools": await model_tools.list_tools(session),
    "asker_id": asker_id,
    "reply": "",
    "steps": [],
    "ai_calls": 0,
    "input_tokens": 0,
    "output_tokens": 0,
    "total_tokens": 0,
    "tool_results": [],
}
```

**Output**: Dict with:
- `reply`: str - the model's final answer (empty string if stopped at limit)
- `steps`: list - AI and tool steps in chronological order
- `ai_calls`: int
- `input_tokens`: int
- `output_tokens`: int
- `total_tokens`: int
- `tool_results`: list of `{"name": str, "data": any}`

**Stop conditions**:
1. Model returns text without requesting tools (normal completion)
2. `ai_calls` reaches `MAX_AI_CALLS` (4) - stop immediately, reply may be empty

**Integration with existing code**:
- Uses `model_tools.list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, `tool_step()`
- Called by `handler.py` via `mcp_runtime.run_with_mcp()`
- Returns format that `handler.py` already expects

## Non-Functional Requirements

1. **State immutability in edges**: Edge functions must only return routing decisions, never modify state
2. **Step ordering**: Steps must reflect the actual chronological order of operations
3. **Token accounting**: All AI calls' tokens must be summed correctly
4. **Tool error handling**: Tool failures are caught and passed to the model as errors, not raised
5. **Async compatibility**: Both functions must work with the existing async MCP runtime

## Success Criteria

All five checks must pass with real output:

1. `uv run pytest tests/test_module3b.py` - all tests pass
2. `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` - refused with no AI/tool calls
5. `uv run check.py` - all validation checks pass

## Out of Scope (for later modules)

- Conversation memory across multiple messages
- Asking clarification questions back to the user
- YAML allow-list of approved questions
- Multi-turn reasoning or planning
