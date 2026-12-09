# Testing and Linting in CI: pytest: coverage of edge cases

import pytest

def safe_ratio(a, b):
    if b == 0:
        return None
    return a / b

@pytest.mark.parametrize("a, b, expected", [(6, 3, 2.0), (1, 0, None), (0, 5, 0.0)])
def test_safe_ratio(a, b, expected):
    assert safe_ratio(a, b) == expected

# Result: 3 passed
