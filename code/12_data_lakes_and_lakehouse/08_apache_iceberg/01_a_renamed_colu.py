# Apache Iceberg: A renamed column keeps its data

import tempfile
from pathlib import Path
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.types import StringType

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    root = Path(folder)
    catalog = SqlCatalog("lab", uri="sqlite:///" + (root / "c.db").as_posix(), warehouse="file://" + root.as_posix())
    catalog.create_namespace("demo")
    data = pa.table({"id": [1], "city": ["Porto"]})
    table = catalog.create_table("demo.t", schema=data.schema)
    table.append(data)
    with table.update_schema() as u:
        u.rename_column("city", "town")
    with table.update_schema() as u:
        u.add_column("city", StringType())
    print(table.scan().to_arrow().to_pylist(), [(f.field_id, f.name) for f in table.schema().fields])

# Output: [{'id': 1, 'town': 'Porto', 'city': None}] [(1, 'id'), (2, 'town'), (3, 'city')]
