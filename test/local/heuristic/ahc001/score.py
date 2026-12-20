"""Check the submitted text and independently rescore the full placement."""


def validate_and_score(case: str, solution: str) -> int:
    n, *requests = case.splitlines()
    lines = solution.strip().splitlines()
    if len(lines) != int(n):
        raise ValueError('expected one rectangle per ad')
    rects: list[tuple[int, int, int, int]] = []
    total = 0.0
    for i, line in enumerate(lines):
        left, top, right, bottom = map(int, line.split())
        if not (0 <= left < right <= 10000 and 0 <= top < bottom <= 10000):
            raise ValueError(f'invalid bounds for ad {i}')
        for j, (a, b, c, d) in enumerate(rects):
            if max(a, left) < min(c, right) and max(b, top) < min(d, bottom):
                raise ValueError(f'ads {j} and {i} overlap')
        rects.append((left, top, right, bottom))
        x, y, target = map(int, requests[i].split())
        if left <= x < right and top <= y < bottom:
            area = (right - left) * (bottom - top)
            ratio = area / target if area < target else target / area
            total += 1.0 - (1.0 - ratio) * (1.0 - ratio)
    return int(1_000_000_000 * total / int(n) + 0.5)
