# Query Engines: Trino, Athena, Spark: Choose by numbers

def engine(gb, users, latency_s, hours):
    if hours >= 1:
        return "Spark"
    if gb < 100 and users == 1:
        return "DuckDB"
    return "Trino or warehouse" if users > 10 or latency_s <= 5 else "Athena or BigQuery"

print(engine(20, 1, 10, 0), engine(500, 50, 3, 0), engine(300, 3, 60, 0), engine(20000, 1, 9999, 4), sep=" | ")

# Output: DuckDB | Trino or warehouse | Athena or BigQuery | Spark
