# Jobs and Workflows: Python: run parameters

def output_path(run_date, region):
    return f"sales/region={region}/date={run_date}"

print(output_path("2026-01-01", "north"))

# Output: sales/region=north/date=2026-01-01
