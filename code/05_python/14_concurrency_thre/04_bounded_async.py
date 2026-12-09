# Concurrency: Threads, Processes, Async: Bounded async work

import asyncio

async def fetch(number, limit):
    async with limit:
        await asyncio.sleep(0.01)
        return number * 10

async def main():
    limit = asyncio.Semaphore(2)
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(fetch(n, limit)) for n in range(4)]
    print([task.result() for task in tasks])

asyncio.run(main())

# Output: [0, 10, 20, 30]
