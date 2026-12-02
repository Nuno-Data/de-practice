# Producers: Python: create a useful event

import json
from datetime import datetime, timezone
from uuid import uuid4

event = {
    "event_id": str(uuid4()),
    "event_type": "order_created",
    "event_time": datetime.now(timezone.utc).isoformat(),
    "version": 1,
    "data": {"order_id": 10, "total": 50},
}
print(json.loads(json.dumps(event))["data"]["order_id"])

# Output: 10
