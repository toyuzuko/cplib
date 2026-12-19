import random

from config import K_MAX, N_MAX, SMALL_STEPS


def generate_testcase() -> str:
    if random.random() < 0.3:
        n, k, target = random.choice(((1, 0, 0), (2, 2, 0), (1, 8, 0), (5, 0, 1), (4, 3, 1)))
    else:
        n = random.randint(1, N_MAX)
        k = random.randint(0, SMALL_STEPS)
        target = random.randrange(n)
    return f'{n} {k} {target}\n'


def generate_max_testcase() -> str:
    return f'{N_MAX} {K_MAX} {N_MAX // 2}\n'
