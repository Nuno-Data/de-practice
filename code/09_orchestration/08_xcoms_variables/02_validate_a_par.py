# XComs, Variables and Parameters: Validate a parameter before use

from datetime import date

REGIONS = {"north": "sales_north", "south": "sales_south"}

def resolve(params):
    start, end = (date.fromisoformat(params[k]) for k in ("start", "end"))
    if not 0 < (end - start).days <= 31:
        raise ValueError("range must be 1 to 31 days")
    if params["region"] not in REGIONS:
        raise ValueError("unknown region")
    return REGIONS[params["region"]], (start, end)

print(resolve({"start": "2026-01-01", "end": "2026-01-08", "region": "north"})[0])
for bad in ({"start": "2026-01-01", "end": "2027-01-01", "region": "north"}, {"start": "2026-01-01", "end": "2026-01-02", "region": "x; DROP"}):
    try:
        resolve(bad)
    except ValueError as error:
        print(error)

# Output: sales_north, then range must be 1 to 31 days, then unknown region
