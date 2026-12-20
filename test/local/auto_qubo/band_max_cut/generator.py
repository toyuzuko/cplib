import random


def generate_testcase() -> str:
    n = random.randint(4, 13)
    return f'{n}\n' + ''.join(' '.join(str(random.randint(1, 10**9)) for _ in range(3)) + '\n'
                             for _ in range(n))


def generate_max_testcase() -> str:
    return '20000\n' + '1000000000 999999999 999999998\n' * 20000
