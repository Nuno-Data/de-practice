# ACID, Snapshots and Time Travel: Python: detect a concurrent change (simulation)

class Table:
    version = 1

    def commit(self, expected):
        if expected != self.version:
            return "conflict"
        self.version += 1
        return "committed"

table = Table()
print(table.commit(1), table.commit(1))

# Output: committed conflict
