# Project Retrospectives: Python: retro numbers into a STAR result sentence

before = {"runtime_min": 42, "duplicates": 1800, "failures_per_month": 6}
after = {"runtime_min": 6, "duplicates": 0, "failures_per_month": 1}
parts = [f"{k.replace('_', ' ')} {before[k]} to {after[k]}" for k in before]
print("Result: " + ", ".join(parts) + ".")

# Output: Result: runtime min 42 to 6, duplicates 1800 to 0, failures per month 6 to 1. Numbers like these make the Result part of a STAR answer convincing.
