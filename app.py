"""
Multi-Department Inventory System
Entry point. Departments are isolated – add new ones without touching this file
beyond registering them in shared/config.py.
"""

import streamlit as st
import importlib
from backend import sheets as gs
from shared.config import DEPARTMENTS

# -------------------------------------------------
# Page config
# -------------------------------------------------
st.set_page_config(
    page_title="Temple & Department Inventory",
    page_icon="🛕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------------------------------------
# Sidebar – connection & global settings
# -------------------------------------------------
st.sidebar.title("Inventory System")
st.sidebar.markdown("---")

# Spreadsheet ID
if "spreadsheet_id" not in st.session_state:
    st.session_state.spreadsheet_id = ""

spreadsheet_id = st.sidebar.text_input(
    "Google Spreadsheet ID",
    value=st.session_state.spreadsheet_id,
    help="The long ID from the Google Sheet URL (between /d/ and /edit)",
)
if spreadsheet_id:
    st.session_state.spreadsheet_id = spreadsheet_id.strip()

# Current user (audit trail)
current_user = st.sidebar.text_input("Your Name (audit log)", value="Admin")

st.sidebar.markdown("---")

# Department selector
dept_options = {v["label"]: k for k, v in DEPARTMENTS.items()}
selected_label = st.sidebar.selectbox("Select Department", list(dept_options.keys()))
selected_dept = dept_options[selected_label]

st.sidebar.markdown("---")
st.sidebar.caption(
    "Each department has its own worksheets "
    "(e.g. Temple_Rooms, Temple_Items…). "
    "New departments can be added without affecting existing ones."
)

# -------------------------------------------------
# Guard – need spreadsheet ID
# -------------------------------------------------
if not st.session_state.spreadsheet_id:
    st.title("🛕 Multi-Department Inventory System")
    st.warning("Please enter a **Google Spreadsheet ID** in the sidebar to continue.")
    st.markdown(
        """
        ### How to get the Spreadsheet ID
        Open your Google Sheet → look at the URL:
        ```
        https://docs.google.com/spreadsheets/d/THIS_IS_THE_ID/edit
        ```
        Copy the long string between `/d/` and `/edit`.

        ### Available Departments
        """
    )
    for d in DEPARTMENTS.values():
        st.markdown(f"- **{d['label']}** — {d['description']}")
    st.stop()

# Open the shared spreadsheet
ss = gs.open_spreadsheet(st.session_state.spreadsheet_id)

# -------------------------------------------------
# Load & run the selected department
# -------------------------------------------------
dept_info = DEPARTMENTS[selected_dept]
module = importlib.import_module(dept_info["module"])
module.run(ss, current_user)
