# Maximum cut on a band graph

Color each of $N$ vertices black or white. For each $i$, gain $A_i$, $B_i$ and $C_i$ points for vertices $i+1$, $i+2$ and $i+3$, respectively, if their color differs from that of vertex $i$. Ignore vertices beyond $N$. Print the maximum total score.

## Constraints

$4 \le N \le 20000$, $1 \le A_i,B_i,C_i \le 10^9$

## Input

```text
N
A_1 B_1 C_1
...
A_N B_N C_N
```

## Sample input

```text
4
1 1 1
1 1 1
1 1 1
1 1 1
```

## Sample output

```text
4
```

Two black and two white vertices give four pairs of different colors.
