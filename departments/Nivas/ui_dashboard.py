"""Nawas – Dashboard page"""

import streamlit as st
import pandas as pd


def render(rooms_df, items_df, inv_df, txns_df):
    st.title("🏛️ Nawas Dashboard")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Rooms", len(rooms_df))
    c2.metric("Item Types", len(items_df))
    total_qty = int(inv_df["quantity"].sum()) if not inv_df.empty else 0
    c3.metric("Total Units in Rooms", total_qty)
    c4.metric("Transactions", len(txns_df))

    st.markdown("---")
    st.subheader("Recent Activity")
    if txns_df.empty:
        st.info("No transactions yet.")
    else:
        recent = txns_df.sort_values("timestamp", ascending=False).head(15)
        st.dataframe(recent, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Rooms Overview")
    if rooms_df.empty:
        st.info("No rooms created yet.")
    else:
        display = rooms_df.copy()
        if not inv_df.empty:
            counts = inv_df.groupby("room_id")["quantity"].sum().reset_index()
            counts.columns = ["id", "total_units"]
            display = display.merge(counts, on="id", how="left")
            display["total_units"] = display["total_units"].fillna(0).astype(int)
        cols = ["name", "building", "floor", "type", "description"]
        if "total_units" in display.columns:
            cols.append("total_units")
        st.dataframe(display[cols], use_container_width=True, hide_index=True)
