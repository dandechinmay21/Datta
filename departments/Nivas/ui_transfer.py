"""Nawas – Transfer & Return page"""

import streamlit as st
from departments.nawas import data as nawas_data


def render(ss, rooms_df, items_df, inv_df, current_user: str):
    st.title("🔄 Transfer / Return")

    if rooms_df.empty or items_df.empty:
        st.warning("Create rooms and items first.")
        return

    room_options = {
        f"{r['name']} ({r.get('building', '')})": r["id"] for _, r in rooms_df.iterrows()
    }

    # ---------- Transfer ----------
    st.markdown("### Transfer from one room → another room")
    with st.form("transfer_form"):
        c1, c2 = st.columns(2)
        with c1:
            from_label = st.selectbox("From Room *", list(room_options.keys()), key="from_r")
        with c2:
            to_label = st.selectbox("To Room *", list(room_options.keys()), key="to_r")

        from_id = room_options[from_label]
        to_id = room_options[to_label]

        from_stock = inv_df[inv_df["room_id"].astype(str) == str(from_id)]
        item_options = {}
        if not from_stock.empty:
            for _, row in from_stock.iterrows():
                iname = nawas_data.get_item_name(items_df, row["item_id"])
                item_options[f"{iname} (available: {row['quantity']})"] = (
                    row["item_id"],
                    int(row["quantity"]),
                )

        selected = st.selectbox(
            "Item *",
            list(item_options.keys()) if item_options else ["— no items —"],
        )
        qty = st.number_input("Quantity *", min_value=1, value=1, step=1)
        notes = st.text_input("Notes (optional)")

        if st.form_submit_button("Transfer", type="primary"):
            if from_id == to_id:
                st.error("From and To rooms cannot be the same.")
            elif not item_options:
                st.error("No items available in source room.")
            else:
                item_id, available = item_options[selected]
                if qty > available:
                    st.error(f"Only {available} available.")
                else:
                    nawas_data.update_inventory_quantity(
                        ss, from_id, item_id, available - qty, current_user
                    )
                    dest = inv_df[
                        (inv_df["room_id"].astype(str) == str(to_id))
                        & (inv_df["item_id"].astype(str) == str(item_id))
                    ]
                    current_dest = int(dest.iloc[0]["quantity"]) if not dest.empty else 0
                    nawas_data.update_inventory_quantity(
                        ss, to_id, item_id, current_dest + qty, current_user
                    )

                    item_name = nawas_data.get_item_name(items_df, item_id)
                    from_name = nawas_data.get_room_name(rooms_df, from_id)
                    to_name = nawas_data.get_room_name(rooms_df, to_id)

                    nawas_data.log_transaction(
                        ss, "TRANSFER", item_id, item_name,
                        from_id, from_name, to_id, to_name,
                        qty, notes, current_user,
                    )
                    st.success(f"✅ Transferred {qty} × **{item_name}** : {from_name} → {to_name}")
                    st.cache_data.clear()
                    st.rerun()

    # ---------- Return ----------
    st.markdown("---")
    st.markdown("### Return Item to Central System (remove from room)")
    st.caption("Use when an item is returned / consumed / no longer needed in that room.")

    with st.form("return_form"):
        room_label = st.selectbox("Room *", list(room_options.keys()), key="ret_room")
        room_id = room_options[room_label]

        room_stock = inv_df[inv_df["room_id"].astype(str) == str(room_id)]
        ret_options = {}
        if not room_stock.empty:
            for _, row in room_stock.iterrows():
                iname = nawas_data.get_item_name(items_df, row["item_id"])
                ret_options[f"{iname} (available: {row['quantity']})"] = (
                    row["item_id"],
                    int(row["quantity"]),
                )

        ret_label = st.selectbox(
            "Item to return *",
            list(ret_options.keys()) if ret_options else ["— no items —"],
        )
        ret_qty = st.number_input("Quantity *", min_value=1, value=1, step=1, key="ret_qty")
        ret_notes = st.text_input("Notes", key="ret_notes")

        if st.form_submit_button("Return from Room", type="primary"):
            if not ret_options:
                st.error("No items in this room.")
            else:
                item_id, available = ret_options[ret_label]
                if ret_qty > available:
                    st.error(f"Only {available} available.")
                else:
                    nawas_data.update_inventory_quantity(
                        ss, room_id, item_id, available - ret_qty, current_user
                    )
                    item_name = nawas_data.get_item_name(items_df, item_id)
                    room_name = nawas_data.get_room_name(rooms_df, room_id)
                    nawas_data.log_transaction(
                        ss, "RETURN", item_id, item_name,
                        room_id, room_name, None, "Central System",
                        ret_qty, ret_notes, current_user,
                    )
                    st.success(f"✅ Returned {ret_qty} × **{item_name}** from **{room_name}**")
                    st.cache_data.clear()
                    st.rerun()
