import random

from config import N_MAX, SMALL_MAX


def generate_testcase() -> str:
    n = random.choice((0, 1, 2, 4, 6)) if random.random() < 0.3 else random.randint(0, SMALL_MAX)
    return f'{n}\n'


def generate_max_testcase() -> str:
    return f'{N_MAX}\n'
