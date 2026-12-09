# Data Classification: Precision and recall of a scanner

truth = {"email", "phone", "notes", "iban"}
flagged = {"email", "phone", "order_ref"}
tp = len(truth & flagged)
print(round(tp / len(flagged), 2), round(tp / len(truth), 2), sorted(truth - flagged))

# Output: 0.67 0.5 ['iban', 'notes']. Recall is low: two sensitive columns were missed.
