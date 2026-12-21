"""
Shared configuration & department registry.
To add a new department later:
  1. Create departments/<name>/ with its own data.py + ui modules + app.py
  2. Register it in DEPARTMENTS below
  3. Done – root app stays untouched
"""

# Registry of available departments
# key = internal id, value = {label, module_path, description}
DEPARTMENTS = {
    "nawas": {
        "label": "🏛️ Nawas",
        "module": "departments.nawas.app",
        "description": "Rooms, toilets, materials & stock tracking for Nawas",
    },
    # Future examples (uncomment when ready):
    # "kitchen": {
    #     "label": "🍲 Kitchen / Annadanam",
    #     "module": "departments.kitchen.app",
    #     "description": "Kitchen inventory, utensils, raw materials",
    # },
    # "admin": {
    #     "label": "📋 Admin Office",
    #     "module": "departments.admin.app",
    #     "description": "Office supplies, documents, stationery",
    # },
}
