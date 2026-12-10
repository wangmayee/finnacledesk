"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import expense_claims
import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims (which takes no input)."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    This tool takes NO input. It automatically returns the claims of whoever is asking.
    
    Returns: a JSON list of the employee's expense claims, newest first (sorted by submitted_on).
    Each claim has these fields:
    - claim_id: the claim's ID (e.g., "EXP-0033")
    - employee_id: who submitted the claim (e.g., "E017")
    - expense_date: date of the expense, YYYY-MM-DD format (e.g., "2026-12-07")
    - vendor: who was paid (e.g., "The Bay Leaf")
    - category: expense type (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: cost in rupees, as a number (e.g., 4200)
    - status: "pending", "approved", or "rejected"
    - decided_by: who approved/rejected, or empty string if still pending
    - submitted_on: when the claim was submitted, YYYY-MM-DD format (e.g., "2026-12-08")
    
    Returns an empty list if the employee has no claims.
    """
    asker = getattr(ctx.request_context.meta, "asker_id", None)
    if asker is None:
        raise ValueError("get_my_expense_claims requires an asker_id in request meta")
    
    logger.info("get_my_expense_claims called by %s", asker)
    claims = expense_claims.get_claims_for(asker)
    return json.dumps(claims, ensure_ascii=False)
