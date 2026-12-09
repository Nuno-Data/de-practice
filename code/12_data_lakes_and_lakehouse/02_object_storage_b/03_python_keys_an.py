# Object Storage Basics: Python: keys and prefixes

keys = ["raw/orders/2026-01-01.json", "raw/orders/2026-01-02.json", "raw/customers/data.json"]
print([key for key in keys if key.startswith("raw/orders/")])

# Output: two order keys
