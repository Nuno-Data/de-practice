# Pub/Sub: Message ID or business ID?

deliveries = [("m1", "order-7"), ("m1", "order-7"), ("m2", "order-7")]
by_message = {m for m, _ in deliveries}
by_business = {b for _, b in deliveries}
print(len(deliveries), len(by_message), len(by_business))

# Output: 3 2 1. A publisher retry made m2, so only the business ID finds the single event.
