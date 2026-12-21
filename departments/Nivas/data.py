"""
Nawas department – data access layer (Google Sheets).
All nawas-specific worksheet names and business logic live here.
Other departments will have their own data.py.
"""

import pandas as pd
from typing import Optional
from backend import sheets as gs

# Worksheet names (prefixed so multiple departments can share one spreadsheet)
PREFIX = "Nawas_"

ROOMS_SHEET = PREFIX + "Rooms"
ITEMS_SHEET = PREFIX + "Items"
INVENTORY_SHEET = PREFIX + "Inventory"
TRANSACTIONS_SHEET = PREFIX + "Transactions"

ROOM_HEADERS = ["id", "name", "floor", "building", "type", "description", "created_at", "updated_by"]
ITEM_HEADERS = ["id", "name", "description", "unit", "category", "created_at", "updated_by"]
INVENTORY_HEADERS = ["room_id", "item_id", "quantity", "last_updated", "updated_by"]
TRANSACTION_HEADERS = [
    "id", "timestamp", "action", "item_id", "item_name",
    "from_room_id", "from_room_name", "to_room_id", "to_room_name",
    "quantity", "notes", "updated_by",
]


def _ws(ss, title, headers):
    return gs.ensure_worksheet(ss, title, headers)


# ---------- Load ----------

def load_rooms(ss) -> pd.DataFrame:
    return gs.read_worksheet(_ws(ss, ROOMS_SHEET, ROOM_HEADERS), ROOM_HEADERS)


def load_items(ss) -> pd.DataFrame:
    return gs.read_worksheet(_ws(ss, ITEMS_SHEET, ITEM_HEADERS), ITEM_HEADERS)


def load_inventory(ss) -> pd.DataFrame:
    df = gs.read_worksheet(_ws(ss, INVENTORY_SHEET, INVENTORY_HEADERS), INVENTORY_HEADERS)
    if not df.empty and "quantity" in df.columns:
        df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0).astype(int)
    return df


def load_transactions(ss) -> pd.DataFrame:
    return gs.read_worksheet(_ws(ss, TRANSACTIONS_SHEET, TRANSACTION_HEADERS), TRANSACTION_HEADERS)


# ---------- Write ----------

def add_room(ss, name: str, floor: str, building: str, room_type: str, description: str, updated_by: str) -> str:
    rid = gs.new_id()
    gs.append_row(
        _ws(ss, ROOMS_SHEET, ROOM_HEADERS),
        [rid, name, floor, building, room_type, description, gs.now_str(), updated_by],
    )
    return rid


def add_item(ss, name: str, description: str, unit: str, category: str, updated_by: str) -> str:
    iid = gs.new_id()
    gs.append_row(
        _ws(ss, ITEMS_SHEET, ITEM_HEADERS),
        [iid, name, description, unit, category, gs.now_str(), updated_by],
    )
    return iid


def update_inventory_quantity(ss, room_id: str, item_id: str, new_qty: int, updated_by: str):
    ws = _ws(ss, INVENTORY_SHEET, INVENTORY_HEADERS)
    records = ws.get_all_records()
    now = gs.now_str()

    for idx, row in enumerate(records, start=2):
        if str(row.get("room_id")) == str(room_id) and str(row.get("item_id")) == str(item_id):
            if new_qty <= 0:
                ws.delete_rows(idx)
            else:
                ws.update(f"A{idx}:E{idx}", [[room_id, item_id, new_qty, now, updated_by]])
            return

    if new_qty > 0:
        gs.append_row(ws, [room_id, item_id, new_qty, now, updated_by])


def log_transaction(
    ss,
    action: str,
    item_id: str,
    item_name: str,
    from_room_id: Optional[str],
    from_room_name: Optional[str],
    to_room_id: Optional[str],
    to_room_name: Optional[str],
    quantity: int,
    notes: str,
    updated_by: str,
):
    gs.append_row(
        _ws(ss, TRANSACTIONS_SHEET, TRANSACTION_HEADERS),
        [
            gs.new_id(),
            gs.now_str(),
            action,
            item_id,
            item_name,
            from_room_id or "",
            from_room_name or "",
            to_room_id or "",
            to_room_name or "",
            quantity,
            notes,
            updated_by,
        ],
    )


# ---------- Helpers ----------

def get_room_name(rooms_df: pd.DataFrame, room_id: str) -> str:
    if rooms_df.empty:
        return ""
    match = rooms_df[rooms_df["id"].astype(str) == str(room_id)]
    return match.iloc[0]["name"] if not match.empty else ""


def get_item_name(items_df: pd.DataFrame, item_id: str) -> str:
    if items_df.empty:
        return ""
    match = items_df[items_df["id"].astype(str) == str(item_id)]
    return match.iloc[0]["name"] if not match.empty else ""
