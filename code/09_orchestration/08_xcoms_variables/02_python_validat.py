# XComs, Variables and Parameters: Python: validate run parameters

from datetime import date

def validate(params):
    start, end = date.fromisoformat(params["start"]), date.fromisoformat(params["end"])
    if start >= end:
        raise ValueError("start must be before end")
    if (end - start).days > 31:
        raise ValueError("range is too large")
    return start, end

print(validate({"start": "2026-01-01", "end": "2026-02-01"}))
try:
    validate({"start": "2026-02-01", "end": "2026-01-01"})
except ValueError as error:
    print(error)

# Output: the two dates, then start must be before end
