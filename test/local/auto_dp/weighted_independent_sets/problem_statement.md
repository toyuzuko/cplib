# Weighted independent sets on a path

Choose a subset of positions of an integer array $A$ of length $N$ so that no two chosen positions are consecutive. Its weight is the product of the chosen entries. The empty set has weight 1. Sets of positions are counted separately even if their weights agree.

## Constraints

- $1 \le N \le 10^5$
- $-10^9 \le A_i \le 10^9$
- All inputs are integers.

## Input

```text
N
A_1 A_2 ... A_N
```

## Output

Print the sum of the weights of all valid subsets modulo $998244353$ as a nonnegative integer.

## Sample input

```text
4
2 3 5 7
```

## Sample output

```text
63
```

The empty set contributes 1. The four singletons contribute 17. The three valid pairs contribute $2 \cdot 5 + 2 \cdot 7 + 3 \cdot 7 = 45$.

## Local tests

`test_runner.py` checks arrays of length at most 50 against a recurrence that splits subsets by whether they contain the final position.
