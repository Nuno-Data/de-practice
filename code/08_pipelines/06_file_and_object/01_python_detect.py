# File and Object Storage Ingestion: Python: detect changed content

import hashlib, tempfile
from pathlib import Path

def checksum(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "orders.csv"
    path.write_text("id,total\n1,20\n", encoding="utf-8")
    first = checksum(path)
    path.write_text("id,total\n1,30\n", encoding="utf-8")
    print(first != checksum(path))

# Output: True
