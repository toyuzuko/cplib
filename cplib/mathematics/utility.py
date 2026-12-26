#!/usr/bin/env python3

"""Integer helpers; complexity counts integer operations, not bit operations."""

from collections.abc import Iterator
from math import comb, isqrt
from operator import index


def integer_nth_root(n: int, k: int) -> int:
    """Return the floor of the real k-th root, allowing negative n for odd k.

    Time Complexity:
        O(1 + log(2 + abs(n)) / k) integer powers.

    Examples:
        >>> integer_nth_root(10**60-1, 3), integer_nth_root(-9, 3)
        (99999999999999999999, -3)
    """
    n, k = index(n), index(k)
    if k < 1 or (n < 0 and k % 2 == 0):
        raise ValueError('expected a positive exponent and a real root')
    if k == 1 or -1 <= n <= 1:
        return n
    if k == 2:
        return isqrt(n)
    if k >= abs(n).bit_length():
        return 1 if n > 0 else -2
    if n < 0:
        return -1-integer_nth_root(-n-1, k)
    lo = 1 << ((n.bit_length()-1)//k)
    hi = lo*2
    while hi-lo > 1:
        mid = (lo+hi)//2
        if mid**k <= n:
            lo = mid
        else:
            hi = mid
    return lo


def absolute(x: int) -> int:
    """
    Return the absolute value of an arbitrary integer.

    Args:
        x (int): The integer.

    Returns:
        int: The absolute value of the integer.

    Examples:
        >>> absolute(-5)
        5

    Time Complexity:
        O(1)

    Space Complexity:
        O(1) auxiliary space
    """
    return abs(x)


def sign(x: int) -> int:
    """
    Return -1, 0, or 1 according to the sign of an arbitrary integer.

    Args:
        x (int): The integer.

    Returns:
        int: The sign of the integer (-1, 0, or 1).

    Examples:
        >>> sign(-5)
        -1
        >>> sign(0)
        0
        >>> sign(5)
        1

    Time Complexity:
        O(1)

    Space Complexity:
        O(1) auxiliary space
    """
    return (x > 0) - (x < 0)


def clamp(x: int, a: int, b: int) -> int:
    """
    Clamp an arbitrary integer to the inclusive interval [a, b].

    Args:
        x (int): The integer to clamp.
        a (int): The lower bound.
        b (int): The upper bound.

    Returns:
        int: The clamped value.

    Raises:
        ValueError: If a > b.

    Examples:
        >>> clamp(5, 1, 10)
        5
        >>> clamp(0, 1, 10)
        1

    Time Complexity:
        O(1)

    Space Complexity:
        O(1) auxiliary space
    """
    if a > b:
        raise ValueError('lower bound must not exceed upper bound')
    return min(max(x, a), b)


def xorshift64(state: int) -> int:
    """
    Advance a 64-bit xorshift generator by one step.

    Args:
        state: Unsigned 64-bit state. Zero remains zero.

    Returns:
        The next internal state.

    Raises:
        ValueError: If state is outside [0, 2**64).

    Time Complexity:
        ``O(1)``.

    Space Complexity:
        O(1) auxiliary space

    Examples:
        >>> xorshift64(1)
        129
    """
    if not 0 <= state < 1 << 64:
        raise ValueError('state must be an unsigned 64-bit integer')
    state ^= (state << 7) & ((1 << 64) - 1)
    state ^= state >> 9
    return state


def generate_quotient(n: int) -> Iterator[tuple[int, int, int]]:
    """
    Generates all distinct quotients of floor(n/i) for i in range [1, n].

    This function efficiently iterates through all distinct values of floor(n/i)
    for i = 1, 2, ..., n by grouping consecutive values of i that produce the
    same quotient. This is useful for algorithms that need to process all
    distinct quotients without iterating through every divisor.

    Args:
        n: Nonnegative dividend. Zero yields no ranges.

    Yields:
        tuple[int, int, int]: A tuple (q, l, r) where:
            - q: The quotient floor(n/i) for all i in range [l, r)
            - l: The left boundary of the range (inclusive)
            - r: The right boundary of the range (exclusive)

    Raises:
        ValueError: If n is negative, raised when the iterator is consumed.

    Examples:
        >>> list(generate_quotient(10))
        [(1, 6, 11), (2, 4, 6), (3, 3, 4), (5, 2, 3), (10, 1, 2)]

        This means:
        - floor(10/6) through floor(10/10) = 1 for i in range [6, 11)
        - floor(10/4) = floor(10/5) = 2 for i in range [4, 6)
        - floor(10/3) = 3 for i in range [3, 4)
        - floor(10/2) = 5 for i in range [2, 3)
        - floor(10/1) = 10 for i in range [1, 2)

    Time Complexity:
        ``O(sqrt(n))``

    Space Complexity:
        O(1) auxiliary space
    """
    if n < 0:
        raise ValueError('n must be nonnegative')
    r = n
    while r:
        q = n // r
        l = n // (q + 1)
        yield q, l + 1, r + 1
        r = l


def floor_sum(n: int, m: int, a: int, b: int) -> int:
    """Return sum((a * i + b) // m for i in range(n)).

    Args:
        n: Number of terms; must be nonnegative.
        m: Positive divisor.
        a: Integer slope, including negative values.
        b: Integer intercept, including negative values.

    Raises:
        ValueError: If n < 0 or m <= 0.

    Examples:
        >>> floor_sum(4, 10, 6, 3)
        3
        >>> floor_sum(3, 5, -2, -1)
        -3

    Time Complexity:
        O(log(m + 1)) integer operations, excluding operand bit complexity.

    Space Complexity:
        O(1) auxiliary integers.
    """
    if n < 0 or m <= 0:
        raise ValueError('n must be nonnegative and m must be positive')
    answer = 0
    while True:
        slope, a = divmod(a, m)
        intercept, b = divmod(b, m)
        answer += slope * n * (n - 1) // 2 + intercept * n
        height = a * n + b
        if height < m:
            return answer
        # Count lattice points by horizontal instead of vertical slices.
        n, b = divmod(height, m)
        m, a = a, m


def floor_sum_moments(n: int, m: int, a: int, b: int, degree: int = 2) -> list[list[int]]:
    """Return sums of i**p times floor((a*i+b)/m)**q for 0 <= i < n.

    The triangular result is indexed by [p][q] for p + q <= degree.
    Slopes and intercepts may be negative. Both zeroth powers include 0**0 = 1.

    Time Complexity:
        O((degree + 1)³ log(m + 1)) integer operations.

    Space Complexity:
        O((degree + 1)² + log(m + 1)) integers.

    Examples:
        >>> floor_sum_moments(4, 2, 1, 0)
        [[4, 2, 2], [6, 5], [14]]
    """
    n, m, a, b, degree = map(index, (n, m, a, b, degree))
    if n < 0 or m <= 0 or degree < 0:
        raise ValueError('expected n, degree >= 0 and m > 0')
    choose = [[comb(i, j) for j in range(i+1)] for i in range(degree+2)]
    stack: list[tuple[int, int, int, int]] = []
    while True:
        slope, a = divmod(a, m)
        offset, b = divmod(b, m)
        h = (a*(n-1)+b)//m if n else 0
        stack.append((n, h, slope, offset))
        if not h:
            break
        # The first i reaching level t+1 is floor((m*t + m-b+a-1)/a).
        n, m, a, b = h, a, m, m-b+a-1

    def prefix(row: list[int]) -> list[int]:
        # Replace powers x^(p+1) by sums of i^p over 0 <= i < x.
        # Telescope (i+1)^(p+1) - i^(p+1) to keep every division exact.
        result: list[int] = []
        for p in range(len(row)-1):
            lower = sum(choose[p+1][j]*result[j] for j in range(p))
            result.append((row[p+1]-lower)//(p+1))
        return result

    table: list[list[int]] = []
    for n, h, slope, offset in reversed(stack):
        powers = prefix([n**k for k in range(degree+2)])
        rows = [[s]+[0]*(degree-p) for p, s in enumerate(powers)]
        if h:
            # Slice the region horizontally and telescope (t+1)^q - t^q.
            below = [prefix(row) for row in table]
            for p, row in enumerate(rows):
                for q in range(1, len(row)):
                    row[q] = powers[p]*h**q - sum(choose[q][j]*below[j][p] for j in range(q))
        # Restore the discarded linear part in two binomial shifts.
        for shift, step in ((slope, 1), (offset, 0)):
            if shift:
                factors = [shift**k for k in range(degree+1)]
                for p, row in enumerate(rows):
                    for q in range(len(row)-1, 0, -1):
                        row[q] += sum(choose[q][j]*factors[j]*rows[p+step*j][q-j] for j in range(1, q+1))
        table = rows
    return table
