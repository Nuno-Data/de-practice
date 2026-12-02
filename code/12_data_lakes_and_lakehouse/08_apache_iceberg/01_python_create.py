# Apache Iceberg: Python: create, append and filter

import tempfile
import pyarrow as pa
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.expressions import GreaterThan

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "catalog.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1, 2], "total": [20, 80]})
    table = catalog.create_table("demo.orders", schema=data.schema)
    table.append(data)
    print(table.scan(row_filter=GreaterThan("total", 50)).to_arrow().to_pylist())

# Output: [{'id': 2, 'total': 80}]
