"""Nawas – Rooms & Buildings page"""

import streamlit as st
from departments.nawas import data as nawas_data


def render(ss, rooms_df, items_df, inv_df, current_user: str):
    st.title("🚪 Rooms, Toilets & Buildings")

    tab1, tab2 = st.tabs(["➕ Create New", "📋 View & Open Room"])

    with tab1:
        with st.form("add_room_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("Room / Toilet Name *", placeholder="e.g. Room 101, Toilet Block A")
                building = st.text_input("Building", placeholder="e.g. Main Nawas, Annexe")
                floor = st.text_input("Floor", placeholder="e.g. Ground, 1st Floor")
            with c2:
                room_type = st.selectbox(
                    "Type *",
                    ["Room", "Toilet", "Storage", "Kitchen", "Office", "Hall", "Other"],
                )
                description = st.text_area("Description / Notes")

            if st.form_submit_button("Create Room", type="primary"):
                if not name.strip():
                    st.error("Name is required.")
                else:
                    rid = nawas_data.add_room(
                        ss, name.strip(), floor.strip(), building.strip(),
                        room_type, description.strip(), current_user
                    )
                    st.success(f"✅ Created **{name}** (ID: `{rid}`)")
                    st.cache_data.clear()
                    st.rerun()

    with tab2:
        if rooms_df.empty:
            st.info("No rooms yet.")
            return

        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            f_building = st.multiselect("Building", sorted(rooms_df["building"].dropna().unique()))
        with fc2:
            f_floor = st.multiselect("Floor", sorted(rooms_df["floor"].dropna().unique()))
        with fc3:
            f_type = st.multiselect("Type", sorted(rooms_df["type"].dropna().unique()))

        filtered = rooms_df.copy()
        if f_building:
            filtered = filtered[filtered["building"].isin(f_building)]
        if f_floor:
            filtered = filtered[filtered["floor"].isin(f_floor)]
        if f_type:
            filtered = filtered[filtered["type"].isin(f_type)]

        st.dataframe(filtered, use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("🔍 Open a Room – See Contents")
        options = {
            f"{r['name']} ({r['building']} / {r['floor']})": r["id"]
            for _, r in filtered.iterrows()
        }
        label = st.selectbox("Select room", list(options.keys()))
        if label:
            rid = options[label]
            room_inv = inv_df[inv_df["room_id"].astype(str) == str(rid)]
            if room_inv.empty:
                st.info("This room is currently empty.")
            else:
                merged = room_inv.merge(
                    items_df[["id", "name", "unit", "category"]],
                    left_on="item_id", right_on="id", how="left",
                )
                st.dataframe(
                    merged[["name", "category", "quantity", "unit", "last_updated", "updated_by"]],
                    use_container_width=True,
                    hide_index=True,
                )
