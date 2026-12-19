#!/usr/bin/env python3

from __future__ import annotations

from collections.abc import Iterator, Sequence
from math import isqrt

from cplib.mathematics.convolution import ConvolutionMod
from cplib.string.automaton import AhoCorasick as AhoCorasick, prefix_function as prefix_function


class _MatchingConvolution(ConvolutionMod):
    """Keep matching counts independent of the caller's convolution modulus."""


def z_algorithm(input_string: Sequence[object]) -> list[int]:
    """
    Compute Z-array using Z-algorithm.

    The Z-array Z[i] contains the length of the longest substring starting
    from s[i] which is also a prefix of s.

    Args:
        input_string: A string or sequence with O(1) indexing and equality.

    Returns:
        Z-array where Z[i] is the length of longest substring starting at i
        that matches a prefix of the string.

    Notes:
        Z[0] is set to the length of the entire string.
        Uses the Z-algorithm with left and right pointers for linear time.

    Examples:
        >>> # Z[0] = 7 (entire string)
        >>> # Z[1] = 0 ('bacaba' has no common prefix with 'abacaba')
        >>> # Z[2] = 1 ('acaba' shares 'a' with 'abacaba')
        >>> # Z[4] = 3 ('aba' matches the prefix 'aba')
        >>> z_algorithm('abacaba')
        [7, 0, 1, 0, 3, 0, 1]

    Time Complexity:
        O(n)

    Space Complexity:
        O(n) in the size of newly allocated output or auxiliary storage
    """
    n = len(input_string)
    s = input_string
    if n == 0: return []
    z = [0] * n
    j = 0
    for i in range(1, n):
        z[i] = 0 if j + z[j] <= i else min(j + z[j] - i, z[i - j])
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1
        if j + z[j] < i + z[i]:
            j = i
    z[0] = n
    return z


def _kmp_lengths(text: Sequence[object], pattern: Sequence[object], start: int = 0) -> Iterator[int]:
    m = len(pattern)
    if not m:
        for _ in range(start, len(text)):
            yield 0
        return
    pi = prefix_function(pattern)
    j = 0
    for i in range(start, len(text)):
        while j and text[i] != pattern[j]:
            j = pi[j - 1]
        if text[i] == pattern[j]:
            j += 1
        yield j
        if j == m:
            j = pi[j - 1]


def prefix_match_lengths(text: Sequence[object], pattern: Sequence[object]) -> list[int]:
    """Return lengths of pattern prefixes ending at each text position.

    Entry i is the largest k with text[i+1-k:i+1] == pattern[:k].
    Full matches are included. An empty pattern gives len(text) zeros.

    Time Complexity:
        O(n + m)

    Space Complexity:
        O(n + m)

    Examples:
        >>> prefix_match_lengths('ababac', 'aba')
        [1, 2, 3, 2, 3, 0]
    """
    return list(_kmp_lengths(text, pattern))


def overlap_length(left: Sequence[object], right: Sequence[object]) -> int:
    """Return the longest suffix length of left matching a prefix of right.

    Full overlap is allowed. Only the last len(right) elements of left
    need to be scanned.

    Time Complexity:
        O(len(right))

    Space Complexity:
        O(len(right))

    Examples:
        >>> overlap_length('banana', 'nanas')
        4
        >>> overlap_length('abc', 'abc')
        3
    """
    length = 0
    for length in _kmp_lengths(left, right, max(0, len(left) - len(right))):
        pass
    return length


def knuth_morris_pratt(text: Sequence[object], pattern: Sequence[object]) -> list[int]:
    """
    Find all occurrences of pattern in text using KMP algorithm.

    Args:
        text: The text to search in.
        pattern: The pattern to search for.

    Returns:
        List of starting indices of all pattern occurrences in text. An empty
        pattern matches every position from 0 through len(text).

    Notes:
        Uses failure function (prefix function) to avoid re-examining
        characters. The failure function pi[i] is the length of the longest
        proper prefix of pattern[0..i] that is also a suffix.

    Examples:
        >>> # Pattern 'aba' occurs at positions 0 and 4
        >>> knuth_morris_pratt('abacaba', 'aba')
        [0, 4]

        >>> knuth_morris_pratt('aabaacaadaabaaba', 'aaba')
        [0, 9, 12]

    Time Complexity:
        O(n + m), where n is ``len(text)`` and m is ``len(pattern)``

    Space Complexity:
        O(m + k), where k is the number of reported matches.
    """

    m = len(pattern)
    if not m:
        return list(range(len(text) + 1))
    return [i + 1 - m for i, k in enumerate(_kmp_lengths(text, pattern)) if k == m]


def hamming_distances(text: str, pattern: str) -> list[int]:
    """Count mismatches at every full alignment, treating all characters literally.

    Uses one sliding dot product per common character. Best suited to small
    alphabets. An empty pattern gives n + 1 zeros. Raises ValueError if
    m > n or a nonempty pattern needs n + m - 1 > 2**23.

    Time Complexity:
        O(n + sigma * n log(n + 1)) for sigma common characters

    Space Complexity:
        O(n + 1)

    Examples:
        >>> hamming_distances('ababc', 'abc')
        [1, 3, 0]
    """
    n, m = len(text), len(pattern)
    if m > n:
        raise ValueError('pattern is longer than text')
    if not m:
        return [0] * (n + 1)
    if n + m - 1 > 1 << 23:
        raise ValueError('convolution length must be at most 2**23')
    _MatchingConvolution.set_mod(998244353, 3)
    result = [m] * (n - m + 1)
    for ch in set(text) & set(pattern):
        same = _MatchingConvolution.middle_product(
            [int(c == ch) for c in text], [int(c == ch) for c in pattern]
        )
        for i, count in enumerate(same):
            result[i] -= count
    return result


