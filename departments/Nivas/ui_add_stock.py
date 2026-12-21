"""Nawas – Add Stock to Room page"""

import streamlit as st
from departments.nawas import data as nawas_data


def render(ss, rooms_df, items_df, inv_df, current_user: str):
    st.title("➕ Add / Assign Stock to a Room")

    if rooms_df.empty or items_df.empty:
        st.warning("Create rooms and items first.")
        return

    with st.form("add_stock_form"):
        room_options = {
            f"{r['name']} ({r.get('building', '')} / {r.get('floor', '')})": r["id"]
            for _, r in rooms_df.iterrows()
        }
        item_options = {
            f"{i['name']} ({i.get('category', '')})": i["id"] for _, i in items_df.iterrows()
        }

        c1, c2 = st.columns(2)
        with c1:
            room_label = st.selectbox("Room *", list(room_options.keys()))
        with c2:
            item_label = st.selectbox("Item *", list(item_options.keys()))

        qty = st.number_input("Quantity to add *", min_value=1, value=1, step=1)
        notes = st.text_input("Notes (optional)")

        if st.form_submit_button("Add Stock to Room", type="primary"):
            room_id = room_options[room_label]
            item_id = item_options[item_label]

            existing = inv_df[
                (inv_df["room_id"].astype(str) == str(room_id))
                & (inv_df["item_id"].astype(str) == str(item_id))
            ]
            current = int(existing.iloc[0]["quantity"]) if not existing.empty else 0
            new_qty = current + qty

            nawas_data.update_inventory_quantity(ss, room_id, item_id, new_qty, current_user)

            item_name = nawas_data.get_item_name(items_df, item_id)
            room_name = nawas_data.get_room_name(rooms_df, room_id)

            nawas_data.log_transaction(
                ss, "ADD", item_id, item_name,
                None, "Central System", room_id, room_name,
                qty, notes, current_user,
            )
            st.success(f"✅ Added {qty} × **{item_name}** to **{room_name}** (now {new_qty})")
            st.cache_data.clear()
            st.rerun()
