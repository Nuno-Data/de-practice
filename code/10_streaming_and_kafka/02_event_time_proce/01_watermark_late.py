# Event Time, Processing Time and Watermarks: Watermark, late events and a bad clock

def run(events, delay, future_limit=None):
    high, late, rejected = 0, 0, 0
    for arrived, happened in events:
        if future_limit is not None and happened > arrived + future_limit:
            rejected += 1
            continue
        if happened < high - delay:
            late += 1
        high = max(high, happened)
    return {"late": late, "rejected": rejected}

events = [(10, 10), (12, 11), (13, 9999), (14, 13), (15, 5), (16, 15)]
print(run(events, delay=5), run(events, delay=5, future_limit=2), run(events, delay=10, future_limit=2))

# Output: {'late': 3, 'rejected': 0} {'late': 1, 'rejected': 1} {'late': 0, 'rejected': 1}
