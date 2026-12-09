# Data Architecture Patterns: Lambda, Kappa, Data Mesh: Python: check a data product contract

contract = {"payment_id": str, "amount": float}

def violations(row):
    return [name for name, kind in contract.items() if not isinstance(row.get(name), kind)]

print(violations({"payment_id": "p1", "amount": 20.0}))
print(violations({"payment_id": "p2", "amount": "20"}))

# Output: [], then ['amount']
