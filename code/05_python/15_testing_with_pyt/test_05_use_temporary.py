# Testing with pytest: Use temporary files and approximate numbers

import json
import pytest

def test_file(tmp_path):
    path = tmp_path / "result.json"
    path.write_text(json.dumps({"rate": 0.1 + 0.2}), encoding="utf-8")
    assert json.loads(path.read_text(encoding="utf-8"))["rate"] == pytest.approx(0.3)

# Result: 1 passed
