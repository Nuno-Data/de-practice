# File and Object Storage Ingestion: Python: validate a header and quarantine

import csv, io

expected = ["id", "total"]
files = {"good.csv": "id,total\n1,20\n", "bad.csv": "id,amount\n2,30\n"}
result = {"load": [], "quarantine": []}
for name, text in files.items():
    header = next(csv.reader(io.StringIO(text)))
    result["load" if header == expected else "quarantine"].append(name)
print(result)

# Output: {'load': ['good.csv'], 'quarantine': ['bad.csv']}
