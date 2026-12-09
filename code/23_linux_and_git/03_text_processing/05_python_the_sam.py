# Text Processing: grep, sed, awk: Python: the same group-by

import csv, io
from collections import defaultdict

data = "id,country,amount\n1,PT,10.5\n2,ES,20\n3,PT,4.5\n"
totals = defaultdict(float)
for row in csv.DictReader(io.StringIO(data)):
    totals[row["country"]] += float(row["amount"])
print(dict(sorted(totals.items())))

# Output: {'ES': 20.0, 'PT': 15.0}
