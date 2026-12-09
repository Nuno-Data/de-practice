# Windowing: Tumbling, Sliding, Session: Python: session windows

sessions = []
for event in [0, 5, 12, 40, 45]:
    if not sessions or event - sessions[-1][-1] > 10:
        sessions.append([])
    sessions[-1].append(event)
print(sessions)

# Output: [[0, 5, 12], [40, 45]]
