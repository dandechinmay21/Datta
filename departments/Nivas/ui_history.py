"""Nawas – Transaction History page"""

import streamlit as st
from datetime import datetime


def render(txns_df):
    st.title("📜 Transaction History")

    if txns_df.empty:
        st.info("No transactions recorded yet.")
        return

    c1, c2, c3 = st.columns(3)
    with c1:
        actions = st.multiselect("Action type", sorted(txns_df["action"].unique()))
    with c2:
        users = st.multiselect("Updated by", sorted(txns_df["updated_by"].dropna().unique()))
    with c3:
        search_item = st.text_input("Search item name")

    filtered = txns_df.copy()
    if actions:
        filtered = filtered[filtered["action"].isin(actions)]
    if users:
        filtered = filtered[filtered["updated_by"].isin(users)]
    if search_item:
        filtered = filtered[filtered["item_name"].str.contains(search_item, case=False, na=False)]

    filtered = filtered.sort_values("timestamp", ascending=False)
    st.dataframe(filtered, use_container_width=True, hide_index=True)

    st.download_button(
        "Download as CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name=f"nawas_transactions_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
    )
