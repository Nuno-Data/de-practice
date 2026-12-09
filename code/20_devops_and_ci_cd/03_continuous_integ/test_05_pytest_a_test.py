# Continuous Integration: pytest: a test CI runs on every pull request

def to_cents(amount: str) -> int:
    euros, _, cents = amount.partition(".")
    return int(euros) * 100 + int((cents + "00")[:2])

def test_to_cents():
    assert to_cents("12.5") == 1250
    assert to_cents("3") == 300

# Result: 1 passed
