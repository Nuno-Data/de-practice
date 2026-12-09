# Entra ID and Managed Identities: Python: is a cached token still usable

from datetime import datetime, timedelta

now = datetime(2026, 12, 1, 12, 0)
expires = datetime(2026, 12, 1, 12, 4)
print("refresh" if expires - now < timedelta(minutes=5) else "use")

# Output: refresh
