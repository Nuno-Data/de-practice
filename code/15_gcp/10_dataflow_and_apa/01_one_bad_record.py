# Dataflow and Apache Beam: One bad record must not stop the bundle

def parse(x):
    return int(x)

def safe(bundle):
    good, bad = [], []
    for x in bundle:
        try:
            good.append(parse(x))
        except ValueError as e:
            bad.append((x, type(e).__name__))
    return good, bad

print(safe(["1", "x", "3"]))

# Output: ([1, 3], [('x', 'ValueError')])
