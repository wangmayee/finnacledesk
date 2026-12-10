"""Read and filter expense claims from the CSV data file.

This module provides access to employee expense claims data, filtering by employee ID
and returning claims sorted newest first.
"""

import csv
from pathlib import Path


def get_claims_for(employee_id: str) -> list[dict]:
    """Return all expense claims for the given employee, newest first.
    
    Args:
        employee_id: The employee's ID (e.g., "E012")
    
    Returns:
        List of claim dictionaries with all CSV fields. Empty list if the employee
        has no claims. The 'amount' field is returned as a float; all other fields
        are strings.
    """
    claims_file = Path(__file__).parent / "data" / "expense_claims.csv"
    
    claims = []
    with open(claims_file, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == employee_id:
                # Convert amount to float for numeric representation
                claim = dict(row)
                claim["amount"] = float(row["amount"])
                claims.append(claim)
    
    # Sort by submitted_on date, newest first (descending)
    # YYYY-MM-DD format sorts correctly as strings
    claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    return claims
