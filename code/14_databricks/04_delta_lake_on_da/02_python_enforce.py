# Delta Lake on Databricks: Python: enforce a Delta constraint

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1], "total": [20]}))
    DeltaTable(folder).alter.add_constraint({"nonnegative": "total >= 0"})
    try:
        write_deltalake(folder, pa.table({"id": [2], "total": [-1]}), mode="append")
    except Exception:
        print("rejected", DeltaTable(folder).to_pyarrow_table(engine="datafusion").num_rows)

# Output: rejected 1
