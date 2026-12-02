# ACID, Snapshots and Time Travel: Python: an old reader keeps its snapshot

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    reader = DeltaTable(folder)
    write_deltalake(folder, pa.table({"id": [2]}), mode="append")
    print(reader.version(), DeltaTable(folder).version())

# Output: 0 1
