# Retention and Log Compaction: Python: check replay coverage

retention_hours, outage_hours, replay_hours = 72, 24, 12
print(retention_hours > outage_hours + replay_hours)

# Output: True with the example assumptions. Include a safety margin.
