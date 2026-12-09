# Types of Data Tests: pytest: unit test for a transformation

def net(amount, discount_pct):
    return round(amount * (1 - discount_pct / 100), 2)

def test_net():
    assert net(100, 15) == 85.0
    assert net(19.99, 0) == 19.99

# Result: 1 passed
