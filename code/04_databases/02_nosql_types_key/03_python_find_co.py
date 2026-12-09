# NoSQL Types: Key-Value, Document, Column-Family, Graph: Python: find connections in a graph

graph = {"Ana": ["Rui"], "Rui": ["Eva"], "Eva": []}
queue, seen = ["Ana"], {"Ana"}
while queue:
    person = queue.pop(0)
    for friend in graph[person]:
        if friend not in seen:
            seen.add(friend)
            queue.append(friend)
print(sorted(seen - {"Ana"}))

# Output: ['Eva', 'Rui']
