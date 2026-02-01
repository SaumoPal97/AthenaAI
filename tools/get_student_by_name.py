from typing import Any, Dict, Optional
import re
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

@tool
def get_row_by_name(
    lookup_column: str,
    lookup_value: str
) -> Optional[Dict[str, Any]]:
    """
    Watson Orchestrate Tool:
    Fetch a row from Google Sheets by matching a column value.

    Args:
        lookup_column: Column header to search (e.g. "name")
        lookup_value: Value to match (e.g. "John Doe")

    Returns:
        Dict representing the matched row, or None if not found
    """

    # Authenticate
    credentials = Credentials.from_service_account_info(
        service_account_info,
        scopes=SCOPES
    )
    client = gspread.authorize(credentials)

    # Open sheet + worksheet
    sheet = client.open_by_key(SPREADSHEET_ID)
    worksheet = sheet.worksheet(WORKSHEET_NAME)

    # Fetch all records as dicts
    records = worksheet.get_all_records()

    # Search for matching row
    for row in records:
        if str(row.get(lookup_column, "")).strip().lower() == lookup_value.strip().lower():
            return row

    return None