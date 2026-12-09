# Event Time, Processing Time and Watermarks: Python: advance a bounded-lateness watermark

maximum, lateness, result = None, 5, []
for event_time in [10, 20, 18, 30, 19]:
    watermark = None if maximum is None else maximum - lateness
    result.append((event_time, "late" if watermark is not None and event_time < watermark else "accept"))
    maximum = event_time if maximum is None else max(maximum, event_time)
print(result)

# Output: only event 19 is late.
