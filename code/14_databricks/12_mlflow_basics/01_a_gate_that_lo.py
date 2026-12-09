# MLflow Basics: A gate that looks at segments

champion = {"PT": 0.80, "ES": 0.78}
challenger = {"PT": 0.90, "ES": 0.60}
weights = {"PT": 900, "ES": 100}
def avg(m): return round(sum(m[k] * weights[k] for k in m) / sum(weights.values()), 3)
worse = [k for k in champion if challenger[k] < champion[k] - 0.02]
print(avg(champion), avg(challenger), worse)

# Output: 0.798 0.87 ['ES']. The average improves and the gate still stops promotion.
