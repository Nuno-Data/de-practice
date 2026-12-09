# Folder Layout and Partitioning: Python: Iceberg partition pruning

import tempfile
import pyarrow as pa
from pathlib import Path
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.transforms import IdentityTransform

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "catalog.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1, 2, 3], "region": ["north", "north", "south"]})
    table = catalog.create_table("demo.orders", schema=data.schema)
    with table.update_spec() as update:
        update.add_field("region", IdentityTransform(), "region")
    table.append(data)
    tasks = list(table.scan(row_filter="region = 'south'").plan_files())
    print(table.scan().to_arrow().num_rows, len(tasks))

# Output: 3 1. The filter plans only the south file. Month and day transforms need the optional pyiceberg-core package.
