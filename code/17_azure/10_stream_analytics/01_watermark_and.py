# Stream Analytics: Watermark and late events

tolerance, watermark, out = 2, 0, []
for event, arrival in [(1, 1), (5, 5), (4, 6), (2, 7)]:
    watermark = max(watermark, event - tolerance)
    out.append((event, "late" if event < watermark else "ok"))
print(out)

# Output: [(1, 'ok'), (5, 'ok'), (4, 'ok'), (2, 'late')]. Simplified watermark.
