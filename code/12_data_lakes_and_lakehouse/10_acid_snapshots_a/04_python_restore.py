# ACID, Snapshots and Time Travel: Python: restore a Delta version

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [99]}), mode="overwrite")
    table = DeltaTable(folder)
    table.restore(0)
    print(DeltaTable(folder).version(), DeltaTable(folder).to_pyarrow_table(engine="datafusion")["id"].to_pylist())

# Output: 2 [1]. Restore creates a new version.