def wildcard_pattern_matching(text: str, pattern: str) -> list[bool]:
    """
    Find all positions where pattern matches text with wildcard support.

    Performs pattern matching where '*' in either text or pattern acts as a wildcard
    that can match any single character. Uses exact NTT-based convolution for efficient
    matching of all positions simultaneously.

    Args:
        text: The text string to search in (may contain wildcards)
        pattern: The pattern string to search for (may contain wildcards)

    Returns:
        list[bool]: Boolean array of length (n - m + 1) where result[i] is True
                   if pattern matches text starting at position i. An empty
                   pattern matches all n + 1 positions.

    Raises:
        ValueError: If pattern length is greater than text length or the
            required NTT length exceeds 2**23.

    Notes:
        - '*' is the wildcard character that matches any single character
        - Both text and pattern can contain wildcards
        - Compares digits of character IDs using sums of squared differences.
          Each sum is strictly below the modulus, so the test is exact.

    Examples:
        >>> wildcard_pattern_matching("abacaba", "aba")
        [True, False, False, False, True]

        >>> wildcard_pattern_matching("ab*cab*", "a*a")
        [True, False, True, False, True]

    Space Complexity:
        O(n) in the size of newly allocated output or auxiliary storage

    Time Complexity:
        O(n log(n + 1)) for the fixed Unicode alphabet.
    """
    n, m = len(text), len(pattern)
    if m > n:
        raise ValueError("Pattern length cannot be greater than text length")
    if m == 0:
        return [True] * (n + 1)
    if n + m - 1 > 1 << 23:
        raise ValueError('convolution length must be at most 2**23')
    letters = (set(text) | set(pattern)) - {'*'}
    result = [True] * (n - m + 1)
    if len(letters) <= 1:
        return result
    mod = 998244353
    _MatchingConvolution.set_mod(mod, 3)
    dot = _MatchingConvolution.middle_product
    codes = {ch: i for i, ch in enumerate(letters)}
    codes['*'] = 0
    left = [codes[c] for c in text]
    right = [codes[c] for c in pattern]
    left_mask = [int(c != '*') for c in text]
    right_mask = [int(c != '*') for c in pattern]
    # m * (base - 1)**2 < mod. A wildcard has both digit and mask zero,
    # so all three terms vanish at a masked pair.
    base = isqrt((mod - 1) // m) + 1
    power = 1
    while power < len(letters):
        x = [v // power % base for v in left]
        y = [v // power % base for v in right]
        xy = dot(x, y)
        xx = dot([v * v for v in x], right_mask)
        yy = dot(left_mask, [v * v for v in y])
        for i in range(len(result)):
            if xx[i] + yy[i] != 2 * xy[i]:
                result[i] = False
        power *= base
    return result


def bitap(text: str, pattern: str, max_mismatches: int = 0, *, wildcard: str | None = None) -> list[int]:
    """Find overlapping fixed-length matches with at most k substitutions.

    A one-character wildcard, if supplied, matches any character on either
    side. All other characters are literal. Empty patterns match all n+1
    boundaries. Insertions and deletions are excluded.

    Time Complexity:
        O((n * (k + 1) + m) * ceil(m / w)) word operations for m > 0

    Space Complexity:
        O((sigma + k) * ceil(m / w)) words plus output

    Examples:
        >>> bitap('abaaca', 'aba', 1)
        [0, 3]
        >>> bitap('abacaba', 'a?a', wildcard='?')
        [0, 2, 4]
    """
    if max_mismatches < 0:
        raise ValueError('max_mismatches must be nonnegative')
    if wildcard is not None and len(wildcard) != 1:
        raise ValueError('wildcard must be a single character')
    n, m = len(text), len(pattern)
    if m > n:
        return []
    if max_mismatches >= m:
        return list(range(n - m + 1))
    masks: dict[str, int] = {}
    for i, c in enumerate(pattern):
        masks[c] = masks.get(c, 0) | (1 << i)
    any_char = masks.get(wildcard, 0) if wildcard is not None else 0
    full = (1 << m) - 1
    target = 1 << (m - 1)
    states = [0] * (max_mismatches + 1)
    result: list[int] = []
    for i, c in enumerate(text):
        match = full if c == wildcard else masks.get(c, 0) | any_char
        # Bit j means a prefix of length j+1 ends here. Descend so the
        # substitution transition still sees the previous text position.
        for k in range(max_mismatches, 0, -1):
            states[k] = (((states[k] << 1) | 1) & match) | (((states[k - 1] << 1) | 1) & full)
        states[0] = ((states[0] << 1) | 1) & match
        if states[-1] & target:
            result.append(i - m + 1)
    return result
