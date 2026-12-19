# Alternating subsequences

Given a string $S$ of `A` and `B`, select a nonempty set of positions and read the selected characters in their original order. Count the selections for which every two consecutive characters in the resulting string differ. Different sets of positions count separately even if they give the same string.

## Constraints

- $1 \le |S| \le 10^5$
- Each character of $S$ is `A` or `B`.

## Input

```text
S
```

## Output

Print the count modulo $998244353$.

## Sample input

```text
AABA
```

## Sample output

```text
9
```

There are four ways to select one character, three to form `AB` or `BA`, and two to form `ABA`.

## Local tests

`test_runner.py` checks strings of length at most 14. The reference enumerates all nonempty selections of positions.
