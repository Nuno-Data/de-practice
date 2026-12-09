# Loading Strategies: Protect a full load

def may_publish(old, new, max_drop=0.10):
    return new > 0 and (old == 0 or new >= old * (1 - max_drop))

print(may_publish(1000, 980), may_publish(1000, 0), may_publish(1000, 600), may_publish(0, 50))

# Output: True False False True
