# Finding Bottlenecks: Python: find the step that dominates

steps = {"extract": 310, "parse": 95, "join": 1240, "aggregate": 180, "write": 420}
total = sum(steps.values())
top = max(steps, key=steps.get)
print(total, top, round(100 * steps[top] / total))

# Output: 2245 join 55. The join takes 55 percent of the time, so it is the first target.
