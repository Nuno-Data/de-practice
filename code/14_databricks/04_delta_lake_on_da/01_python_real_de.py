# Delta Lake on Databricks: Python: real Delta merge

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1, 2], "status": ["new", "paid"]}))
    changes = pa.table({"id": [1, 3], "status": ["paid", "new"]})
    (
        DeltaTable(folder)
        .merge(changes, "t.id = s.id", source_alias="s", target_alias="t")
        .when_matched_update_all()
        .when_not_matched_insert_all()
        .execute()
    )
    rows = DeltaTable(folder).to_pyarrow_table(engine="datafusion").to_pylist()
    print(sorted((row["id"], row["status"]) for row in rows))

# Output: [(1, 'paid'), (2, 'paid'), (3, 'new')]
