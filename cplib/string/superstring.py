#!/usr/bin/env python3

from array import array
from collections.abc import Sequence

from cplib.string.matching import overlap_length


def maximal_strings(strings: Sequence[str]) -> list[str]:
    """Remove duplicates and strings contained in another string, in input order.

    Keep the first copy of each surviving string. The empty string survives
    only if it is the sole distinct input.

    Time Complexity:
        O(n²) substring tests for n distinct strings

    Space Complexity:
        O(n)

    Examples:
        >>> maximal_strings(['ab', 'b', 'ca', 'ab', ''])
        ['ab', 'ca']
    """
    words = list(dict.fromkeys(strings))
    return [s for s in words if not any(len(s) < len(t) and s in t for t in words)]


def shortest_common_superstring(strings: Sequence[str]) -> str:
    """Return one shortest string containing every input as a substring.

    Intended for small sets. After maximal_strings removes redundant words,
    let n be the remaining count and L their total length. The subset DP
    stores overlap lengths only, then reconstructs a maximizing order.

    Time Complexity:
        O(nL + n² 2^n) after removing contained strings

    Space Complexity:
        O(L + n 2^n)

    Examples:
        >>> shortest_common_superstring(['ab', 'bc', 'cd', 'b'])
        'abcd'
        >>> shortest_common_superstring([])
        ''
    """
    words = maximal_strings(strings)
    n = len(words)
    if n <= 1:
        return words[0] if n else ''
    overlaps = [[overlap_length(a, b) if a != b else 0 for b in words] for a in words]
    # dp[mask * n + i] is the best total overlap for mask starting with i.
    full = (1 << n) - 1
    code = 'I' if sum(map(len, words)) < 1 << 32 else 'Q'
    dp = array(code, [0]) * ((full + 1) * n)
    for mask in range(1, full + 1):
        starts = mask
        while starts:
            bit = starts & -starts
            starts ^= bit
            i = bit.bit_length() - 1
            row = overlaps[i]
            rest = mask ^ bit
            base = rest * n
            best = 0
            while rest:
                b = rest & -rest
                rest ^= b
                j = b.bit_length() - 1
                value = row[j] + dp[base + j]
                if value > best:
                    best = value
            dp[mask * n + i] = best

    mask = full
    i = max(range(n), key=lambda j: dp[full * n + j])
    pieces = [words[i]]
    while mask != 1 << i:
        target = dp[mask * n + i]
        mask ^= 1 << i
        for j in range(n):
            if mask >> j & 1 and overlaps[i][j] + dp[mask * n + j] == target:
                pieces.append(words[j][overlaps[i][j]:])
                i = j
                break
    return ''.join(pieces)
