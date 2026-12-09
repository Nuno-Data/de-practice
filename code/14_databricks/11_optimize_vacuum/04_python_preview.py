# OPTIMIZE, VACUUM and Liquid Clustering: Python: preview vacuum

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    write_deltalake(folder, pa.table({"id": [2]}), mode="overwrite")
    print(len(DeltaTable(folder).vacuum(dry_run=True)))

# Output: 0 because the old file is within the default retention
