# Cloud SQL, AlloyDB and Spanner: Python: choose a starting database

def choose(postgres, distributed):
    return "Spanner" if distributed else "AlloyDB or Cloud SQL" if postgres else "Cloud SQL"

print(choose(True, False), "|", choose(True, True))

# Output: AlloyDB or Cloud SQL | Spanner, as a starting discussion
