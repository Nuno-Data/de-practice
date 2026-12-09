# Structured Streaming: A watermark in miniature

delay, max_seen, open_windows, final = 10, 0, {}, []
for t in [3, 12, 7, 24, 5, 40]:
    window = t // 10 * 10
    watermark = max_seen - delay
    if window + 10 > watermark:
        open_windows[window] = open_windows.get(window, 0) + 1
    max_seen = max(max_seen, t)
    for w in sorted(open_windows):
        if w + 10 <= max_seen - delay:
            final.append((w, open_windows.pop(w)))
print(final, open_windows)

# Output: [(0, 2), (10, 1), (20, 1)] {40: 1}. Event 5 arrived after window 0 was finalized and was dropped.
