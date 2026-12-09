# Python Coding Questions: Strong answer: Stream it: read line by line or in chunks, keep only aggregates in memory, and never load the whole file. For heavy work use DuckDB or Polars, which stream and use all cores.

import csv, io
from collections import defaultdict

data = io.StringIO("country,amount\nDE,10\nFR,5\nDE,7\nFR,bad\n")
totals, bad = defaultdict(float), 0
for row in csv.DictReader(data):
    try:
        totals[row["country"]] += float(row["amount"])
    except ValueError:
        bad += 1
print(dict(totals), bad)

# Output: {'DE': 17.0, 'FR': 5.0} 1. Memory stays constant whatever the file size, and bad rows are counted instead of crashing the job.
