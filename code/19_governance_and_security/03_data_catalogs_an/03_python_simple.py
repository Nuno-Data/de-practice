# Data Catalogs and Metadata: Python: simple catalog search

catalog = [
    {"name": "fct_sales", "desc": "daily revenue by store", "tags": ["sales", "gold"]},
    {"name": "dim_store", "desc": "store attributes", "tags": ["sales"]},
    {"name": "raw_clicks", "desc": "web click events", "tags": ["web"]},
]
q = "revenue"
print([a["name"] for a in catalog if q in a["desc"] or q in a["tags"]])

# Output: ['fct_sales']
