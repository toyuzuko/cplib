import random


def generate_testcase() -> str:
    n = random.randint(1, 40)
    bound = random.choice((1, 10, 10**9))
    a = [random.randint(-bound, bound) for _ in range(n)]
    return f'{n}\n' + ' '.join(map(str, a)) + '\n'


def generate_max_testcase() -> str:
    return '100000\n' + ' '.join(map(str, range(-50000, 50000))) + '\n'
