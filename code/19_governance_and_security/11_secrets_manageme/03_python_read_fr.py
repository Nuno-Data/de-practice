# Secrets Management: Python: read from the environment, never hard-code

import os

os.environ["DB_PASSWORD"] = "example-only"
password = os.environ.get("DB_PASSWORD")
print("found" if password else "missing", "****")

# Output: found . The value itself is never printed.
