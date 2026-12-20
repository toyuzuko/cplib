import random


def generate_testcase() -> str:
    n = random.randint(1, 8)
    bound = random.choice((1, 3, 10**9))
    return f'{n}\n' + ' '.join(str(random.randint(0, bound)) for _ in range(n)) + '\n'


def generate_max_testcase() -> str:
    return '1000\n' + ' '.join(str(i % 10) for i in range(1000)) + '\n'
