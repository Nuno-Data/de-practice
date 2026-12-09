# Portfolio and README Checklist: Python: check a README for the required sections

readme = """# Trips pipeline
Daily pipeline from a transit API to DuckDB.
## Architecture
## How to run
## Tests
## Results
"""
required = ["Architecture", "How to run", "Tests", "Results", "Decisions", "Lessons"]
headings = {line.lstrip("#").strip() for line in readme.splitlines() if line.startswith("## ")}
print([s for s in required if s not in headings])

# Output: ['Decisions', 'Lessons']. The two sections that most portfolios forget, and that interviewers ask about.
