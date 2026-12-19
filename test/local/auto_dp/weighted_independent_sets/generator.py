import random

from config import MOD, N_MAX, SMALL_MAX, WEIGHT_MAX


def generate_testcase() -> str:
    if random.random() < 0.3:
        values = random.choice(([0], [-1], [2, 3, 5, 7], [MOD, -MOD, 1], [1] * SMALL_MAX))
    else:
        n = random.randint(1, SMALL_MAX)
        limit = random.choice((2, WEIGHT_MAX))
        values = [random.randint(-limit, limit) for _ in range(n)]
    return f'{len(values)}\n' + ' '.join(map(str, values)) + '\n'


def generate_max_testcase() -> str:
    return f'{N_MAX}\n' + ' '.join(['1'] * N_MAX) + '\n'
