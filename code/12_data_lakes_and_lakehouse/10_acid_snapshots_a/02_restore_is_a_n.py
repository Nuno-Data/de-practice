# ACID, Snapshots and Time Travel: Restore is a new version

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1, 2]}))
    write_deltalake(folder, pa.table({"id": [99]}), mode="overwrite")
    DeltaTable(folder).restore(0)
    table = DeltaTable(folder)
    old = DeltaTable(folder, version=1)
    rows = table.to_pyarrow_table(engine="datafusion")["id"].to_pylist()
    print(table.version(), sorted(rows), old.to_pyarrow_table(engine="datafusion")["id"].to_pylist())

# Output: 2 [1, 2] [99]. The bad version 1 remains in history.
