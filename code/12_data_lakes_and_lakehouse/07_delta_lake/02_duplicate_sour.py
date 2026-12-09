# Delta Lake: Duplicate source keys make MERGE fail

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1], "city": ["Porto"]}))
    source = pa.table({"id": [1, 1], "city": ["Faro", "Braga"]})
    try:
        DeltaTable(folder).merge(source, "t.id = s.id", source_alias="s", target_alias="t").when_matched_update_all().execute()
        print("merged", DeltaTable(folder).to_pyarrow_table(engine="datafusion").num_rows)
    except Exception as e:
        print("error")

# Output: error
