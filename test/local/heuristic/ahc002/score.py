"""Replay the answer, checking tile IDs independently of the search bitset."""


def validate_and_score(case: str, solution: str) -> int:
    data = iter(map(int, case.split()))
    r, c = next(data), next(data)
    tiles = [next(data) for _ in range(2500)]
    points = list(data)
    visited = {tiles[50 * r + c]}
    total = points[50 * r + c]
    moves = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
    for i, action in enumerate(solution.rstrip('\r\n')):
        if action not in moves:
            raise ValueError(f'invalid direction at step {i}')
        dr, dc = moves[action]
        r += dr
        c += dc
        if not (0 <= r < 50 and 0 <= c < 50):
            raise ValueError(f'walk left the board at step {i}')
        at = 50 * r + c
        if tiles[at] in visited:
            raise ValueError(f'revisited tile at step {i}')
        visited.add(tiles[at])
        total += points[at]
    return total
