# Zones and Medallion Architecture: Python: bronze, silver and gold with Delta

import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    raw = [{"id": 1, "city": " Porto ", "total": "50"}, {"id": 1, "city": "Porto", "total": "50"}, {"id": 2, "city": "Lisbon", "total": "bad"}]
    write_deltalake(str(root / "bronze"), pa.Table.from_pylist(raw))
    good, quarantine = {}, []
    for row in DeltaTable(str(root / "bronze")).to_pyarrow_table(engine="datafusion").to_pylist():
        try:
            good[row["id"]] = {"id": row["id"], "city": row["city"].strip(), "total": float(row["total"])}
        except ValueError:
            quarantine.append(row)
    write_deltalake(str(root / "silver"), pa.Table.from_pylist(list(good.values())))
    silver = DeltaTable(str(root / "silver")).to_pyarrow_table(engine="datafusion")
    gold = {"orders": silver.num_rows, "revenue": sum(silver["total"].to_pylist())}
    print(gold, len(quarantine))

# Output: {'orders': 1, 'revenue': 50.0} 1
