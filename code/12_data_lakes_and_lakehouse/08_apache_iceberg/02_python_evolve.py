# Apache Iceberg: Python: evolve a schema

import tempfile
import pyarrow as pa
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.types import StringType

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "catalog.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    table = catalog.create_table("demo.customers", schema=pa.schema([("id", pa.int64())]))
    table.append(pa.table({"id": [1]}))
    with table.update_schema() as update:
        update.add_column("city", StringType())
    table.append(pa.table({"id": [2], "city": ["Porto"]}))
    print(sorted(table.scan().to_arrow().to_pylist(), key=lambda row: row["id"]))

# Output: customer 1 has a null city, and customer 2 has Porto.
