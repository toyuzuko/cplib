# verification-helper: PROBLEM https://atcoder.jp/contests/abc341/tasks/abc341_g

from cplib.optimization.isotonic import IsotonicRegression
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
values = FastIO.read_ints(n)
model = IsotonicRegression()
# In reverse order the largest suffix average is the requested prefix average.
answers = [float(model.append(value)) for value in reversed(values)]
FastIO.writeln('\n'.join(map(str, reversed(answers))))
