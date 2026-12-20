# Equal pairs in a changing multiset

Start with an empty multiset. Each operation inserts one copy (`+ x`) or removes one existing copy (`- x`). After each operation print the number of unordered pairs of equal elements on its own line. Copies count separately.

## Constraints

$1\le Q\le 10^5$, $|x|\le 10^9$

## Input

```text
Q
op_1 x_1
...
op_Q x_Q
```

## Sample input

```text
6
+ 2
+ 2
+ -1
+ 2
- 2
- -1
```

## Sample output

```text
0
1
1
3
1
1
```
