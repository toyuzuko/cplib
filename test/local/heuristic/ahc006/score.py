"""Validate the last output and score the printed coordinates independently."""


def validate_and_score(case: str, solution: str) -> int:
    orders = [tuple(map(int, line.split())) for line in case.splitlines()]
    values = list(map(int, solution.split()))
    pos = 0
    while True:
        if pos == len(values):
            raise ValueError('missing output')
        m = values[pos]
        if m < 0 or pos + m + 1 >= len(values):
            raise ValueError('invalid order count')
        selected = values[pos + 1:pos + 1 + m]
        pos += m + 1
        n = values[pos]
        pos += 1
        if n < 0 or pos + 2 * n > len(values):
            raise ValueError('invalid route length')
        path = list(zip(values[pos:pos + 2 * n:2], values[pos + 1:pos + 2 * n:2]))
        pos += 2 * n
        if pos == len(values):
            break

    if len(selected) != 50 or len(set(selected)) != 50 or not all(1 <= i <= 1000 for i in selected):
        raise ValueError('expected 50 distinct orders')
    if not path or path[0] != (400, 400) or path[-1] != (400, 400):
        raise ValueError('route must start and end at the office')
    first: dict[tuple[int, int], int] = {}
    last: dict[tuple[int, int], int] = {}
    for i, point in enumerate(path):
        x, y = point
        if not (0 <= x <= 800 and 0 <= y <= 800):
            raise ValueError('point outside service area')
        first.setdefault(point, i)
        last[point] = i
    for order in selected:
        a, b, c, d = orders[order - 1]
        if first.get((a, b), len(path)) >= last.get((c, d), -1):
            raise ValueError(f'unfinished order {order}')
    cost = sum(abs(a - c) + abs(b - d) for (a, b), (c, d) in zip(path, path[1:]))
    return int(100_000_000 / (1000 + cost) + 0.5)
