# Testing with pytest: Test several cases

import pytest

def normalize(value):
    return value.strip().lower()

@pytest.mark.parametrize("raw, expected", [(" Porto ", "porto"), ("LISBON", "lisbon")])
def test_normalize(raw, expected):
    assert normalize(raw) == expected

# Result: 2 passed
