# Balancing loads

Box $i$ starts with $A_i$ balls. Place exactly $N$ additional balls in the $N$ boxes. You may choose the same box more than once. If the final number of balls in box $i$ is $B_i$, print the minimum possible value of $\sum_i B_i^2$.

## Constraints

$1 \le N \le 1000$, $0 \le A_i \le 10^9$

## Input

```text
N
A_1 ... A_N
```

## Sample input

```text
3
0 1 2
```

## Sample output

```text
12
```

Put two balls in the first box and one in the second. Each box ends with two balls.
