# Governance: Knowledge Catalog (formerly Dataplex): Python: classify with rules (demonstration)

columns = ["order_id", "email", "birth_date", "total"]
sensitive = {"email", "birth_date", "phone"}
print([column for column in columns if column in sensitive])

# Output: ['email', 'birth_date']. Name rules alone are not enough.
