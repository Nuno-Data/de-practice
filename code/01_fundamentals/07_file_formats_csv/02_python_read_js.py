# File Formats: CSV, JSON, Avro, Parquet, ORC: Python: read JSON Lines one record at a time

import io, json

file = io.StringIO('{"id": 1, "total": 20}\n{"id": 2, "total": 30}\n')
total = sum(json.loads(line)["total"] for line in file)
print(total)

# Output: 50
