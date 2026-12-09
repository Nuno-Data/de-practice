# Lake vs Warehouse vs Lakehouse: Schema on read fails late

raw = ['{"id": 1, "total": 10}', '{"id": 2, "total": "ten"}']
import json
accepted = [json.loads(x) for x in raw]
print(len(accepted))
try:
    print(sum(r["total"] for r in accepted))
except TypeError as e:
    print("error for the reader:", type(e).__name__)

# Output: 2 rows are accepted, and the error appears only for the reader: TypeError.
