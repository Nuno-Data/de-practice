# Apache Iceberg: Python: read an earlier snapshot

import tempfile
import pyarrow as pa
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "catalog.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1]})
    table = catalog.create_table("demo.events", schema=data.schema)
    table.append(data)
    first = table.current_snapshot().snapshot_id
    table.append(pa.table({"id": [2]}))
    print(table.scan(snapshot_id=first).to_arrow().num_rows, table.scan().to_arrow().num_rows)

# Output: 1 2
