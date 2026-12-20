def solve(inp: str) -> str:
    word, q, *queries = inp.splitlines()
    s = list(word)
    answers: list[str] = []
    for line in queries:
        t, i, x = line.split()
        if t == '1':
            s[int(i)] = x
        else:
            answers.append(str(''.join(s[int(i):int(x)]).count('ab')))
    return '\n'.join(answers) + '\n'
