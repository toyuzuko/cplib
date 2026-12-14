#!/usr/bin/env python3

"""Periodicity and repetition utilities for strings.

This module provides Lyndon factorization, minimum cyclic rotation queries,
and maximal run enumeration.
"""

from __future__ import annotations

from collections.abc import Sequence

from cplib.string.automaton import prefix_function
from cplib.string.suffix import SuffixArray

__all__ = [
    "cyclic_shift_order",
    "cyclic_shift_ranks",
    "periods",
    "minimum_period",
    "duval",
    "lyndon_factorization",
    "minimum_representation",
    "enumerate_runs",
]


def periods(s: Sequence[object]) -> list[int]:
    """Return all positive periods up to len(s), in increasing order.

    A period p satisfies s[p:] == s[:-p]. Filter by len(s) % p == 0
    to keep only exact repetitions. The empty sequence gives [].

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> periods('ababa')
        [2, 4, 5]
    """
    pi = prefix_function(s)
    n = border = len(s)
    result: list[int] = []
    while border:
        border = pi[border - 1]
        result.append(n - border)
    return result


def minimum_period(s: Sequence[object], *, exact: bool = False) -> int:
    """Return the shortest period, or zero for an empty sequence.

    Set exact=True to require an integral number of copies.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> minimum_period('ababa'), minimum_period('ababa', exact=True)
        (2, 5)
        >>> minimum_period([2, 3, 2, 3], exact=True)
        2
    """
    n = len(s)
    if not n:
        return 0
    p = n - prefix_function(s)[-1]
    return n if exact and n % p else p


def _validate_string(string: object) -> str:
    if not isinstance(string, str):
        raise ValueError("string must be a str")
    return string


def duval(input_string: str) -> list[tuple[int, int]]:
    """
    Compute the Lyndon factorization of a string.

    The returned factors are a sequence of non-increasing Lyndon words that
    partition the whole string. Each factor is represented as a half-open
    interval ``[l, r)``.

    Args:
        input_string: Input string to factorize.

    Returns:
        List of factor ranges ``(l, r)``. For the empty string, this returns
        ``[]``.

    Raises:
        ValueError: If ``input_string`` is not a string.

    Time Complexity:
        - ``O(n)``

    Space Complexity:
        - ``O(k)``, where ``k`` is the number of factors

    Examples:
        >>> duval("banana")
        [(0, 1), (1, 3), (3, 5), (5, 6)]
    """
    input_string = _validate_string(input_string)
    n: int = len(input_string)
    factors: list[tuple[int, int]] = []
    i: int = 0
    while i < n:
        j: int = i + 1
        k: int = i
        while j < n and input_string[k] <= input_string[j]:
            if input_string[k] < input_string[j]:
                k = i
            else:
                k += 1
            j += 1
        step = j - k
        while i <= k:
            factors.append((i, i + step))
            i += step
    return factors


def lyndon_factorization(input_string: str) -> list[str]:
    """
    Return the Lyndon factorization as substrings.

    Args:
        input_string: Input string to factorize.

    Returns:
        List of Lyndon factors as strings. For the empty string, this returns
        ``[]``.

    Raises:
        ValueError: If ``input_string`` is not a string.

    Time Complexity:
        - ``O(n)``

    Space Complexity:
        - ``O(n)``

    Examples:
        >>> lyndon_factorization("banana")
        ['b', 'an', 'an', 'a']
    """
    factors: list[str] = []
    for left, right in duval(input_string):
        factors.append(input_string[left:right])
    return factors


def minimum_representation(input_string: str) -> int:
    """
    Return the index of the lexicographically minimum cyclic rotation.

    The returned index is the smallest starting position among all minimum
    rotations. For the empty string, this function returns ``0``.

    Args:
        input_string: Input string.

    Returns:
        Starting index of the minimum cyclic rotation.

    Raises:
        ValueError: If ``input_string`` is not a string.

    Time Complexity:
        - ``O(n)``

    Space Complexity:
        - ``O(n)``

    Examples:
        >>> minimum_representation("bbaaccaadd")
        2
    """
    input_string = _validate_string(input_string)
    n: int = len(input_string)
    if n == 0:
        return 0

    doubled = input_string + input_string
    i: int = 0
    answer: int = 0
    while i < n:
        answer = i
        j: int = i + 1
        k: int = i
        while j < 2 * n and doubled[k] <= doubled[j]:
            if doubled[k] < doubled[j]:
                k = i
            else:
                k += 1
            j += 1
        step: int = j - k
        while i <= k:
            i += step
    return answer


