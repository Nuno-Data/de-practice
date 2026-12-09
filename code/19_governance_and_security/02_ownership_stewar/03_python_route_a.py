# Ownership, Stewardship and Roles: Python: route an issue to the steward

stewards = {"finance": "fin-stewards", "sales": "sales-stewards"}
issue = {"table": "sales.orders", "problem": "unknown status code"}
print(stewards.get(issue["table"].split(".")[0], "governance-team"))

# Output: sales-stewards
