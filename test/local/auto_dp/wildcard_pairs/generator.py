import random

from config import N_MAX, SMALL_MAX


def generate_testcase() -> str:
    if random.random() < 0.3:
        return random.choice(('?', '0', '111', '1??1', '0?0?', '?' * SMALL_MAX)) + '\n'
    n = random.randint(1, SMALL_MAX)
    return ''.join(random.choices('01?', k=n)) + '\n'


def generate_max_testcase() -> str:
    return '?' * N_MAX + '\n'
