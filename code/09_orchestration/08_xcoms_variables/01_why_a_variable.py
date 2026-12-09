# XComs, Variables and Parameters: Why a Variable breaks a rerun

variables = {"process_date": "2026-01-05"}

def bad():
    return f"reads {variables['process_date']}"

def good(run):
    return f"reads {run['interval_start']}"

rerun = {"interval_start": "2026-01-01"}
print(bad(), "|", good(rerun))

# Output: reads 2026-01-05 | reads 2026-01-01. A rerun of 1 January with the Variable reads the wrong day.
