# Data Catalogs and Metadata: Generate metadata from code

dbt_like = {"models": [{"name": "fct_sales", "description": "One row per order line", "meta": {"owner": "sales", "tier": 1}, "columns": {"customer_email": {"tags": ["confidential"]}}}]}
for m in dbt_like["models"]:
    sensitive = [c for c, v in m["columns"].items() if "confidential" in v.get("tags", [])]
    print(m["name"], m["meta"]["owner"], m["meta"]["tier"], sensitive)

# Output: fct_sales sales 1 ['customer_email']. A catalog can import this on every deploy.
