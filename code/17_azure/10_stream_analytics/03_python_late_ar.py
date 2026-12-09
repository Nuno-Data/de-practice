# Stream Analytics: Python: late arrival policy (simulation)

tolerance = 5
events = [(10, 11), (10, 14), (10, 18)]

def adjust(event_minute, arrival_minute):
    return event_minute if arrival_minute - event_minute <= tolerance else arrival_minute - tolerance

print([adjust(*e) for e in events])

# Output: [10, 10, 13]. The last event is too late, so its time is moved.
