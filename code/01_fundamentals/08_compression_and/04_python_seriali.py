# Compression and Serialization: Python: serialize a date safely as JSON

import json
from datetime import date

text = json.dumps({"order_id": 1, "order_date": date(2026, 1, 1).isoformat()})
restored = json.loads(text)
print(date.fromisoformat(restored["order_date"]).year)

# Output: 2026
