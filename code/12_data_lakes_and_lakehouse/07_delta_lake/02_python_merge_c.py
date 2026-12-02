# Delta Lake: Python: merge changes

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1, 2], "city": ["Porto", "Faro"]}))
    changes = pa.table({"id": [2, 3], "city": ["Braga", "Lisbon"]})
    table = DeltaTable(folder)
    (
        table.merge(changes, predicate="t.id = s.id", source_alias="s", target_alias="t")
        .when_matched_update_all()
        .when_not_matched_insert_all()
        .execute()
    )
    rows = DeltaTable(folder).to_pyarrow_table(engine="datafusion").to_pylist()
    print(sorted((row["id"], row["city"]) for row in rows))

# Output: [(1, 'Porto'), (2, 'Braga'), (3, 'Lisbon')]
