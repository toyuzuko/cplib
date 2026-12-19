# Counting binary strings by residue in an integer interval

Answer $Q$ queries. For each query, count the integers $x$ in the inclusive interval $[L,R]$ whose binary representation contains no consecutive ones and whose number of ones is congruent to $K$ modulo 3. Zero has no set bits and qualifies for $K = 0$.

## Constraints

- $1 \le Q \le 300$
- $0 \le L \le R \le 10^{18}$
- $K \in \{0,1,2\}$
- All inputs are decimal integers.

## Input

```text
Q
L_1 R_1 K_1
...
L_Q R_Q K_Q
```

## Output

Print each count modulo $998244353$, one per line in query order.

## Sample input

```text
5
0 0 0
0 7 1
0 7 2
3 3 2
5 10 2
```

## Sample output

```text
1
3
1
0
3
```

For the last query, the qualifying integers are $5$ (`101`), $9$ (`1001`) and $10$ (`1010`).

## Local tests

`test_runner.py` also generates queries near powers of two and $10^{18}$. It keeps $R - L \le 500$ so the reference can check every integer.
