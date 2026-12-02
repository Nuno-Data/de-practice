# The Small Files Problem and Compaction: Python: combine Parquet files

import tempfile
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    source = root / "source"
    source.mkdir()
    for number in range(4):
        pq.write_table(pa.table({"id": [number]}), source / f"{number}.parquet")
    combined = ds.dataset(source, format="parquet").to_table()
    pq.write_table(combined, root / "compacted.parquet")
    print(len(list(source.iterdir())), pq.read_metadata(root / "compacted.parquet").num_rows)

# Output: 4 4. Plain files also need safe publication.
