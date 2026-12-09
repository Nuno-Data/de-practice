# Secrets Management: Python: secret age check

from datetime import date

secrets = {"db_reader": date(2026, 1, 10), "api_token": date(2026, 10, 1)}
print([n for n, created in secrets.items() if (date(2026, 12, 4) - created).days > 90])

# Output: ['db_reader']
