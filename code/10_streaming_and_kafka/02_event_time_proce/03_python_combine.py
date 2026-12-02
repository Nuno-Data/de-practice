# Event Time, Processing Time and Watermarks: Python: combine partition watermarks

watermarks = {"p0": 100, "p1": 70, "p2": 95}
idle = {"p1"}
print(min(watermarks.values()))
print(min(value for name, value in watermarks.items() if name not in idle))

# Output: 70, then 95 when idle p1 is excluded by policy
