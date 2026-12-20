import random


def generate_testcase() -> str:
    n = random.randint(1, 40)
    s = ''.join(random.choices('ab', k=n))
    queries = [f'2 0 {n}', '2 0 0']
    for _ in range(30):
        i = random.randrange(n)
        if random.randrange(2):
            queries.append(f"1 {i} {random.choice('ab')}")
        else:
            queries.append(f'2 {i} {random.randint(i, n)}')
    return f'{s}\n{len(queries)}\n' + '\n'.join(queries) + '\n'


def generate_max_testcase() -> str:
    return 'ab' * 5000 + '\n10000\n' + ''.join(f'1 {i} b\n2 {i} 10000\n' for i in range(5000))
