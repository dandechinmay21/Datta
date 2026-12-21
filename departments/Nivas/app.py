"""
Nawas Department – main router.
All nawas pages are registered here.
Future departments will have their own app.py with the same interface.
"""

import streamlit as st
from departments.nawas import data as nawas_data
from departments.nawas import (
    ui_dashboard,
    ui_rooms,
    ui_items,
    ui_stock,
    ui_transfer,
    ui_add_stock,
    ui_history,
    ui_search,
)


PAGES = {
    "🏠 Dashboard": "dashboard",
    "🚪 Rooms & Buildings": "rooms",
    "📦 Items Master": "items",
    "📊 Stock by Room": "stock",
    "🔄 Transfer / Return": "transfer",
    "➕ Add Stock to Room": "add_stock",
    "📜 Transaction History": "history",
    "🔍 Search Anywhere": "search",
}


def run(ss, current_user: str):
    """Entry point called by the root app."""
    st.sidebar.markdown("### 🏛️ Nawas Department")
    page_label = st.sidebar.radio("Nawas Menu", list(PAGES.keys()), key="nawas_page")
    page = PAGES[page_label]

    # Load data (cached at root level ideally, but fine here)
    @st.cache_data(ttl=10)
    def _load(_sid):
        return (
            nawas_data.load_rooms(ss),
            nawas_data.load_items(ss),
            nawas_data.load_inventory(ss),
            nawas_data.load_transactions(ss),
        )

    rooms_df, items_df, inv_df, txns_df = _load(st.session_state.get("spreadsheet_id", ""))

    if page == "dashboard":
        ui_dashboard.render(rooms_df, items_df, inv_df, txns_df)
    elif page == "rooms":
        ui_rooms.render(ss, rooms_df, items_df, inv_df, current_user)
    elif page == "items":
        ui_items.render(ss, items_df, inv_df, current_user)
    elif page == "stock":
        ui_stock.render(rooms_df, items_df, inv_df)
    elif page == "transfer":
        ui_transfer.render(ss, rooms_df, items_df, inv_df, current_user)
    elif page == "add_stock":
        ui_add_stock.render(ss, rooms_df, items_df, inv_df, current_user)
    elif page == "history":
        ui_history.render(txns_df)
    elif page == "search":
        ui_search.render(rooms_df, items_df, inv_df, txns_df)
