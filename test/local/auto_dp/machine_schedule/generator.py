import random

from config import D_MAX, K_MAX, N_MAX, SMALL_JOBS


def generate_testcase() -> str:
    n = random.randint(1, N_MAX)
    jobs = random.choice((0, n - 1, n)) if random.random() < 0.25 else random.randint(0, SMALL_JOBS)
    durations = [random.randint(1, D_MAX) for _ in range(n)]
    if random.random() < 0.25:
        durations = [durations[0]] * n
    return f'{n} {jobs}\n' + ' '.join(map(str, durations)) + '\n'


def generate_max_testcase() -> str:
    durations = [1] * (N_MAX - 4) + [3, 5, 7, 8]
    return f'{N_MAX} {K_MAX}\n' + ' '.join(map(str, durations)) + '\n'
