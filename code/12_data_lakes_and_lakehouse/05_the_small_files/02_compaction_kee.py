# The Small Files Problem and Compaction: Compaction keeps old files until cleanup

import tempfile
from pathlib import Path
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    for i in range(5):
        write_deltalake(folder, pa.table({"id": [i]}), mode="append")
    DeltaTable(folder).optimize.compact()
    table = DeltaTable(folder)
    on_disk = len(list(Path(folder).glob("*.parquet")))
    print(len(table.file_uris()), on_disk, table.version())

# Output: 1 6 5. One active file, six on disk, and compaction itself is version 5.
