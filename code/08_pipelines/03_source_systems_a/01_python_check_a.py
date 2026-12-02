# Source Systems and Data Contracts: Python: check a contract

contract = {"id": (int, True), "email": (str, True), "city": (str, False)}

def violations(row):
    errors = [f"unexpected:{name}" for name in row if name not in contract]
    for name, (kind, required) in contract.items():
        if row.get(name) is None:
            if required:
                errors.append(f"missing:{name}")
        elif type(row[name]) is not kind:
            errors.append(f"type:{name}")
    return errors

print(violations({"id": "1", "city": "Porto", "extra": True}))

# Output: ['unexpected:extra', 'type:id', 'missing:email']
