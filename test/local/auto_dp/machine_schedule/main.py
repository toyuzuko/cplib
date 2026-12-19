import sys

from cplib.tools.auto_dp import auto_dp


def solve(inp: str) -> str:
    n, jobs, *duration = map(int, inp.split())

    def assign(times: tuple[int, ...]) -> list[int]:
        # The first minimum breaks ties by index.
        i = times.index(min(times))
        updated = list(times)
        updated[i] += duration[i]
        return updated

    # Shifting every time equally preserves the chosen machine.
    # All machines reach time 840 together after at most 840 * n jobs,
    # since every duration divides 840.
    r = auto_dp(assign, kind='simulation', initial=(0,) * n, affine=True)
    assert r.status == 'PROVEN', r.report()
    times = r.evaluate(jobs)
    assert isinstance(times, list)
    return ' '.join(map(str, times)) + '\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
