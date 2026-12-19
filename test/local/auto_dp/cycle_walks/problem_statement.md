# Walks on a circle with rest stops

Start at position 0 on a circle of $N$ positions numbered from 0 to $N-1$. At position $x$, choose one of three actions at each step.

- `L` moves to $(x-1) \bmod N$.
- `R` moves to $(x+1) \bmod N$.
- `S` stays at $x$.

Two consecutive `S` actions are forbidden. Count the action sequences of length $K$ that end at $T$. Distinct actions count separately even when they lead to the same position.

## Constraints

- $1 \le N \le 64$
- $0 \le K \le 10^{18}$
- $0 \le T < N$
- All inputs are integers.

## Input

```text
N K T
```

## Output

Print the count modulo $998244353$.

## Sample input

```text
4 3 1
```

## Sample output

```text
5
```

The five valid sequences are `LLL`, `LRR`, `RLR`, `RRL` and `SRS`.

## Local tests

`test_runner.py` uses at most 300 steps. The reference chooses the gaps in which to rest and counts the left and right moves using binomial coefficients.
