# Stream Processing: Kafka Streams, Flink, Spark: State of a stream join

def join_state_gb(rate, seconds, size):
    return round(2 * rate * seconds * size / 1e9, 1)

print(join_state_gb(2000, 1800, 500), join_state_gb(2000, 86_400, 500))

# Output: 3.6 172.8
