# Adjacent pairs with wildcards

Replace each `?` in a string $S$ independently with `0` or `1`. For a resulting string $T$, let $f(T)$ be the number of occurrences of `11` in $T$, including overlaps.

## Constraints

- $1 \le |S| \le 10^5$
- Each character is `0`, `1` or `?`.

## Input

```text
S
```

## Output

Print $\sum_T f(T)$ and $\sum_T f(T)^2$ separated by a space. Take both sums over all replacements and reduce each modulo $998244353$.

## Sample input

```text
1??1
```

## Sample output

```text
5 11
```

The strings `1001`, `1011`, `1101` and `1111` score 0, 1, 1 and 3. The sum of their squares is $0 + 1 + 1 + 9 = 11$.

## Local tests

`test_runner.py` enumerates all replacements for strings of length at most 14. The reference counts adjacent pairs in each run of ones.
