# File Formats: CSV, JSON, Avro, Parquet, ORC: Python: protect identifiers in CSV

import csv, io

data = io.StringIO('customer_id,name\n00042,"Silva, Ana"\n')
row = next(csv.DictReader(data))
print(row["customer_id"], row["name"])

# Output: 00042 Silva, Ana
