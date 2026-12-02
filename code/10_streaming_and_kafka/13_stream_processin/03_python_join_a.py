# Stream Processing: Kafka Streams, Flink, Spark: Python: join a stream to reference data

customers = {7: "Ana"}
orders = [{"id": 1, "customer_id": 7}, {"id": 2, "customer_id": 99}]
print([{**order, "name": customers.get(order["customer_id"], "Unknown")} for order in orders])

# Output: Ana for order 1, and Unknown for order 2
