# Open Table Formats Overview: Python: an Iceberg table points to snapshots

import tempfile
import pyarrow as pa
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "catalog.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1, 2]})
    table = catalog.create_table("demo.orders", schema=data.schema)
    table.append(data)
    table.append(data)
    print(len(table.metadata.snapshots), table.scan().to_arrow().num_rows)

# Output: 2 4
