# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_grid

from collections.abc import Iterator

from cplib.tools.auto_dp import auto_dp


def solve(h: int, w: int) -> int:
    # One bitmask per component touching the last column. The component
    # containing the top-left corner is first. Forget all other old cells.
    def moves(parts: tuple[int, ...]) -> Iterator[tuple[int, ...]]:
        for col in range(1, 1 << h):
            if not col & parts[0]:
                continue
            groups = [col & part for part in parts]
            rest = col
            while rest:
                bit = rest & -rest
                run = (rest ^ (rest + bit)) & rest
                rest ^= run
                for i, group in enumerate(groups):
                    if group & run:
                        run |= group
                        groups[i] = 0
                groups.append(run)
            root = next(group for group in groups if group & parts[0])
            yield (root, *sorted(g for g in groups if g and g != root))

    # The virtual column touches row zero only, forcing the first cell black.
    result = auto_dp(
        moves,
        kind='states',
        initial=(1,),
        max_n=w,
        mod=10**9 + 7,
        accept=lambda parts: parts[0] >> (h - 1),
    )
    answer = result.evaluate(w)
    assert isinstance(answer, int)
    return answer


if __name__ == '__main__':
    print(solve(*map(int, input().split())))
