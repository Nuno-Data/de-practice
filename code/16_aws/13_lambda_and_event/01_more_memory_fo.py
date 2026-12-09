# Lambda and EventBridge: More memory for equal cost

def gb_seconds(mb, seconds):
    return round(mb / 1024 * seconds, 2)

print(gb_seconds(512, 12), gb_seconds(1792, 3.4))

# Output: 6.0 5.95
