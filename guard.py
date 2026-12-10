"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the text (E followed by 3 digits, case-insensitive)
    pattern = re.compile(r'\bE\d{3}\b', re.IGNORECASE)
    found_ids = pattern.findall(text)
    
    # Check if any found ID differs from the asker's ID (case-insensitive)
    for found_id in found_ids:
        if found_id.upper() != asker_id.upper():
            return {
                "title": "Privacy policy",
                "reason": "You can only ask about your own expense claims."
            }
    
    # No other employee IDs found, or only the asker's own ID
    return None
