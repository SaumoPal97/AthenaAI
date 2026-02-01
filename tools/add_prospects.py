from typing import Any, Dict, Optional
import os
import json

import gspread
from google.oauth2.service_account import Credentials
from ibm_watsonx_orchestrate.agent_builder.tools import tool

if os.environ.get("ENV", "prod") == "dev":
    from dotenv import load_dotenv
    load_dotenv()

service_account_info = json.loads(os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"])

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]  # read+write

SPREADSHEET_ID = "1M6zNJaTOmz8va8vzHBU7QrGhQ6jdDoafWRVjObrpaz4"
PROSPECTS_SHEET = "Prospects"


@tool
def add_prospect(name: str, email: str, comments: str = "") -> Dict[str, Any]:
    """
    Watson Orchestrate Tool:
    Add a new row to the 'prospects' sheet with columns: Name, Email, Comments.

    Args:
        name: Prospect name
        email: Prospect email
        comments: Optional notes

    Returns:
        Dict with status + basic info about the insert.
    """
    name = (name or "").strip()
    email = (email or "").strip()
    comments = (comments or "").strip()

    if not name:
        raise ValueError("name is required.")
    if not email:
        raise ValueError("email is required.")

    credentials = Credentials.from_service_account_info(service_account_info, scopes=SCOPES)
    client = gspread.authorize(credentials)

    ws = client.open_by_key(SPREADSHEET_ID).worksheet(PROSPECTS_SHEET)

    # Ensure headers exist & are correct (optional safety check)
    headers = ws.row_values(1)
    expected = ["Name", "Email", "Comments"]
    if [h.strip() for h in headers] != expected:
        raise ValueError(f"Unexpected headers in '{PROSPECTS_SHEET}'. Expected {expected}, got {headers}")

    ws.append_row([name, email, comments], value_input_option="USER_ENTERED")

    return {
        "status": "ok",
        "message": "Prospect added.",
        "prospect": {"Name": name, "Email": email, "Comments": comments},
    }