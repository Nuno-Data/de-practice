# Delta Lake: Python: append and read a version

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [2]}), mode="append")
    current, old = DeltaTable(folder), DeltaTable(folder, version=0)
    print(current.version(), current.to_pyarrow_table(engine="datafusion").num_rows, old.to_pyarrow_table(engine="datafusion").num_rows)

# Output: 1 2 1
