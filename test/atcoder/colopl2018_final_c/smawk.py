# verification-helper: PROBLEM https://atcoder.jp/contests/colopl2018-final/tasks/colopl2018_final_c

from cplib.optimization.smawk import smawk
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
defense = FastIO.read_ints(n)


def energy(i: int, j: int) -> int:
    return defense[j] + (i - j) ** 2


best = smawk(n, n, energy)
FastIO.writeln('\n'.join(str(energy(i, j)) for i, j in enumerate(best)))
