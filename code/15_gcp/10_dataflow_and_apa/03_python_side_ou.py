# Dataflow and Apache Beam: Python: side output for bad records

good, bad = [], []
for value in ["1", "x", "3"]:
    try:
        good.append(int(value))
    except ValueError:
        bad.append(value)
print(good, bad)

# Output: [1, 3] ['x']
