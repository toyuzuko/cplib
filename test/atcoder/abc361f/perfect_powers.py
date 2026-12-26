# verification-helper: PROBLEM https://atcoder.jp/contests/abc361/tasks/abc361_f

from cplib.mathematics import count_perfect_powers

print(count_perfect_powers(int(input()), include_one=True))
