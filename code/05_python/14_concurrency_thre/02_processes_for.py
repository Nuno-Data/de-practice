# Concurrency: Threads, Processes, Async: Processes for CPU work

from concurrent.futures import ProcessPoolExecutor

def square(number):
    return number * number

if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=2) as pool:
        print(list(pool.map(square, [2, 3, 4])))

# Output: [4, 9, 16]
