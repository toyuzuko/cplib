# verification-helper: PROBLEM https://atcoder.jp/contests/agc036/tasks/agc036_b

from collections.abc import Iterator

from cplib.mathematics import find_affine_cycle


def empty_positions(jump: list[int]) -> Iterator[tuple[int, int]]:
    # Both coordinates are absolute positions. Their difference gives the
    # next index in A, so translating both by c translates the next state by c.
    n = len(jump)
    pos = block = 0
    while True:
        yield pos, block
        pos += jump[pos - block]
        block += (pos - block) // n * n


def remaining(a: list[int], k: int) -> list[int]:
    n = len(a)
    # From an empty stack, the next occurrence of the first value
    # erases everything up to and including itself.
    after = {a[i]: i + n for i in reversed(range(n))}
    jump = [0] * n
    for i in reversed(range(n)):
        jump[i] = after[a[i]] - i + 1
        after[a[i]] = i

    # The next equal occurrence permutes indices modulo n. Advancing one
    # further is another permutation, so we return to index 0 in <= n jumps.
    cycle = find_affine_cycle(empty_positions(jump))
    assert cycle is not None and cycle.start == 0
    end = n * k
    pos = end // cycle.gain * cycle.gain

    # Less than one cycle remains. Once a jump would overshoot, at most
    # n items remain. Each value without a later copy survives permanently.
    result: list[int] = []
    while pos < end:
        i = pos % n
        if pos + jump[i] <= end:
            pos += jump[i]
        else:
            result.append(a[i])
            pos += 1
    return result


n, k = map(int, input().split())
print(*remaining(list(map(int, input().split())), k))
