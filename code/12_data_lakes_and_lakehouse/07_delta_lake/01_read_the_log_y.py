# Delta Lake: Read the log yourself

import json, tempfile
from pathlib import Path
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1, 2]}))
    DeltaTable(folder).delete("id = 1")
    for file in sorted(Path(folder, "_delta_log").glob("*.json")):
        actions = [next(iter(json.loads(line))) for line in file.read_text().splitlines()]
        print(file.stem[-2:], actions.count("add"), actions.count("remove"))

# Output: 00 1 0, then 01 1 1. The delete removed one file and added its rewritten version.
