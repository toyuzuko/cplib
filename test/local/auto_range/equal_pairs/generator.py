import random


def generate_testcase() -> str:
    a: list[int] = []
    queries: list[str] = []
    for _ in range(random.randint(1, 50)):
        if a and random.random() < 0.4:
            queries.append(f'- {a.pop(random.randrange(len(a)))}')
        else:
            a.append(random.randint(-2, 2))
            queries.append(f'+ {a[-1]}')
    return f'{len(queries)}\n' + '\n'.join(queries) + '\n'


def generate_max_testcase() -> str:
    return '100000\n' + '+ 1\n' * 50000 + '- 1\n' * 50000
