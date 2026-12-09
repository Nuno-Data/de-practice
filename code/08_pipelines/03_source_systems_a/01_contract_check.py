# Source Systems and Data Contracts: Contract check with severity

def evaluate(rows, expected_min):
    result = {"stop": [], "quarantine": 0, "accept": 0}
    if len(rows) < expected_min:
        result["stop"].append("volume")
    for row in rows:
        if row.get("id") is None:
            result["stop"].append("missing key")
        elif not isinstance(row.get("total"), (int, float)):
            result["quarantine"] += 1
        else:
            result["accept"] += 1
    return result

print(evaluate([{"id": 1, "total": 20}, {"id": 2, "total": "x"}], 2))
print(evaluate([{"id": None, "total": 1}], 100))

# Output: one accepted and one quarantined, then a stop for volume and missing key
