# Redshift Optimization and Cost: A keep-alive query costs all day

rpu, price = 8, 0.36
full_day = rpu * price * 24
real_use_hours = 2
print(round(full_day, 2), round(rpu * price * real_use_hours, 2))

# Output: 69.12 5.76. Illustrative daily cost with a check every minute, and with two hours of real use.
