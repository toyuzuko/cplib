#!/usr/bin/env python3

from bisect import bisect_left
from collections.abc import Sequence

from cplib.datastructure.fenwicktree import FenwickTree
from cplib.tools.type import KeyT


def next_permutation(perm: list[int]) -> bool:
    """
    Find the next lexicographically greater permutation of a sequence.

    The sequence is modified in-place.

    Args:
        perm: The sequence to find next permutation.

    Returns:
        True if the sequence was modified to the next permutation,
        False if the sequence was already the largest possible permutation.

    Notes:
        Algorithm:
        1. Find largest i where perm[i-1] < perm[i]
        2. Find largest j where perm[j] > perm[i-1]
        3. Swap perm[i-1] and perm[j]
        4. Reverse perm[i:]

    Examples:
        >>> a = [1, 2, 3]
        >>> next_permutation(a)
        True
        >>> a
        [1, 3, 2]
        >>> next_permutation(a)
        True
        >>> a
        [2, 1, 3]

    Time Complexity:
        O(n)

    Space Complexity:
        O(1)

    Complexity Notation:
        ``n = len(perm)``.
    """
    n = len(perm)
    if n <= 1:
        return False
    i = n - 1
    while i > 0 and perm[i - 1] >= perm[i]:
        i -= 1
    if i == 0:
        return False
    j = n - 1
    while perm[j] <= perm[i - 1]:
        j -= 1
    perm[i - 1], perm[j] = perm[j], perm[i - 1]
    l, r = i, n - 1
    while l < r:
        perm[l], perm[r] = perm[r], perm[l]
        l += 1
        r -= 1
    return True


def prev_permutation(perm: list[int]) -> bool:
    """
    Find the previous lexicographically smaller permutation of a sequence.

    The sequence is modified in-place.

    Args:
        perm: The sequence to find previous permutation.

    Returns:
        True if the sequence was modified to the previous permutation,
        False if the sequence was already the smallest possible permutation.

    Notes:
        Algorithm:
        1. Find largest i where perm[i-1] > perm[i]
        2. Find largest j where perm[j] < perm[i-1]
        3. Swap perm[i-1] and perm[j]
        4. Reverse perm[i:]

    Examples:
        >>> a = [2, 1, 3]
        >>> prev_permutation(a)
        True
        >>> a
        [1, 3, 2]
        >>> prev_permutation(a)
        True
        >>> a
        [1, 2, 3]

    Time Complexity:
        O(n)

    Space Complexity:
        O(1)

    Complexity Notation:
        ``n = len(perm)``.
    """
    n = len(perm)
    if n <= 1:
        return False
    i = n - 1
    while i > 0 and perm[i - 1] <= perm[i]:
        i -= 1
    if i == 0:
        return False
    j = n - 1
    while perm[j] >= perm[i - 1]:
        j -= 1
    perm[i - 1], perm[j] = perm[j], perm[i - 1]
    l, r = i, n - 1
    while l < r:
        perm[l], perm[r] = perm[r], perm[l]
        l += 1
        r -= 1
    return True


def count_inversions(arr: Sequence[KeyT]) -> int:
    """
    Count inversions in a sequence.

    Args:
        arr: Input sequence. Elements must be mutually comparable.

    Returns:
        Number of pairs ``(i, j)`` such that ``i < j`` and ``arr[i] > arr[j]``.

    Time Complexity:
        O(n log n), where ``n = len(arr)``.

    Space Complexity:
        O(n)

    Examples:
        >>> count_inversions([3, 1, 1])  # Equal elements do not form an inversion.
        2
    """
    if not arr:
        return 0
    values = sorted(arr)
    compressed = [values[0]]
    for value in values[1:]:
        if compressed[-1] != value:
            compressed.append(value)
    bit = FenwickTree(len(compressed))
    res = 0
    for i, value in enumerate(arr):
        rank = bisect_left(compressed, value)
        res += i - bit.sum(rank + 1)
        bit.add(rank, 1)
    return res


def is_permutation(p: Sequence[int]) -> bool:
    """Return whether p contains every integer in range(len(p)) exactly once.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> is_permutation([2, 0, 1])
        True
        >>> is_permutation([1, 2, 3])
        False
    """
    seen = [False] * len(p)
    for x in p:
        if not 0 <= x < len(p) or seen[x]:
            return False
        seen[x] = True
    return True


