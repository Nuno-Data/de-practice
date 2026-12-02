# Project Structure and Packaging: Keep the transformation pure

def transform(rows):
    return [{"id": row["id"], "city": row["city"].strip().title()} for row in rows]

source = [{"id": 1, "city": " porto "}]
print(transform(source), source)

# Output: Porto is cleaned in the result, while the source remains unchanged.
