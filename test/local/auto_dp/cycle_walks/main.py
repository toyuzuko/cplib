import sys
from collections.abc import Iterator

from cplib.tools.auto_dp import auto_dp

State = tuple[int, bool]


def solve(inp: str) -> str:
    n, steps, target = map(int, inp.split())

    def moves(state: State) -> Iterator[State]:
        pos, rested = state
        # Keep both choices even when they reach the same state.
        yield (pos - 1) % n, False
        yield (pos + 1) % n, False
        if not rested:
            yield pos, True

    def accept(state: State) -> int:
        return int(state[0] == target)

    # At most 2 * n states, one for each position and previous rest flag.
    r = auto_dp(moves, kind='states', initial=(0, False), accept=accept, max_n=steps)
    assert r.status == 'PROVEN', r.report()
    return f'{r.evaluate(steps)}\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
