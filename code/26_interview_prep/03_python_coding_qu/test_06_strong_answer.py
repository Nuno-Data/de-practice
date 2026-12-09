# Python Coding Questions: Strong answer: Retry only transient errors, cap the attempts, add jitter in production, and log each failure.

import pytest

class Transient(Exception):
    pass

def with_retry(fn, attempts=4, base=0.0):
    import time
    for i in range(attempts):
        try:
            return fn()
        except Transient:
            if i == attempts - 1:
                raise
            time.sleep(base * 2 ** i)

def test_succeeds_after_two_failures():
    calls = {"n": 0}
    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise Transient()
        return "ok"
    assert with_retry(flaky) == "ok" and calls["n"] == 3

def test_gives_up():
    def always():
        raise Transient()
    with pytest.raises(Transient):
        with_retry(always, attempts=2)

# Result: 2 passed. Mentioning tests unprompted is a strong signal.
