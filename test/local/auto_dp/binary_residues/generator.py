import random

from config import Q_MAX, R_MAX, SMALL_WIDTH


def generate_testcase() -> str:
    queries = ['0 0 0', '0 0 1', '3 3 2', '5 5 2']
    for _ in range(random.randint(1, 12)):
        # Include high bits while keeping the reference interval short.
        center = random.choice((0, 1 << random.randrange(60), R_MAX, random.randrange(R_MAX)))
        left = max(0, center - random.randint(0, SMALL_WIDTH))
        right = min(R_MAX, left + random.randint(0, SMALL_WIDTH))
        queries.append(f'{left} {right} {random.randrange(3)}')
    return f'{len(queries)}\n' + '\n'.join(queries) + '\n'


def generate_max_testcase() -> str:
    queries: list[str] = []
    intervals = (Q_MAX + 2) // 3
    for i in range(Q_MAX):
        # Vary both endpoints and query all three residues on each interval.
        j, k = divmod(i, 3)
        left = j * R_MAX // (2 * intervals)
        right = R_MAX - left
        queries.append(f'{left} {right} {k}')
    return f'{Q_MAX}\n' + '\n'.join(queries) + '\n'
