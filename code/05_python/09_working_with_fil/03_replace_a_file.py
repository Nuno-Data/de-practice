# Working with Files: CSV, JSON, Parquet: Replace a file atomically

import os, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    target = Path(folder) / "result.txt"
    temporary = target.with_suffix(".tmp")
    temporary.write_text("complete", encoding="utf-8")
    os.replace(temporary, target)
    print(target.read_text(encoding="utf-8"))

# Output: complete. Keep both paths on the same file system.
