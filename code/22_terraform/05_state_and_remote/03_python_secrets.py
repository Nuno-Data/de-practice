# State and Remote Backends: Python: secrets end up in state

import json

state = {"resources": [{"type": "random_password", "instances": [{"attributes": {"result": "demo-Pa55-not-real"}}]}]}
text = json.dumps(state)
print("demo-Pa55-not-real" in text)

# Output: True. Generated passwords are stored in state in plain text, so restrict who can read it.
