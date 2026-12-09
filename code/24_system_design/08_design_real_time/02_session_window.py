# Design: Real-Time Event Pipeline: Session windows

gap = 30 * 60
times = [0, 300, 1200, 4000, 4100, 9000]
sessions, start, last = [], times[0], times[0]
for t in times[1:]:
    if t - last > gap:
        sessions.append((start, last))
        start = t
    last = t
sessions.append((start, last))
print(len(sessions), sessions)

# Output: 3 [(0, 1200), (4000, 4100), (9000, 9000)]. A gap of more than 30 minutes of inactivity starts a new session.
