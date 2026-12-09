# Delta Lake: Python: add a nullable column deliberately

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [2], "city": ["Porto"]}), mode="append", schema_mode="merge")
    rows = DeltaTable(folder).to_pyarrow_table(engine="datafusion").to_pylist()
    print(sorted((row["id"], row["city"]) for row in rows))

# Output: [(1, None), (2, 'Porto')]
