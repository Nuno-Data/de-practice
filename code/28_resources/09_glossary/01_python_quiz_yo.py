# Glossary: Python: quiz yourself with spaced repetition

from datetime import date, timedelta

intervals = [1, 3, 7, 14, 30]
cards = {"grain": 2, "watermark": 0, "idempotency": 4, "skew": 1}
today = date(2026, 12, 5)
due = {term: str(today + timedelta(days=intervals[level])) for term, level in cards.items()}
print(sorted(due.items(), key=lambda kv: kv[1])[:2])

# Output: [('watermark', '2026-12-06'), ('skew', '2026-12-08')]. Terms you know well come back rarely; new terms come back tomorrow.
