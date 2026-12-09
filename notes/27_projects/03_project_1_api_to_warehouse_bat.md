# Project 1: API to Warehouse Batch Pipeline

## Goal

Build a daily batch pipeline that extracts data from a **paginated REST API**, stores the raw responses, loads them **idempotently** into a warehouse table, transforms them into a reporting table, and runs on a schedule with retries and alerts. This is the most common data engineering task, and the project gives you stories about pagination, rate limits, retries, incremental loads and reruns.

**Requirements**

- Daily run for the previous day, rerunnable for any past day (backfills)
- No duplicates after reruns; late updates of the last 3 days are picked up
- Raw JSON kept for 90 days for replay
- Failed runs alert, and a run takes under 10 minutes

## Architecture

| Step | What happens | Failure handling |
|---|---|---|
| Extract | Python client reads all pages for the run date | Retries with back-off on 429 and 5xx, timeout per request |
| Land raw | Write JSON lines to raw/source/date=YYYY-MM-DD/ | Overwrite the day's folder, so reruns are safe |
| Load | Upsert into a staging table by primary key | MERGE on the key; a rerun does not duplicate |
| Transform | Build a reporting table with SQL or dbt | Rebuild the affected days only |
| Check | Row counts, nulls in keys, freshness | Fail the run and alert on blocking checks |
| Orchestrate | Airflow DAG with one run per day | Retries, catchup for backfills, SLA alerts |

## Tech Stack

| Part | Local | AWS | GCP |
|---|---|---|---|
| Extract | Python requests or httpx | Lambda or Glue Python shell | Cloud Run jobs or Cloud Functions |
| Raw storage | Local folder | S3 | Cloud Storage |
| Warehouse | DuckDB or Postgres | Redshift or Athena on Iceberg | BigQuery |
| Transform | SQL or dbt | dbt on Redshift | dbt on BigQuery |
| Orchestration | Airflow in Docker | MWAA | Managed Airflow |
| Alerts | Email or Slack webhook | CloudWatch alarms, SNS | Cloud Monitoring alerts |

## Steps

1. Pick an API with pagination (public transport, weather, a public open data API) and read its limits.
1. Write the extractor with pagination and retries, and test it with a fake API.
1. Land raw responses per run date, then load with MERGE on the key.
1. Build the reporting table and data checks.
1. Wrap it in an Airflow DAG with retries, catchup and alerts.
1. Run a backfill of 30 days, rerun one day twice and prove there are no duplicates.

**Python: paginated extraction with retries, tested against a fake API**

```python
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
```

**Result:** 2 passed. Three pages of 10, 10 and 5 rows are read after one transient 503.

**SQL: idempotent load with MERGE**

```sql
CREATE TABLE stg_trips (trip_id INTEGER PRIMARY KEY, day DATE, minutes INTEGER, updated_at TIMESTAMP);
CREATE TABLE batch AS SELECT * FROM (VALUES (1, DATE '2026-12-01', 12, TIMESTAMP '2026-12-01 08:00'), (2, DATE '2026-12-01', 30, TIMESTAMP '2026-12-01 09:00')) AS t(trip_id, day, minutes, updated_at);
MERGE INTO stg_trips t USING batch s ON t.trip_id = s.trip_id WHEN MATCHED AND s.updated_at > t.updated_at THEN UPDATE SET minutes = s.minutes, updated_at = s.updated_at WHEN NOT MATCHED THEN INSERT VALUES (s.trip_id, s.day, s.minutes, s.updated_at);
MERGE INTO stg_trips t USING batch s ON t.trip_id = s.trip_id WHEN MATCHED AND s.updated_at > t.updated_at THEN UPDATE SET minutes = s.minutes, updated_at = s.updated_at WHEN NOT MATCHED THEN INSERT VALUES (s.trip_id, s.day, s.minutes, s.updated_at);
INSERT INTO batch VALUES (2, DATE '2026-12-01', 35, TIMESTAMP '2026-12-02 07:00');
MERGE INTO stg_trips t USING (SELECT * FROM batch QUALIFY row_number() OVER (PARTITION BY trip_id ORDER BY updated_at DESC) = 1) s ON t.trip_id = s.trip_id WHEN MATCHED AND s.updated_at > t.updated_at THEN UPDATE SET minutes = s.minutes, updated_at = s.updated_at WHEN NOT MATCHED THEN INSERT VALUES (s.trip_id, s.day, s.minutes, s.updated_at);
SELECT count(*), sum(minutes) FROM stg_trips;
```

**Result:** (2, 47). Running the same batch twice changes nothing, and the late correction for trip 2 (30 to 35 minutes) is applied. The batch is deduplicated first, because MERGE fails or behaves unpredictably when two source rows match one target row.

## Challenges and Lessons

- APIs change: validate the response schema and fail loudly on missing fields
- Rate limits: respect Retry-After headers and limit parallel requests
- Time zones: define the run date in UTC and document it
- Use the orchestrator's logical date, never now(), so backfills load the right day
- Keep raw data so a bug in the transform can be fixed by replaying, not by calling the API again

## Links

- API Ingestion
- Idempotency and Reprocessing
- Retries, Catchup and Backfills
