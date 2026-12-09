# Delta Lake: Python: reject a wrong schema

import tempfile
import pyarrow as pa
from deltalake import write_deltalake

with tempfile.TemporaryDirectory() as folder:
    write_deltalake(folder, pa.table({"id": [1]}))
    try:
        write_deltalake(folder, pa.table({"other": ["x"]}), mode="append")
    except Exception:
        print("rejected")

# Output: rejected
