# Open Table Formats Overview: Python: a Delta table is data plus a log

import tempfile
import pyarrow as pa
from deltalake import write_deltalake
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    root = Path(folder)
    print(len(list(root.glob("*.parquet"))), [path.name for path in (root / "_delta_log").glob("*.json")])

# Output: 1 data file and 00000000000000000000.json
