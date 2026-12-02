# CAP Theorem and Consistency Models: Python: stale replica read

primary = {"city": "Lisbon", "version": 2}
replica = {"city": "Porto", "version": 1}
required_version = 2
source = replica if replica["version"] >= required_version else primary
print(source["city"])

# Output: Lisbon. The client avoids a replica older than its own write.
