"""Nawas – Search Anywhere page"""

import streamlit as st


def render(rooms_df, items_df, inv_df, txns_df):
    st.title("🔍 Search – Where is this item? / What moved where?")

    query = st.text_input(
        "Search by item name, room name, building, or notes",
        placeholder="e.g. lamp, toilet, main sanctum...",
    )

    if not query:
        return

    q = query.strip().lower()

    st.subheader("📦 Matching Items in Rooms")
    if inv_df.empty:
        st.info("No inventory data.")
    else:
        merged = inv_df.merge(
            rooms_df[["id", "name", "building", "floor"]].rename(
                columns={"id": "room_id", "name": "room_name"}
            ),
            on="room_id",
            how="left",
        ).merge(
            items_df[["id", "name", "category", "unit"]].rename(
                columns={"id": "item_id", "name": "item_name"}
            ),
            on="item_id",
            how="left",
        )
        mask = (
            merged["item_name"].str.lower().str.contains(q, na=False)
            | merged["room_name"].str.lower().str.contains(q, na=False)
            | merged["building"].str.lower().str.contains(q, na=False)
            | merged["category"].str.lower().str.contains(q, na=False)
        )
        results = merged[mask]
        if results.empty:
            st.info("No matching stock found.")
        else:
            st.dataframe(
                results[
                    [
                        "item_name", "category", "quantity", "unit",
                        "room_name", "building", "floor", "last_updated", "updated_by",
                    ]
                ],
                use_container_width=True,
                hide_index=True,
            )

    st.subheader("📜 Matching Transactions")
    if txns_df.empty:
        st.info("No transactions yet.")
    else:
        tmask = (
            txns_df["item_name"].str.lower().str.contains(q, na=False)
            | txns_df["from_room_name"].str.lower().str.contains(q, na=False)
            | txns_df["to_room_name"].str.lower().str.contains(q, na=False)
            | txns_df["notes"].str.lower().str.contains(q, na=False)
            | txns_df["updated_by"].str.lower().str.contains(q, na=False)
        )
        tresults = txns_df[tmask].sort_values("timestamp", ascending=False)
        if tresults.empty:
            st.info("No matching transactions.")
        else:
            st.dataframe(tresults, use_container_width=True, hide_index=True)
