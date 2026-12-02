# Anatomy of a Data Pipeline: Python: separate the parts

def extract():
    return [{"id": 1, "total": "20"}, {"id": 2, "total": "bad"}]

def transform(rows):
    good, rejected = [], []
    for row in rows:
        try:
            good.append({"id": row["id"], "total": int(row["total"])})
        except ValueError:
            rejected.append(row)
    return good, rejected

def load(rows, target):
    target.update({row["id"]: row for row in rows})

target = {}
good, rejected = transform(extract())
load(good, target)
print(target, len(rejected))

# Output: {1: {'id': 1, 'total': 20}} 1
