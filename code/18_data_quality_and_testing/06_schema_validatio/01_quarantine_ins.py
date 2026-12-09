# Schema Validation and Data Contracts: Quarantine instead of failing everything

rows = [{"id": 1, "amount": "10.5"}, {"id": 2, "amount": "N/A"}, {"id": 3, "amount": "7"}]
good, quarantine = [], []
for r in rows:
    try:
        good.append({**r, "amount": float(r["amount"])})
    except ValueError as e:
        quarantine.append({**r, "error": str(e)[:30]})
failure_rate = len(quarantine) / len(rows)
print(len(good), quarantine[0]["id"], round(failure_rate, 2), "stop" if failure_rate > 0.1 else "continue")

# Output: 2 2 0.33 stop. Bad rows are kept with their error, and a high failure rate stops the batch.
