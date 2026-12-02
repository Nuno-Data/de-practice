# BigQuery Optimization and Cost: Python: estimate on-demand cost from the checked example rate

processed_tib, free_tib, rate = 3, 1, 6.25
print(max(0, processed_tib - free_tib) * rate)

# Output: 12.5 in USD, before other charges and assuming the checked rate applies
