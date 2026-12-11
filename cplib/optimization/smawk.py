"""Row minima of totally monotone matrices and discrete convex convolution."""

from collections.abc import Callable, Sequence

from cplib.tools.type import Comparable


def smawk(rows: int, columns: int, value: Callable[[int, int], Comparable]) -> list[int]:
    """Return each row's leftmost minimizing column in an implicit matrix.

    In every submatrix the leftmost minimizing column must be nondecreasing
    with the row index (total monotonicity). Monge matrices satisfy this.
    Both indices passed to value are zero-based.

    Time Complexity:
        O(rows + columns) evaluations and comparisons.
    Space Complexity:
        O(rows + columns).

    Examples:
        >>> smawk(4, 3, lambda i, j: (i - j)**2)
        [0, 1, 2, 2]
    """
    if rows < 0 or columns < 0 or (rows and not columns):
        raise ValueError('expected nonnegative dimensions and a column for each row')
    answer = [0] * rows

    def search(active: range, candidates: Sequence[int]) -> None:
        if not active:
            return
        reduced: list[int] = []
        for col in candidates:
            while reduced:
                row = active[len(reduced) - 1]
                if not value(row, col) < value(row, reduced[-1]):
                    break
                reduced.pop()
            if len(reduced) < len(active):
                reduced.append(col)

        search(active[1::2], reduced)
        # The answers for adjacent odd rows bound each even row's search.
        start = 0
        for i in range(0, len(active), 2):
            row = active[i]
            stop = answer[active[i + 1]] if i + 1 < len(active) else reduced[-1]
            best = reduced[start]
            while reduced[start] != stop:
                start += 1
                col = reduced[start]
                if value(row, col) < value(row, best):
                    best = col
            answer[row] = best

    search(range(rows), range(columns))
    return answer


def min_plus_convolution_convex(a: Sequence[int], b: Sequence[int]) -> list[int]:
    """Return c[k] = min(a[j] + b[k-j]) over valid indices, with convex b.

    The first sequence is arbitrary. The second must have nondecreasing
    first differences. An empty input gives an empty convolution.

    Time Complexity:
        O(len(a) + len(b)) integer operations.
    Space Complexity:
        O(len(a) + len(b)).

    Examples:
        >>> min_plus_convolution_convex([3, 0, 4], [1, 0, 1])
        [4, 1, 0, 1, 5]
    """
    n, m = len(a), len(b)
    if not n or not m:
        return []
    if any(b[i] - b[i - 1] < b[i - 1] - b[i - 2] for i in range(2, m)):
        raise ValueError('the second sequence must be discrete convex')

    # Linear extensions preserve convexity (hence the Monge property) and
    # make every out-of-domain entry larger than every valid entry.
    slope = max(a) - min(a) + max(b) - min(b) + 1

    def value(k: int, j: int) -> int:
        i = k - j
        if i < 0:
            return a[j] + b[0] - i * slope
        if i >= m:
            return a[j] + b[m - 1] + (i - m + 1) * slope
        return a[j] + b[i]

    indices = smawk(n + m - 1, n, value)
    return [a[j] + b[k - j] for k, j in enumerate(indices)]
