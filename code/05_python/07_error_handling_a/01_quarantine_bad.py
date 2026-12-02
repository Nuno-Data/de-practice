# Error Handling and Logging: Quarantine bad rows

def parse(rows):
    good, bad = [], []
    for number, row in enumerate(rows, start=1):
        try:
            good.append({"id": int(row["id"])})
        except (KeyError, ValueError) as error:
            bad.append({"line": number, "reason": type(error).__name__})
    return good, bad

print(parse([{"id": "1"}, {"id": "x"}, {}]))

# Output: one good row, then ValueError on line 2 and KeyError on line 3
