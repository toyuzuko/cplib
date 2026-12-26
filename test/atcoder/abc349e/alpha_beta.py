# verification-helper: PROBLEM https://atcoder.jp/contests/abc349/tasks/abc349_e

from collections.abc import Iterator

from cplib.algorithm import AlphaBetaSearch


weights = [int(x) for _ in range(3) for x in input().split()]
lines = (0b000000111, 0b000111000, 0b111000000,
         0b001001001, 0b010010010, 0b100100100,
         0b100010001, 0b001010100)


def moves(state: tuple[int, int]) -> Iterator[tuple[int, tuple[int, int]]]:
    mine, theirs = state
    for i in range(9):
        if not (mine | theirs) & (1 << i):
            yield i, (theirs, mine | (1 << i))


def terminal(state: tuple[int, int]) -> int | None:
    mine, theirs = state
    if any(theirs & mask == mask for mask in lines):
        return -1
    if mine | theirs != 511:
        return None
    score = sum(x if mine & (1 << i) else -x for i, x in enumerate(weights))
    return 1 if score > 0 else -1


result = AlphaBetaSearch(moves, terminal).solve((0, 0))
print('Takahashi' if result.value == 1 else 'Aoki')
