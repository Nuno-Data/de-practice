# Working with Files: CSV, JSON, Parquet: Stream compressed JSON Lines

import gzip, json, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "events.jsonl.gz"
    with gzip.open(path, "wt", encoding="utf-8") as file:
        for number in range(3):
            file.write(json.dumps({"id": number}) + "\n")
    with gzip.open(path, "rt", encoding="utf-8") as file:
        print(sum(json.loads(line)["id"] for line in file))

# Output: 3
