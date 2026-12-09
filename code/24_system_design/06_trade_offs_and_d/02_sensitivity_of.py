# Trade-offs and Decision Records: Sensitivity of a decision to its key assumption

for latency_needed_s in (5, 60, 300, 3600):
    choice = "streaming" if latency_needed_s < 60 else "micro-batch" if latency_needed_s <= 300 else "batch"
    print(latency_needed_s, choice)

# Output: 5 streaming / 60 micro-batch / 300 micro-batch / 3600 batch. Showing where the decision flips is more convincing than a single answer.
