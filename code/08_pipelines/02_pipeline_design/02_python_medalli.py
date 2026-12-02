# Pipeline Design Patterns: Python: medallion layers

bronze = [{"id": 1, "city": " porto "}, {"id": 1, "city": " porto "}, {"id": 2, "city": "LISBON"}]
silver = {row["id"]: {"id": row["id"], "city": row["city"].strip().title()} for row in bronze}
gold = {"customers": len(silver), "cities": sorted(row["city"] for row in silver.values())}
print(gold)

# Output: {'customers': 2, 'cities': ['Lisbon', 'Porto']}
