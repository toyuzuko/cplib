# Count adjacent `ab` pairs

Given a word of `a` and `b`, process $Q$ operations in order. `1 i c` replaces the letter at zero-based index $i$ with $c$. For `2 l r`, print the number of adjacent `ab` pairs wholly inside $[l,r)$ on its own line. There is at least one query.

## Constraints

$1\le |S|,Q\le 10^4$, $0\le i<|S|$, $0\le l\le r\le |S|$, $c\in\{a,b\}$

## Input

```text
S
Q
query_1
...
query_Q
```

## Sample input

```text
abab
5
2 0 4
1 1 a
2 0 4
2 1 3
2 2 2
```

## Sample output

```text
2
1
0
0
```
