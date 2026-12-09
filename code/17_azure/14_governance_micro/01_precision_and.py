# Governance: Microsoft Purview: Precision and recall of a classifier

truth = {"email": True, "phone": True, "order_no": False, "notes": True, "city": False}
found = {"email", "phone", "order_no"}
tp = sum(truth[c] for c in found)
print(round(tp / len(found), 2), round(tp / sum(truth.values()), 2))

# Output: 0.67 0.67. The order number is a false alarm and the notes were missed.
