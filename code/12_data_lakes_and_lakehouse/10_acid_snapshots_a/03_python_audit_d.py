# ACID, Snapshots and Time Travel: Python: audit Delta history

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [2]}), mode="append")
    table = DeltaTable(folder)
    print(table.version(), len(list(table.history())))

# Output: 1 2
