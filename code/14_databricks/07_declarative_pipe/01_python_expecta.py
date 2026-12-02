# Declarative Pipelines: Python: expectation policies (simulation)

rows = [{"id": 1, "total": 20}, {"id": 2, "total": -1}]

def apply(policy):
    valid = [row for row in rows if row["total"] >= 0]
    if policy == "fail" and len(valid) != len(rows):
        return "failed"
    return len(rows if policy == "record" else valid)

print(apply("record"), apply("drop"), apply("fail"))

# Output: 2 1 failed
