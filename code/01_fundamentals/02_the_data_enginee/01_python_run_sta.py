# The Data Engineering Lifecycle: Python: run stages in order

def ingest():
    return [{"id": 1, "amount": "10"}, {"id": 1, "amount": "10"}, {"id": 2, "amount": "5"}]

def transform(rows):
    unique = {row["id"]: row for row in rows}
    return [{"id": r["id"], "amount": int(r["amount"])} for r in unique.values()]

def serve(rows):
    return {"orders": len(rows), "revenue": sum(r["amount"] for r in rows)}

print(serve(transform(ingest())))

# Output: {'orders': 2, 'revenue': 15}
