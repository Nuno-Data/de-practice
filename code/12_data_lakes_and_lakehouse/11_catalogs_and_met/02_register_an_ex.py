# Catalogs and Metastores: Register an existing table again

import tempfile
from pathlib import Path
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    def new_catalog(name):
        return SqlCatalog(name, uri="sqlite:///" + (root / (name + ".db")).as_posix(), warehouse="file://" + root.as_posix())
    first = new_catalog("first")
    first.create_namespace("demo")
    data = pa.table({"id": [1, 2]})
    table = first.create_table("demo.t", schema=data.schema)
    table.append(data)
    second = new_catalog("second")
    second.create_namespace("demo")
    again = second.register_table("demo.t", table.metadata_location)
    print(again.scan().to_arrow().num_rows)

# Output: 2. Suitable for recovery, not for two writing catalogs.
