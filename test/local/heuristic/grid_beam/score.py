"""Validate the path and rescore using a separate set of visited cells."""

from scenario import Case


def validate_and_score(case: Case, solution: tuple[list[int], float]) -> int:
    path, expected = solution
    seen = {case.start}
    row, col = divmod(case.start, case.side)
    total = 0
    for target in path:
        r, c = divmod(target, case.side)
        if not 0 <= r < case.side or abs(r - row) + abs(c - col) != 1:
            raise ValueError('illegal step')
        if target not in seen:
            total += case.rewards[target]
            seen.add(target)
        row, col = r, c
    if total != expected:
        raise ValueError('score disagrees with the reconstructed path')
    return total
