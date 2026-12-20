from collections import Counter


def solve(inp: str) -> str:
    q, *queries = inp.splitlines()
    a: list[int] = []
    answers: list[str] = []
    for line in queries:
        op, x = line.split()
        if op == '+':
            a.append(int(x))
        else:
            a.remove(int(x))
        answers.append(str(sum(f * (f-1) // 2 for f in Counter(a).values())))
    return '\n'.join(answers) + '\n'
