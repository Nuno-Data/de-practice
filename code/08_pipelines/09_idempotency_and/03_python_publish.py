# Idempotency and Reprocessing: Python: publish a complete version

import json, os, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    (root / "version-2").mkdir()
    (root / "version-2" / "data.json").write_text("[1,2]", encoding="utf-8")
    temporary = root / "current.tmp"
    temporary.write_text(json.dumps({"version": "version-2"}), encoding="utf-8")
    os.replace(temporary, root / "current.json")
    print(json.loads((root / "current.json").read_text(encoding="utf-8"))["version"])

# Output: version-2
