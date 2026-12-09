# Glue: Python: catch risky schema inference

values = ["00123", "00456"]
inferred = "int" if all(value.isdigit() for value in values) else "string"
print(inferred, any(len(value) > 1 and value.startswith("0") for value in values))

# Output: int True. The identifier should remain text.
