# Project 1: API to Warehouse Batch Pipeline: Python: paginated extraction with retries, tested against a fake API

import time

class FakeApi:
    def __init__(self, rows, page_size, fail_first=1):
        self.rows, self.page_size, self.fails = rows, page_size, fail_first
    def get(self, page):
        if self.fails:
            self.fails -= 1
            return 503, None
        start = (page - 1) * self.page_size
        chunk = self.rows[start:start + self.page_size]
        nxt = page + 1 if start + self.page_size < len(self.rows) else None
        return 200, {"data": chunk, "next_page": nxt}

def fetch_all(api, retries=3, backoff=0.0):
    page, out = 1, []
    while page:
        for attempt in range(retries):
            status, body = api.get(page)
            if status == 200:
                break
            if status in (429, 500, 502, 503) and attempt < retries - 1:
                time.sleep(backoff * 2 ** attempt)
                continue
            raise RuntimeError(f"page {page} failed with {status}")
        out.extend(body["data"])
        page = body["next_page"]
    return out

def test_reads_all_pages_after_a_transient_error():
    rows = [{"id": i} for i in range(25)]
    assert [r["id"] for r in fetch_all(FakeApi(rows, 10))] == list(range(25))

def test_gives_up_after_retries():
    api = FakeApi([{"id": 1}], 10, fail_first=5)
    try:
        fetch_all(api)
        assert False
    except RuntimeError as e:
        assert "503" in str(e)

# Result: 2 passed. Three pages of 10, 10 and 5 rows are read after one transient 503.
