# OPTIMIZE, VACUUM and Liquid Clustering: Python: compact a real Delta table

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    for number in range(6):
        write_deltalake(folder, pa.table({"id": [number]}), mode="append")
    table = DeltaTable(folder)
    before = len(table.file_uris())
    table.optimize.compact()
    print(before, len(DeltaTable(folder).file_uris()), DeltaTable(folder).to_pyarrow_table(engine="datafusion").num_rows)

# Output: 6 1 6
