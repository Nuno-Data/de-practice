# Offsets and Rebalancing: Fencing an old owner

class Store:
    def __init__(self):
        self.generation, self.rows = 0, []
    def write(self, generation, row):
        if generation < self.generation:
            return "fenced"
        self.generation = generation
        self.rows.append(row)
        return "ok"

store = Store()
print(store.write(1, "a"), store.write(2, "b"), store.write(1, "c"), store.rows)

# Output: ok ok fenced ['a', 'b']
