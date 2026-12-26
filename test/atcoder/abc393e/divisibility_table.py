# verification-helper: PROBLEM https://atcoder.jp/contests/abc393/tasks/abc393_e

import sys

from cplib.mathematics import DivisibilityTable

n, k = map(int, input().split())
a = list(map(int, input().split()))
best = DivisibilityTable(a).max_gcd_with(k)
sys.stdout.write("\n".join(str(best[x]) for x in a) + "\n")
