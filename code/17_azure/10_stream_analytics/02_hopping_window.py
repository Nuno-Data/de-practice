# Stream Analytics: Hopping windows count an event more than once

size, hop, event = 10, 5, 12
starts = [s for s in range(0, 30, hop) if s <= event < s + size]
print(starts)

# Output: [5, 10]. Adding up hopping windows would count it twice.
