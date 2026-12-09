# Dataflow and Apache Beam: Combine moves less than group

workers = [["a"] * 1000 + ["b"] * 10, ["a"] * 2000]
grouped = sum(len(w) for w in workers)
combined = sum(len(set(w)) for w in workers)
print(grouped, combined)

# Output: 3010 3. Elements shuffled by grouping first, and partial counts shuffled by combining first.
