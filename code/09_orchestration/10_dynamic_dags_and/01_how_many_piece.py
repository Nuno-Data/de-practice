# Dynamic DAGs and Task Mapping: How many pieces?

import math

def seconds(files, batch, workers=20, start=10, each=2):
    tasks = math.ceil(files / batch)
    return math.ceil(tasks / workers) * (start + each * batch)

print({b: seconds(5000, b) for b in (1, 10, 50, 250)})

# Output: {1: 3000, 10: 750, 50: 550, 250: 510}. Beyond 50 the gain is small, while a failed piece becomes five times larger.
