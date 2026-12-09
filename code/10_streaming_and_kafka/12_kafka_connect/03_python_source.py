# Kafka Connect: Python: source connector idea

rows = [{"id": 1, "city": "Porto"}, {"id": 2, "city": "Lisbon"}]
position, topic = 0, []
for row in rows:
    if row["id"] > position:
        topic.append((str(row["id"]), row))
        position = row["id"]
print(len(topic), position)

# Output: 2 2. Production must store progress durably and handle changes.
