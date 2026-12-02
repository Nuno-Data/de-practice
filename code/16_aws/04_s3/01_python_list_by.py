# S3: Python: list by prefix

keys = ["raw/orders/a.json", "raw/customers/b.json", "clean/orders/a.parquet"]
print([key for key in keys if key.startswith("raw/")])

# Output: two raw keys
