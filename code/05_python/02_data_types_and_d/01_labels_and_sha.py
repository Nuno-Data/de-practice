# Data Types and Data Structures: Labels and shared inner lists

grid = [[0] * 2] * 2
grid[0][0] = 9
print(grid)
safe = [[0] * 2 for _ in range(2)]
safe[0][0] = 9
print(safe)
print(round(2.5), round(3.5))

# Output: [[9, 0], [9, 0]], then [[9, 0], [0, 0]], then 2 4
