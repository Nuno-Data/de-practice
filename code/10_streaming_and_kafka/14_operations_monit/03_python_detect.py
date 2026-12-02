# Operations, Monitoring and Consumer Lag: Python: detect growing lag

samples = [100, 150, 210, 300]
growing = all(after > before for before, after in zip(samples, samples[1:]))
print(growing, samples[-1] - samples[0])

# Output: True 200
