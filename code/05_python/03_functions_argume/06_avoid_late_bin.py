# Functions, Arguments and Scope: Avoid late binding in a loop

late = [lambda: i for i in range(3)]
bound = [lambda i=i: i for i in range(3)]
print([f() for f in late], [f() for f in bound])

# Output: [2, 2, 2] [0, 1, 2]
