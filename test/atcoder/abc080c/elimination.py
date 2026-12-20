# verification-helper: PROBLEM https://atcoder.jp/contests/abc080/tasks/abc080_c

from cplib.optimization import variable_elimination


n = int(input())
shops = [tuple(i for i, x in enumerate(map(int, input().split())) if x) for _ in range(n)]
factors: list[tuple[tuple[int, ...], list[int]]] = []
penalty = 1
for slots in shops:
    profit = list(map(int, input().split()))
    factors.append((slots, [profit[mask.bit_count()] for mask in range(1 << len(slots))]))
    penalty += max(profit) - min(profit)

# Closing all week must be worse than every schedule with at least one open slot.
factors.append((tuple(range(10)), [-penalty] + [0] * 1023))
result = variable_elimination([2] * 10, factors, objective='max')
assert result is not None
print(result.value)
