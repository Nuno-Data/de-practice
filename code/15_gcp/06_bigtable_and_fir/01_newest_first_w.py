# Bigtable and Firestore: Newest first with a reversed time key

MAX = 10**10
rows = sorted(f"dev{d}#{MAX - t:010d}" for d in (1, 2) for t in (100, 200, 300))
prefix = [r for r in rows if r.startswith("dev1#")]
print([MAX - int(r.split("#")[1]) for r in prefix[:2]])

# Output: [300, 200]. The first two rows of the prefix are the newest readings.
