# 🛕 Multi-Department Inventory System

Streamlit application using **Google Sheets API** as the backend.

Currently includes the **Temple** department.  
Architecture is designed so you can add **Kitchen, Admin, Maintenance**, etc. later **without touching existing code**.

---

## Folder Structure

```
temple_inventory/
├── app.py                          # Root entry point (department selector)
├── requirements.txt
├── credentials.json                # (you add this – never commit)
│
├── backend/
│   └── sheets.py                   # Generic Google Sheets helpers (shared)
│
├── shared/
│   └── config.py                   # Department registry
│
└── departments/
    └── temple/                     # ← Temple department (isolated)
        ├── app.py                  # Temple menu router
        ├── data.py                 # Temple-specific sheet names + logic
        ├── ui_dashboard.py
        ├── ui_rooms.py
        ├── ui_items.py
        ├── ui_stock.py
        ├── ui_transfer.py
        ├── ui_add_stock.py
        ├── ui_history.py
        └── ui_search.py
```

### Why this structure?

| Layer | Responsibility |
|-------|----------------|
| `backend/sheets.py` | Pure Google Sheets read/write – no business logic |
| `departments/temple/` | Everything related to Temple (rooms, items, transfers…) |
| `shared/config.py` | List of departments – add a new one here only |
| `app.py` | Just selects department and launches it |

When you add a new department (e.g. Kitchen):
1. Create `departments/kitchen/` with its own `data.py` + UI modules + `app.py`
2. Register it in `shared/config.py`
3. Done. Temple code stays completely untouched.

Worksheets are also namespaced: `Temple_Rooms`, `Temple_Items`, `Temple_Inventory`, `Temple_Transactions`.  
A future Kitchen department would use `Kitchen_Rooms`, `Kitchen_Items`, etc. on the **same spreadsheet**.

---

## Features (Temple Department)

- Create rooms / toilets with **building + floor + type**
- Open any room → see what is inside
- Items master list with categories
- Add stock to any room
- Transfer items between rooms
- Return items back to central system
- Full transaction history (who, when, from → to)
- Search across rooms, items and history
- Total stock summary

---

## Google Sheets Setup (one-time)

### 1. Service Account

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create / select a project
3. Enable **Google Sheets API** and **Google Drive API**
4. IAM & Admin → Service Accounts → Create
5. Keys → Add Key → JSON → download and rename to `credentials.json`
6. Place `credentials.json` in the project root

### 2. Spreadsheet

1. Create a blank Google Spreadsheet
2. Copy the Spreadsheet ID from the URL:
   ```
   https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit
   ```
3. Share the sheet with the service-account email (Editor permission)

### 3. (Optional) Streamlit Cloud

Put the full service-account JSON under `[gcp_service_account]` in secrets, plus:

```toml
spreadsheet_id = "your-id-here"
```

---

## Run

```bash
cd temple_inventory
pip install -r requirements.txt
streamlit run app.py
```

1. Paste Spreadsheet ID in the sidebar  
2. Enter your name (for audit trail)  
3. Select **Temple** department  
4. Worksheets are auto-created on first use

---

## Adding a New Department (example)

```python
# shared/config.py
DEPARTMENTS = {
    "temple": { ... },
    "kitchen": {
        "label": "🍲 Kitchen",
        "module": "departments.kitchen.app",
        "description": "Kitchen inventory & utensils",
    },
}
```

Then create `departments/kitchen/` following the same pattern as `departments/temple/`.

---

## Notes

- All data lives in Google Sheets (near real-time)
- Short cache (10 s) on reads for responsiveness
- Multiple users can work on the same sheet
- Never commit `credentials.json`
