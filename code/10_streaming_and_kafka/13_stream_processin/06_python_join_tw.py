# Stream Processing: Kafka Streams, Flink, Spark: Python: join two event streams within time

orders = [(1, 10), (2, 20)]
payments = [(1, 14), (2, 40)]
print([(order, time, paid) for order, time in orders for payment, paid in payments if order == payment and abs(time - paid) <= 10])

# Output: [(1, 10, 14)]
