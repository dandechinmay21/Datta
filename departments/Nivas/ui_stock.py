"""Nawas – Stock by Room page"""

import streamlit as st
import pandas as pd


def render(rooms_df, items_df, inv_df):
    st.title("📊 Current Stock by Room")

    if rooms_df.empty or items_df.empty:
        st.warning("Please create some Rooms and Items first.")
        return

    if inv_df.empty:
        st.info("No stock recorded in any room yet.")
        return

    merged = inv_df.merge(
        rooms_df[["id", "name", "building", "floor", "type"]].rename(
            columns={"id": "room_id", "name": "room_name"}
        ),
        on="room_id",
        how="left",
    ).merge(
        items_df[["id", "name", "unit", "category"]].rename(
            columns={"id": "item_id", "name": "item_name"}
        ),
        on="item_id",
        how="left",
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        f_building = st.multiselect("Building", sorted(merged["building"].dropna().unique()))
    with c2:
        f_room = st.multiselect("Room", sorted(merged["room_name"].dropna().unique()))
    with c3:
        f_cat = st.multiselect("Category", sorted(merged["category"].dropna().unique()))

    filtered = merged.copy()
    if f_building:
        filtered = filtered[filtered["building"].isin(f_building)]
    if f_room:
        filtered = filtered[filtered["room_name"].isin(f_room)]
    if f_cat:
        filtered = filtered[filtered["category"].isin(f_cat)]

    st.dataframe(
        filtered[
            [
                "room_name", "building", "floor", "item_name", "category",
                "quantity", "unit", "last_updated", "updated_by",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("---")
    st.subheader("Total Stock Summary (all rooms)")
    summary = (
        filtered.groupby(["item_name", "category", "unit"])["quantity"]
        .sum()
        .reset_index()
        .rename(columns={"quantity": "total_quantity"})
    )
    st.dataframe(summary, use_container_width=True, hide_index=True)
