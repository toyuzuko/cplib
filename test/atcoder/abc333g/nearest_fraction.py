# verification-helper: PROBLEM https://atcoder.jp/contests/abc333/tasks/abc333_g

from cplib.mathematics import Rational

r = Rational.from_string(input())
print(*r.limit_denominator(int(input())).as_integer_ratio())
