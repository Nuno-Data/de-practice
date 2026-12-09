# The Small Files Problem and Compaction: Python: compact Delta files

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    for number in range(5):
        write_deltalake(folder, pa.table({"id": [number]}), mode="append")
    table = DeltaTable(folder)
    before = len(table.file_uris())
    table.optimize.compact()
    table = DeltaTable(folder)
    print(before, len(table.file_uris()), table.to_pyarrow_table(engine="datafusion").num_rows)

# Output: 5 1 5. The same rows use fewer active files.
