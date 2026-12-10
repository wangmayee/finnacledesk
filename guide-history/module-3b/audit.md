# Module 3b: Audit Log

## Overview
Module 3b adds privacy guardrails and agent loop implementation to FinnacleDesk.

## Changes Made

### 1. guard.py
**Purpose**: Privacy guard that refuses questions about other employees' claims

**Implementation**:
- Function: `refusal_for(text: str, asker_id: str) -> dict | None`
- Uses regex pattern `r'\bE\d{3}\b'` with `re.IGNORECASE`
- Extracts all staff IDs from message text
- Compares each found ID against asker's ID (case-insensitive)
- Returns refusal dict if any ID differs from asker's
- Returns None if no IDs found or only asker's own ID

**Security enforcement**: Runs before any AI call, so private data queries never reach the model.

### 2. agent.py
**Purpose**: Agentic loop where AI decides which tools to call, system executes them, AI answers

**Implementation**:

**State Management**:
- `AgentState` TypedDict with 11 fields
- conversation: list of Gemini Content objects
- tools: MCP tool definitions
- asker_id: for tool call authentication
- reply, steps, token counts, tool_results: tracking
- session: MCP ClientSession for tool execution

**Nodes**:
1. `model_node(state)`: 
   - Calls `model_tools.call_model()` with conversation and tools
   - Appends model's Content to conversation
   - Updates reply, ai_calls, tokens
   - Adds AI step to steps list
   - Returns state updates as dict

2. `tool_node(state)`:
   - Extracts tool calls from last model message
   - Executes each with `model_tools.call_tool()`
   - Catches exceptions, passes errors to model
   - Stores successful results in tool_results
   - Adds tool steps with timing
   - Creates tool reply Content
   - Returns state updates

**Routing**:
- `should_continue(state)`: Returns "end" or "tools"
  - Checks ai_calls >= MAX_AI_CALLS first (safety)
  - Checks if model requested tools
  - Returns "end" for text answer
  - **DOES NOT MODIFY STATE** (critical: LangGraph ignores state changes in edges)

**Graph Structure**:
- Entry point: "model" node
- Conditional edge from "model": routes to "tools" or END
- Unconditional edge from "tools" to "model" (loop back)

**Main function**:
- `answer(session, text, asker_id)`: async function
- Lists available tools from MCP
- Initializes state with user message
- Compiles and invokes graph
- Returns reply, steps, tokens, tool_results

### 3. Documentation
- Created questions and assumptions document
- Created requirements document
- Created execution plan
- Created guide-state.md
- Created this audit.md

## Testing Strategy

**Unit tests** (test_module3b.py - locked, not modified):
- Guard refuses other employee IDs (3 test cases)
- Guard allows no ID or own ID (3 test cases)
- Refused message makes no AI/tool calls
- Agent calls tool then answers
- Steps in chronological order
- Tokens summed correctly
- Agent stops after 4 AI calls
- Two messages through chat endpoint

**Integration tests** (ask.py examples):
- Handbook search citations
- Expense claim data retrieval
- Privacy refusal enforcement

## Compliance with Requirements

✅ State changes only in nodes, not edges
✅ Steps tracked in chronological order
✅ Uses LangGraph 1.2.16 (pinned version)
✅ Uses all model_tools.py helpers correctly
✅ Safety limit enforced (MAX_AI_CALLS = 4)
✅ Tool errors handled gracefully
✅ Both functions filled, no NotImplementedError
✅ Follows TypedDict pattern for clarity
✅ Async/await compatible with MCP runtime
✅ Returns expected dict structures

## Learning Objectives Demonstrated

1. **Guardrails in code vs prompts**: Privacy guard enforces policy before AI, not via prompt
2. **Agentic loop pattern**: Model decides → system executes → model answers
3. **LangGraph state management**: Nodes mutate state, edges only route
4. **Safety limits**: Hard stop at MAX_AI_CALLS prevents runaway costs
5. **Error handling**: Tool failures don't crash agent, passed to model for handling

## Files Changed
- `guard.py` - Implemented refusal_for()
- `agent.py` - Implemented answer() with LangGraph
- `guide-history/module-3b/00-questions.md` - New
- `guide-history/module-3b/01-requirements.md` - New
- `guide-history/module-3b/02-execution-plan.md` - New
- `guide-history/module-3b/guide-state.md` - New
- `guide-history/module-3b/audit.md` - This file

## Files Not Changed (as required)
- `handler.py` - Given, already calls our functions
- `mcp_runtime.py` - Given, MCP connection management
- `model_tools.py` - Given, helper functions
- `tests/test_module3b.py` - Locked, not modified
- `pyproject.toml` - Dependencies already set
