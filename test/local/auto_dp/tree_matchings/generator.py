import random

from config import N_MAX, SMALL_MAX


def generate_testcase() -> str:
    n = random.randint(1, SMALL_MAX)
    labels = list(range(1, n + 1))
    random.shuffle(labels)
    shape = random.choice(('path', 'star', 'random'))
    edges: list[str] = []
    for i in range(1, n):
        if shape == 'path':
            parent = i - 1
        elif shape == 'star':
            parent = 0
        else:
            parent = random.randrange(i)
        u, v = labels[parent], labels[i]
        if random.randrange(2):
            u, v = v, u
        edges.append(f'{u} {v}\n')
    random.shuffle(edges)
    return f'{n}\n' + ''.join(edges)


def generate_max_testcase() -> str:
    return f'{N_MAX}\n' + ''.join(f'{i} {i + 1}\n' for i in range(1, N_MAX))
