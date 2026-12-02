# Working with Files: CSV, JSON, Parquet: Check file integrity

import hashlib, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "data.bin"
    path.write_bytes(b"abc")
    with path.open("rb") as file:
        print(hashlib.file_digest(file, "sha256").hexdigest()[:8])

# Output: ba7816bf