def inverse_permutation(p: Sequence[int]) -> list[int]:
    """Return the inverse permutation, with result[p[i]] equal to i.

    Raises ValueError unless p is a permutation of range(len(p)).

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> inverse_permutation([2, 0, 1])
        [1, 2, 0]
    """
    if not is_permutation(p):
        raise ValueError('expected a permutation of 0, 1, ..., n - 1')
    inverse = [0] * len(p)
    for i, x in enumerate(p):
        inverse[x] = i
    return inverse


def compose_permutations(p: Sequence[int], q: Sequence[int]) -> list[int]:
    """Return the composition p after q, with result[i] equal to p[q[i]].

    Raises ValueError unless both are zero-based permutations of equal length.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> compose_permutations([1, 0, 2], [0, 2, 1])
        [1, 2, 0]
    """
    if len(p) != len(q):
        raise ValueError('permutations must have the same length')
    if not is_permutation(p) or not is_permutation(q):
        raise ValueError('expected two zero-based permutations')
    return [p[x] for x in q]


def permutation_cycles(p: Sequence[int]) -> list[list[int]]:
    """Decompose a permutation into cycles, including fixed points.

    Each cycle starts at its smallest index and follows i -> p[i]. Cycles
    are ordered by their first index. Invalid zero-based permutations raise
    ValueError.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> permutation_cycles([2, 1, 3, 0])
        [[0, 2, 3], [1]]
    """
    if not is_permutation(p):
        raise ValueError('expected a permutation of 0, 1, ..., n - 1')
    seen = [False] * len(p)
    cycles: list[list[int]] = []
    for i in range(len(p)):
        if seen[i]:
            continue
        cycle: list[int] = []
        v = i
        while not seen[v]:
            seen[v] = True
            cycle.append(v)
            v = p[v]
        cycles.append(cycle)
    return cycles


def permutation_power(p: Sequence[int], k: int) -> list[int]:
    """Return the k-th power of a permutation under composition.

    Zero gives the identity and negative powers use the inverse permutation.
    Raises ValueError unless p is a permutation of range(len(p)).

    Time Complexity:
        O(n) assuming constant-time remainder

    Space Complexity:
        O(n)

    Examples:
        >>> permutation_power([1, 2, 0], -1)
        [2, 0, 1]
        >>> permutation_power([1, 2, 0], 3)
        [0, 1, 2]
    """
    result = [0] * len(p)
    for cycle in permutation_cycles(p):
        size = len(cycle)
        shift = k % size
        for i, v in enumerate(cycle):
            result[v] = cycle[(i + shift) % size]
    return result


def permutation_rank(p: Sequence[int]) -> int:
    """Return the zero-based lexicographic rank of a permutation of range(n).

    Raises ValueError for invalid permutations.

    Time Complexity:
        O(n log n) excluding big-integer costs

    Space Complexity:
        O(n)

    Examples:
        >>> permutation_rank([2, 0, 1])
        4
    """
    if not is_permutation(p):
        raise ValueError('expected a permutation of 0, 1, ..., n - 1')
    n = len(p)
    available = FenwickTree(n)
    available.build([1] * n)
    rank = 0
    for i, x in enumerate(p):
        rank = rank * (n - i) + available.sum(x)
        available.add(x, -1)
    return rank


def permutation_unrank(n: int, rank: int) -> list[int]:
    """Return the permutation of range(n) at a zero-based lexicographic rank.

    Raises ValueError if n is negative or rank is outside [0, n!).

    Time Complexity:
        O(n log n) excluding big-integer costs

    Space Complexity:
        O(n)

    Examples:
        >>> permutation_unrank(3, 4)
        [2, 0, 1]
    """
    if n < 0 or rank < 0:
        raise ValueError('n and rank must be nonnegative')
    digits = [0] * n
    for base in range(1, n + 1):
        rank, digits[n - base] = divmod(rank, base)
    if rank:
        raise ValueError('rank must be less than n!')
    available = FenwickTree(n)
    available.build([1] * n)
    for i, digit in enumerate(digits):
        x = available.bisect_left(digit + 1) - 1
        digits[i] = x
        available.add(x, -1)
    return digits
