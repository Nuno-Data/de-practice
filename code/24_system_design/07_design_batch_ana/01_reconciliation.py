# Design: Batch Analytics Platform: Reconciliation before publishing

source = {"2026-12-03": (20145, 1_830_220.50)}
mart = {"2026-12-03": (20145, 1_830_220.50)}
ok = all(source[d] == mart.get(d) for d in source)
print("publish" if ok else "hold and alert")

# Output: publish. Counts and revenue match the source, so the swap goes ahead.
