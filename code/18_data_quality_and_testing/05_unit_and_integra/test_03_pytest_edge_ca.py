# Unit and Integration Testing for Pipelines: pytest: edge cases with parametrize

import pytest

def clean_email(value):
    if value is None:
        return None
    value = value.strip().lower()
    return value if "@" in value else None

@pytest.mark.parametrize("raw, expected", [(" Ana@Example.com ", "ana@example.com"), ("bad", None), (None, None)])
def test_clean_email(raw, expected):
    assert clean_email(raw) == expected

# Result: 3 passed
