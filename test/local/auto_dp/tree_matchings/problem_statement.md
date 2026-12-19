# Matchings in a tree

An undirected tree has $N$ vertices numbered from 1 to $N$. Edge $i$ connects $u_i$ and $v_i$. Count the sets of edges in which no two edges share an endpoint. Include the empty set.

## Constraints

- $1 \le N \le 10^5$
- $1 \le u_i, v_i \le N$
- All inputs are integers and the given edges form a tree.

## Input

```text
N
u_1 v_1
...
u_{N-1} v_{N-1}
```

## Output

Print the number of matchings modulo $998244353$.

## Sample input

```text
5
1 2
2 3
2 4
4 5
```

## Sample output

```text
7
```

There are four single-edge matchings. Edge $(4,5)$ can also be paired with either $(1,2)$ or $(2,3)$. Including the empty set gives $1 + 4 + 2 = 7$.

## Local tests

`test_runner.py` checks paths, stars and random trees with at most 14 vertices. The reference removes one vertex at a time and tries all of its possible partners.
