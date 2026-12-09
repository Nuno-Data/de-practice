# Working with APIs: Build a safe query string

from urllib.parse import urlencode

print(urlencode({"city": "Vila Real", "updated_after": "2026-01-01T00:00:00Z"}))

# Output: city=Vila+Real&updated_after=2026-01-01T00%3A00%3A00Z
