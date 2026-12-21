"""Nawas – Items Master page"""

import streamlit as st
from departments.nawas import data as nawas_data


def render(ss, items_df, inv_df, current_user: str):
    st.title("📦 Items / Materials Master")

    tab1, tab2 = st.tabs(["➕ Add New Item", "📋 All Items"])

    with tab1:
        with st.form("add_item_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("Item Name *", placeholder="e.g. Chair, Cleaning Cloth")
                unit = st.text_input("Unit", value="pcs", placeholder="pcs, kg, litre, set...")
            with c2:
                category = st.selectbox(
                    "Category",
                    ["General", "Cleaning", "Furniture", "Electrical", "Kitchen", "Decor", "Other"],
                )
                description = st.text_area("Description")

            if st.form_submit_button("Add Item", type="primary"):
                if not name.strip():
                    st.error("Name is required.")
                else:
                    iid = nawas_data.add_item(
                        ss, name.strip(), description.strip(), unit.strip(), category, current_user
                    )
                    st.success(f"✅ Added **{name}** (ID: `{iid}`)")
                    st.cache_data.clear()
                    st.rerun()

    with tab2:
        if items_df.empty:
            st.info("No items defined yet.")
            return

        display = items_df.copy()
        if not inv_df.empty:
            totals = inv_df.groupby("item_id")["quantity"].sum().reset_index()
            totals.columns = ["id", "total_in_rooms"]
            display = display.merge(totals, on="id", how="left")
            display["total_in_rooms"] = display["total_in_rooms"].fillna(0).astype(int)
        else:
            display["total_in_rooms"] = 0

        st.dataframe(
            display[["name", "category", "unit", "total_in_rooms", "description", "updated_by"]],
            use_container_width=True,
            hide_index=True,
        )
