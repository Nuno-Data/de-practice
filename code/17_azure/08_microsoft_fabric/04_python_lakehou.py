# Microsoft Fabric and OneLake: Python: lakehouse or warehouse

def choose(language, multi_table_transactions):
    return "warehouse" if language == "T-SQL" and multi_table_transactions else "lakehouse"

print(choose("T-SQL", True), choose("PySpark", False))

# Output: warehouse lakehouse
