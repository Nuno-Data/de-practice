# Azure Overview: Subscriptions, Resource Groups, Billing: Cost of a pool that nobody stops

price_hour, used_hours, days = 12, 9, 22
always_on = price_hour * 24 * 30
scheduled = price_hour * used_hours * days
print(always_on, scheduled, round((1 - scheduled / always_on) * 100))

# Output: 8640 2376 72. Illustrative price: 72 percent less by pausing outside working hours.
