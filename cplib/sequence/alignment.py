#!/usr/bin/env python3

from collections.abc import Hashable, Sequence

from cplib.tools.type import T


def edit_distance(s: Sequence[object], t: Sequence[object], insert_cost: int = 1, delete_cost: int = 1, replace_cost: int = 1) -> int:
    """
    Return the weighted edit distance between two sequences.

    Args:
        s: Source sequence.
        t: Target sequence.
        insert_cost: Cost to insert one element into ``s``.
        delete_cost: Cost to delete one element from ``s``.
        replace_cost: Cost to replace one element.

    Returns:
        Minimum total edit cost to transform ``s`` into ``t``.

    Raises:
        ValueError: If any operation cost is negative.

    Time Complexity:
        O(nm), where ``n = len(s)`` and ``m = len(t)``.

    Space Complexity:
        O(m)

    Examples:
        >>> edit_distance('kitten', 'sitting')
        3
        >>> edit_distance('abc', 'ab', delete_cost=4)
        4
    """
    if insert_cost < 0 or delete_cost < 0 or replace_cost < 0:
        raise ValueError('operation costs must be non-negative')
    m = len(t)
    prev = [j * insert_cost for j in range(m + 1)]
    for i, s_value in enumerate(s, 1):
        cur = [0] * (m + 1)
        cur[0] = i * delete_cost
        for j, t_value in enumerate(t, 1):
            if s_value == t_value:
                replace = prev[j - 1]
            else:
                replace = prev[j - 1] + replace_cost
            insert = cur[j - 1] + insert_cost
            delete = prev[j] + delete_cost
            cur[j] = min(insert, delete, replace)
        prev = cur
    return prev[m]


def _lcs_row(s: Sequence[object], t: Sequence[object], rows: range, cols: range) -> list[int]:
    """Compute LCS lengths for all prefixes of the selected columns."""
    dp = [0] * (len(cols) + 1)
    for i in rows:
        x = s[i]
        diagonal = 0
        for j, k in enumerate(cols, 1):
            above = dp[j]
            if x == t[k]:
                dp[j] = diagonal + 1
            elif dp[j - 1] > above:
                dp[j] = dp[j - 1]
            diagonal = above
    return dp


def lcs_length(s: Sequence[object], t: Sequence[object]) -> int:
    """Return the length of a longest common subsequence using equality only.

    Time Complexity:
        O(nm)

    Space Complexity:
        O(min(n, m))

    Examples:
        >>> lcs_length('abcde', 'ace')
        3
    """
    if len(s) < len(t):
        s, t = t, s
    if not t:
        return 0
    return _lcs_row(s, t, range(len(s)), range(len(t)))[-1]


def lcs(s: Sequence[T], t: Sequence[T]) -> list[T]:
    """Return one longest common subsequence as a list, using Hirschberg's algorithm.

    Matching elements need only support equality. The result need not be
    contiguous in either input.

    Time Complexity:
        O(nm)

    Space Complexity:
        O(min(n, m))

    Examples:
        >>> lcs('abcde', 'ace')
        ['a', 'c', 'e']
        >>> lcs([1, 2, 3], [2, 4, 3])
        [2, 3]
    """
    if len(s) < len(t):
        s, t = t, s
    result: list[T] = []
    pending = [(range(len(s)), range(len(t)))]
    while pending:
        rows, cols = pending.pop()
        if not rows or not cols:
            continue
        if len(rows) == 1:
            x = s[rows[0]]
            if any(x == t[j] for j in cols):
                result.append(x)
            continue

        mid = len(rows) // 2
        left = _lcs_row(s, t, rows[:mid], cols)
        right = _lcs_row(s, t, rows[mid:][::-1], cols[::-1])
        # Split t at a boundary maximizing the two achievable lengths.
        split = max(range(len(cols) + 1), key=lambda j: left[j] + right[-1 - j])
        if right[-1 - split]:
            pending.append((rows[mid:], cols[split:]))
        if left[split]:
            pending.append((rows[:mid], cols[:split]))
    return result


def bit_lcs_length(s: Sequence[Hashable], t: Sequence[Hashable]) -> int:
    """Return the LCS length using integer bitsets for hashable elements.

    Best suited to small alphabets. For n >= m, d distinct values in the
    shorter sequence and word size w, each mask takes ceil(m / w) words.

    Time Complexity:
        O(n ceil(m / w)) expected word operations

    Space Complexity:
        O(d ceil(m / w)) words

    Examples:
        >>> bit_lcs_length('banana', 'ana')
        3
    """
    if len(s) < len(t):
        s, t = t, s
    if not t:
        return 0
    masks: dict[Hashable, int] = {}
    for j, x in enumerate(t):
        masks[x] = masks.get(x, 0) | (1 << j)
    # Set bits mark increases between adjacent entries of the DP row.
    row = 0
    for x in s:
        candidates = row | masks.get(x, 0)
        row = candidates & ~(candidates - ((row << 1) | 1))
    return row.bit_count()
