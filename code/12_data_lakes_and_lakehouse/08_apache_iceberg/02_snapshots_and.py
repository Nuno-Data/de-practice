# Apache Iceberg: Snapshots and files as data

import tempfile
from pathlib import Path
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "c.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1, 2]})
    table = catalog.create_table("demo.t", schema=data.schema)
    for _ in range(3):
        table.append(data)
    files = table.inspect.files()
    print(table.inspect.snapshots().num_rows, files.num_rows, sum(files["record_count"].to_pylist()))

# Output: 3 3 6
