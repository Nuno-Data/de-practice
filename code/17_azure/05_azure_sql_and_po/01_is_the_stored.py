# Azure SQL and PostgreSQL: Is the stored version still valid

stored, minimum_valid = 400, 650
print("full reload" if stored < minimum_valid else "incremental")

# Output: full reload. The pipeline was stopped longer than the retention.
