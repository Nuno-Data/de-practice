# Operators, Hooks and Connections: Python: use a small client interface

class MemoryWarehouse:
    def __init__(self):
        self.queries = []

    def execute(self, query):
        self.queries.append(query)

def refresh(warehouse):
    warehouse.execute("CALL refresh_sales()")

warehouse = MemoryWarehouse()
refresh(warehouse)
print(warehouse.queries)

# Output: ['CALL refresh_sales()']
