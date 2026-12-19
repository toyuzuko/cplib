from config import MOD


def solve(inp: str) -> str:
    queries = inp.splitlines()[1:]
    answers: list[str] = []
    for query in queries:
        left, right, k = map(int, query.split())
        count = sum(
            x & (x >> 1) == 0 and x.bit_count() % 3 == k
            for x in range(left, right + 1)
        )
        answers.append(str(count % MOD))
    return '\n'.join(answers) + '\n'
