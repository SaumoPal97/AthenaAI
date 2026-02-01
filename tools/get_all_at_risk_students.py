from typing import Any, Dict, List
import os
import json

import gspread
from google.oauth2.service_account import Credentials
from ibm_watsonx_orchestrate.agent_builder.tools import tool

if os.environ.get("ENV", "prod") == "dev":
    from dotenv import load_dotenv
    load_dotenv()

service_account_info = json.loads(os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"])

SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]

SPREADSHEET_ID = "1M6zNJaTOmz8va8vzHBU7QrGhQ6jdDoafWRVjObrpaz4"
WORKSHEET_NAME = "Students"
MARKS_COLUMNS = ["Maths", "Physics", "Chemistry"]


def _to_number(value: Any) -> float | None:
    """Convert sheet cell value to float if possible, else None."""
    if value is None:
        return None
    s = str(value).strip()
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return None


@tool
def get_at_risk_students(threshold: float = 35) -> List[Dict[str, Any]]:
    """
    Watson Orchestrate Tool:
    Return students who are "at risk" if ANY of Maths/Physics/Chemistry marks is below `threshold`.

    Args:
        threshold: Marks threshold (default 35). At-risk if any subject mark < threshold.

    Returns:
        List[Dict] of matching rows (each row is a dict of header -> value).
    """

    credentials = Credentials.from_service_account_info(service_account_info, scopes=SCOPES)
    client = gspread.authorize(credentials)

    worksheet = client.open_by_key(SPREADSHEET_ID).worksheet(WORKSHEET_NAME)
    records = worksheet.get_all_records()

    at_risk: List[Dict[str, Any]] = []

    for row in records:
        # If a column is missing or non-numeric, we ignore it for the "below threshold" check.
        marks = [_to_number(row.get(col)) for col in MARKS_COLUMNS]
        if any(m is not None and m < threshold for m in marks):
            at_risk.append(row)

    return at_risk