def _rotation_starts(s: str, p: int) -> list[int]:
    # Distinct rotations of the primitive block differ within p characters.
    # Repeating the block preserves their order.
    return [i for i in SuffixArray(s[:p] * 2).arr if i < p]


def cyclic_shift_order(s: str) -> list[int]:
    """Sort starts i by s[i:] + s[:i], breaking ties by smaller i.

    Time Complexity:
        O(n + sigma log sigma) for sigma distinct characters

    Space Complexity:
        O(n)

    Examples:
        >>> cyclic_shift_order('baba')
        [1, 3, 0, 2]
    """
    if not s:
        return []
    p = minimum_period(s, exact=True)
    order = _rotation_starts(s, p)
    if p == len(s):
        return order
    return [j for i in order for j in range(i, len(s), p)]


def cyclic_shift_ranks(s: str) -> list[int]:
    """Return dense zero-based lexical ranks, equal for identical rotations.

    Time Complexity:
        O(n + sigma log sigma) for sigma distinct characters

    Space Complexity:
        O(n)

    Examples:
        >>> cyclic_shift_ranks('baba')
        [1, 0, 1, 0]
    """
    p = minimum_period(s, exact=True)
    ranks = [0] * p
    for i, start in enumerate(_rotation_starts(s, p)):
        ranks[start] = i
    return ranks * (len(s) // p) if p else []


def enumerate_runs(input_string: str) -> list[tuple[int, int, int]]:
    """
    Enumerate all maximal runs (tandem repeats) in a string.

    A run is an interval with least period p and length at least 2*p. Its
    length need not be a multiple of p: "ababa" is a run of period 2.
    It cannot be extended by one character to either side while keeping p
    as a period.

    Args:
        input_string: The input string to analyze

    Returns:
        list[tuple[int, int, int]]: List of tuples (period, start, end) where:
            - period: The period length of the run
            - start: Starting position of the maximal run (0-indexed)
            - end: Ending position of the maximal run (exclusive)

    Notes:
        - Uses suffix arrays and LCP queries to find runs efficiently
        - A run with period p at position i means s[i:i+p] = s[i+p:i+2p]
        - The algorithm extends each potential run maximally in both directions
        - Avoids duplicate runs using a set to track seen configurations
        - Based on the fact that there are at most O(n) maximal runs in a string

    Examples:
        >>> # "abababab" has period 2 from position 0 to 8
        >>> enumerate_runs("abababab")
        [(2, 0, 8)]

        >>> enumerate_runs("aabaaab")
        [(1, 0, 2), (1, 3, 6)]

        >>> enumerate_runs("abcabcabc")
        [(3, 0, 9)]

    Space Complexity:
        O(n log n), including suffix-array LCP sparse tables.

    Time Complexity:
        O(n log n), including suffix-array construction and LCP preprocessing.
    """
    n = len(input_string)
    sa = SuffixArray(input_string)
    sa_rev = SuffixArray(input_string[::-1])
    runs: list[tuple[int, int, int]] = []
    vis: set[int] = set()
    for p in range(1, n // 2 + 1):
        # The same left endpoint can begin a longer run of another period.
        last_left = -1
        for i in range(0, n - p + 1, p):
            l = i - sa_rev.get_lcp(n - i - p, n - i)
            r = i - p + sa.get_lcp(i, i + p)
            if l > r or l == last_left:
                continue
            if l * (2 * n) + r + 2 * p not in vis:
                vis.add(l * (2 * n) + r + 2 * p)
                runs.append((p, l, r + 2 * p))
            last_left = l
    return runs
