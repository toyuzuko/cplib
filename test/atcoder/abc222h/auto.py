# verification-helper: PROBLEM https://atcoder.jp/contests/abc222/tasks/abc222_h

from collections.abc import Iterator

from cplib.tools.auto_dp import auto_dp


def naive() -> Iterator[int]:
    a = [0]
    slot = [1]
    yield a[0]
    i = 1
    while True:
        a.append(sum(slot[j] * slot[i - 1 - j] for j in range(i)))
        yield a[i]
        slot.append(3 * a[i] + sum(a[j] * a[i - j] for j in range(1, i)))
        i += 1


if __name__ == '__main__':
    n = int(input())
    r = auto_dp(naive(), checks=[(222, 987355927), (222222, 675337738)], max_n=10**7)
    print(r.evaluate(n))
