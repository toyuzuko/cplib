# Domino tilings of a three-row board

Cover a $3 \times N$ board with $1 \times 2$ dominoes. A domino may be rotated. Each cell must be covered exactly once. Two tilings are different if some pair of cells is covered by one domino in just one of the tilings. The empty board has one tiling.

## Constraints

- $0 \le N \le 10^{18}$
- $N$ is an integer.

## Input

```text
N
```

## Output

Print the number of tilings modulo $998244353$.

## Sample input

```text
6
```

## Sample output

```text
41
```

The counts for widths $0, 2, 4, 6$ are $1, 3, 11, 41$. Every odd width has zero tilings.

## Local tests

`test_runner.py` compares the solution with a reference that splits the board at the first unobstructed cut for widths up to 200.
