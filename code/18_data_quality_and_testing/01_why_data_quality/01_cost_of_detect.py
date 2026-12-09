# Why Data Quality Matters: Cost of detection time

errors_per_day, cost_per_error_hour = 3, 40
for hours_to_detect in (1, 8, 48):
    print(hours_to_detect, errors_per_day * cost_per_error_hour * hours_to_detect)

# Output: 1 120, 8 960, 48 5760. Invented costs: earlier detection pays directly.
