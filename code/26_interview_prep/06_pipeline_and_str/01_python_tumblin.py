# Pipeline and Streaming Questions: Python: tumbling windows by event time with a watermark

events = [("10:00:05", 1), ("10:00:40", 1), ("10:01:10", 1), ("10:00:50", 1), ("10:03:30", 1), ("10:00:20", 1)]
def sec(t):
    h, m, s = map(int, t.split(":"))
    return h * 3600 + m * 60 + s
windows, max_seen, late, delay = {}, 0, [], 90
for t, v in events:
    ts = sec(t)
    max_seen = max(max_seen, ts)
    w = ts // 60 * 60
    if w + 60 <= max_seen - delay:
        late.append(t)
        continue
    windows[w] = windows.get(w, 0) + v
print({f"{w // 3600}:{w % 3600 // 60:02d}": n for w, n in sorted(windows.items())}, late)

# Output: {'10:00': 3, '10:01': 1, '10:03': 1} ['10:00:20']. The 10:00:50 event arrived late but within the 90-second watermark and was counted; 10:00:20 arrived after the watermark passed the window end and was dropped.
