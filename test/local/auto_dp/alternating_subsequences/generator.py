import random

from config import N_MAX, SMALL_MAX


def generate_testcase() -> str:
    if random.random() < 0.3:
        return random.choice(('A', 'B', 'AABA', 'B' * SMALL_MAX, 'AB' * (SMALL_MAX // 2))) + '\n'
    n = random.randint(1, SMALL_MAX)
    return ''.join(random.choices('AB', k=n)) + '\n'


def generate_max_testcase() -> str:
    return ('AB' * ((N_MAX + 1) // 2))[:N_MAX] + '\n'
