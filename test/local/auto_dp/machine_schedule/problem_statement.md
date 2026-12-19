# Assigning jobs to the first available machine

There are $N$ machines numbered from 1 to $N$. All are available at time 0. Machine $i$ takes $D_i$ time units per job.

Assign $K$ jobs one by one. Each job goes to the machine with the earliest availability time, breaking ties by smaller machine number. Increase that machine’s availability time by its processing time. The other times stay unchanged.

## Constraints

- $1 \le N \le 20$
- $0 \le K \le 10^{18}$
- $1 \le D_i \le 8$
- All inputs are integers.

## Input

```text
N K
D_1 D_2 ... D_N
```

## Output

Print the final availability times in machine order, separated by spaces. Give the exact integers.

## Sample input

```text
3 8
2 3 5
```

## Sample output

```text
8 6 10
```

After seven assignments the times are $(6,6,10)$. Machines 1 and 2 are tied, so machine 1 receives the eighth job.

## Local tests

`test_runner.py` compares up to 500 assignments with a priority queue simulation. The generator includes machines with equal processing times.
