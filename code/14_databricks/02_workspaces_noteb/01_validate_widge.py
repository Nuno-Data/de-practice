# Workspaces, Notebooks and Git Folders: Validate widget strings early

from datetime import date

def parse(params):
    run_date = date.fromisoformat(params["run_date"])
    days = int(params.get("lookback_days", "3"))
    if not 0 <= days <= 30:
        raise ValueError("lookback_days must be 0 to 30")
    return run_date, days

print(parse({"run_date": "2026-01-10", "lookback_days": "5"}))
try:
    parse({"run_date": "2026-01-10", "lookback_days": "400"})
except ValueError as e:
    print(e)

# Output: (datetime.date(2026, 1, 10), 5), then the error message
