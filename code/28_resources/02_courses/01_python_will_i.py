# Courses: Python: will I finish before the deadline?

modules_total, modules_done = 6, 2
weeks_used, weeks_left = 2, 5
rate = modules_done / weeks_used
print(round((modules_total - modules_done) / rate, 1), (modules_total - modules_done) / rate <= weeks_left)

# Output: 4.0 True. At one module a week the course ends a week before the deadline.
