# Choosing Storage and Compute: Python: choose by access pattern

def pick(pattern):
    table = {"scan_aggregate": "columnar warehouse or lakehouse", "point_lookup": "key-value store", "transactions": "relational database", "replay_stream": "event log", "text_search": "search engine"}
    return table[pattern]

print(pick("point_lookup"), "|", pick("scan_aggregate"))

# Output: key-value store | columnar warehouse or lakehouse
