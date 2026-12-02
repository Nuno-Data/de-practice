# Writing Airflow DAGs: Python: test the business rule separately

def clean(rows):
    return [{"id": row["id"], "city": row["city"].strip().title()} for row in rows if row.get("city")]

print(clean([{"id": 1, "city": " porto "}, {"id": 2, "city": None}]))

# Output: [{'id': 1, 'city': 'Porto'}]
