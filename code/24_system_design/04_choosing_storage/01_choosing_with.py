# Choosing Storage and Compute: Choosing with a scoring function

def recommend(latency_ms, lookups_by_key, scan_heavy, needs_open_format):
    if lookups_by_key and latency_ms < 20:
        return "key-value store"
    if scan_heavy and latency_ms < 1000:
        return "real-time OLAP store"
    if scan_heavy:
        return "lakehouse" if needs_open_format else "cloud warehouse"
    return "relational database"

print(recommend(5, True, False, False), "|", recommend(500, False, True, False), "|", recommend(5000, False, True, True))

# Output: key-value store | real-time OLAP store | lakehouse. A simplified rule, but it mirrors the questions to ask.
