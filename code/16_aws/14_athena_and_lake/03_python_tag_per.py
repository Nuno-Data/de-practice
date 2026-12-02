# Athena and Lake Formation: Python: tag permission (simulation)

table_tags = {"domain": "sales", "sensitivity": "internal"}
grant = {"domain": {"sales"}, "sensitivity": {"public", "internal"}}
print(all(table_tags[key] in values for key, values in grant.items()))

# Output: True
