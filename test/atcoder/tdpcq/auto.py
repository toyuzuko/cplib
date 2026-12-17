# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_concatenation

from collections.abc import Iterator

from cplib.tools.auto_dp import DPSearchOptions, auto_dp


def solve(words: list[str], length: int) -> int:
    width = max(map(len, words))
    # A bit at i says the last i + 1 characters form a dictionary word.
    suffixes = [0] * (1 << width)
    for word in words:
        for x in range(int(word, 2), 1 << width, 1 << len(word)):
            suffixes[x] |= 1 << (len(word) - 1)

    mask = (1 << width) - 1

    def moves(state: tuple[int, int]) -> Iterator[tuple[int, int]]:
        # Bit i of cuts means the prefix ending i positions ago is valid.
        # There is one transition per bit, regardless of the number of parses.
        tail, cuts = state
        for b in (0, 1):
            x = tail * 2 + b
            new = (cuts * 2 & mask) | int(bool(cuts & suffixes[x]))
            if new:
                yield x & (mask >> 1), new

    # At most 7 tail bits and 8 cut bits.
    model = auto_dp(
        moves,
        kind='states',
        initial=(0, 1),
        accept=lambda s: s[1] & 1,
        max_n=length,
        mod=10**9 + 7,
        options=DPSearchOptions(max_cases=1 << (2 * width - 1)),
    )
    answer = model.evaluate(length)
    assert isinstance(answer, int)
    return answer


if __name__ == '__main__':
    n, length = map(int, input().split())
    print(solve([input().strip() for _ in range(n)], length))
