# learn-data-eng

A hands-on path through Python, NumPy, pandas and a first data pipeline.

## Setup (already done)

```powershell
uv sync          # creates .venv and installs everything from uv.lock
```

`uv` manages Python, the virtual environment and dependencies. `uv run <cmd>` runs a command inside the project's environment.

## The path

| Step | Read / run | Then practice |
|---|---|---|
| 1. NumPy | `uv run python lessons/01_numpy.py` | `src/learn_data_eng/exercises_numpy.py` |
| 2. pandas | `uv run python lessons/02_pandas.py` | `src/learn_data_eng/exercises_pandas.py` |
| 3. ETL pipeline | `uv run python lessons/03_pipeline.py` | Extend it (ideas below) |

Check exercises with tests:

```powershell
uv run pytest -v                      # everything
uv run pytest tests/test_numpy.py -v  # one file
```

Red = not done yet. Green = solved. Get them all green.

## Pipeline extension ideas
1. Add more cities, or a `wind_speed_10m` column (see the Open-Meteo docs).
2. Add a data quality check: fail loudly if any `temp_c` is above 60 or below -60.
3. Save the daily table to Parquet too (`uv add pyarrow`, then `daily.to_parquet(...)`).
4. Write a test for `transform()` using a small fake DataFrame, so no API call is needed.
5. Query the database interactively: `uv run python -c "import duckdb; print(duckdb.sql(\"SELECT * FROM 'data/weather.duckdb'.daily_weather LIMIT 5\"))"`

## Git workflow cheat-sheet

```powershell
git status                       # what changed?
git add <file>                   # stage a file (or `git add .` for everything)
git commit -m "Solve numpy ex"   # save a snapshot
git push                         # upload to GitHub

git switch -c pipeline-wind      # start a new branch for a feature
# ...work, add, commit...
git push -u origin pipeline-wind
gh pr create --fill              # open a pull request
gh pr merge --squash             # merge it
git switch main; git pull        # back to main, up to date
```
