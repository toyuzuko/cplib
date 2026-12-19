from heapq import heapreplace


def solve(inp: str) -> str:
    n, jobs, *duration = map(int, inp.split())
    queue = [(0, i) for i in range(n)]
    for _ in range(jobs):
        time, i = queue[0]
        heapreplace(queue, (time + duration[i], i))
    times = [0] * n
    for time, i in queue:
        times[i] = time
    return ' '.join(map(str, times)) + '\n'
