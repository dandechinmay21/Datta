"""
Generic Google Sheets backend.
Reusable by any department (Temple, Kitchen, Admin, Maintenance, etc.)
"""

import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
import uuid
from typing import Optional, List, Any

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def get_client():
    """Create gspread client from Streamlit secrets or local credentials.json."""
    try:
        if "gcp_service_account" in st.secrets:
            creds = Credentials.from_service_account_info(
                st.secrets["gcp_service_account"], scopes=SCOPES
            )
            return gspread.authorize(creds)
    except Exception:
        pass

    try:
        creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
        return gspread.authorize(creds)
    except Exception as e:
        st.error(
            "❌ Google Sheets credentials not found.\n\n"
            "Add `credentials.json` in the project root **or** "
            "put the service-account JSON under `[gcp_service_account]` in Streamlit secrets.\n\n"
            f"Detail: {e}"
        )
        st.stop()


def open_spreadsheet(spreadsheet_id: str):
    """Open a spreadsheet by ID."""
    client = get_client()
    try:
        return client.open_by_key(spreadsheet_id)
    except Exception as e:
        st.error(f"Could not open spreadsheet. Check ID and sharing permissions.\n{e}")
        st.stop()


def ensure_worksheet(ss, title: str, headers: List[str]):
    """Create worksheet with headers if it does not exist. Return the worksheet."""
    existing = [ws.title for ws in ss.worksheets()]
    if title not in existing:
        ws = ss.add_worksheet(title=title, rows=2000, cols=max(len(headers), 10))
        ws.append_row(headers)
        return ws
    return ss.worksheet(title)


def read_worksheet(ws, headers: List[str]) -> pd.DataFrame:
    """Read a worksheet into a clean DataFrame with expected columns."""
    data = ws.get_all_records()
    if not data:
        return pd.DataFrame(columns=headers)
    df = pd.DataFrame(data)
    for h in headers:
        if h not in df.columns:
            df[h] = ""
    return df[headers]


def append_row(ws, values: List[Any]):
    ws.append_row(values, value_input_option="USER_ENTERED")


def new_id() -> str:
    return str(uuid.uuid4())[:8]


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
