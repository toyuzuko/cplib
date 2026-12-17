# verification-helper: PROBLEM https://atcoder.jp/contests/abc204/tasks/abc204_f

from collections.abc import Iterator

from cplib.tools.auto_dp import DPSearchResult, auto_dp


def fit(h: int) -> DPSearchResult:
    def tiles(mask: int) -> Iterator[int]:
        # Fill one column. Each horizontal domino reserves its next cell.
        def fill(row: int, reserved: int) -> Iterator[int]:
            if row == h:
                yield reserved
                return
            yield from fill(row + 1, reserved)  # occupied or use a square
            if not (mask >> row & 1):
                yield from fill(row + 1, reserved | (1 << row))
                if row + 1 < h and not (mask >> (row + 1) & 1):
                    yield from fill(row + 2, reserved)

        yield from fill(0, 0)

    def accept(mask: int) -> int:
        return int(mask == 0)

    return auto_dp(tiles, kind='states', initial=0, accept=accept)


if __name__ == '__main__':
    h, w = map(int, input().split())
    print(fit(h).evaluate(w))
