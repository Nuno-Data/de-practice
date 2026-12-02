# Data engineering practice

Personal study notes and runnable examples. The notes were drafted with AI assistance (Claude) and are being worked through and revised.

- `notes/`: one Markdown page per topic
- `code/`: SQL, Python, Scala and Spark code from those pages
- `lab/`: a small local DuckDB database to build, query and break
- `exercises/learn-data-eng/`: NumPy, pandas and ETL lessons with tests to solve (joined from the separate `learn-data-eng` repository)

## Set up (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

```powershell
python run_sql.py code/03_sql/03_joins.sql
python run_duckdb.py code/11_data_warehousing/06_loading_strategies.duck.sql
python code/05_python/12_pandas_essential/02_filter_derive_.py
python -m pytest code/05_python
python code/07_spark/08_joins_and_broadcast_joins.py
scala-cli run code/06_scala/05_collections/s01_transform_and_summarize.sc
```

The dbt projects in `code/13_dbt` have their own `requirements.txt` and a `RUN.md` each.
Plain `.sql` files run in SQLite and `.duck.sql` files run in DuckDB, so some syntax differs in other databases. Spark needs Java and Scala needs Scala CLI.
Code in the notes that needs a cloud account or another service is for reference and is not in `code/`.
