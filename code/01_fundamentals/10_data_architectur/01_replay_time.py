# Data Architecture Patterns: Lambda, Kappa, Data Mesh: Replay time

history_days, speedup = 730, 20
print(history_days / speedup, round(history_days / (speedup - 1), 1))

# Output: 36.5 days to read the history, and 38.4 including the new events that arrive meanwhile
