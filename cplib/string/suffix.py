#!/usr/bin/env python3

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import deque
from collections.abc import Sequence

from cplib.datastructure.sparsetable import SparseTable
from cplib.sequence.stack import SuffixMinSum
from cplib.sequence.window import sliding_minimum
from cplib.string.suffixautomaton import (
    CompactSuffixAutomaton as CompactSuffixAutomaton,
    SuffixAutomaton as SuffixAutomaton,
    count_distinct_substrings as count_distinct_substrings,
)


def _suffix_order(values: list[int]) -> list[int]:
    def sa_naive(s: list[int]) -> list[int]:
        """Sort suffix copies; used only for fewer than ten characters."""
        n = len(s)
        sa = list(range(n))
        sa.sort(key=lambda x: s[x:])
        return sa

    def sa_doubling(s: list[int]) -> list[int]:
        """Rank doubling with O(n log^2 n) time and O(n) space."""
        n = len(s)
        sa = list(range(n))
        rnk = s
        tmp = [0] * n
        k = 1
        while k < n:
            sa.sort(key=lambda x: (rnk[x], rnk[x + k]) if x + k < n else (rnk[x], -1))
            tmp[sa[0]] = 0
            for i in range(1, n):
                tmp[sa[i]] = tmp[sa[i - 1]]
                x = (rnk[sa[i - 1]], rnk[sa[i - 1] + k]) if sa[i - 1] + k < n else (rnk[sa[i - 1]], -1)
                y = (rnk[sa[i]], rnk[sa[i] + k]) if sa[i] + k < n else (rnk[sa[i]], -1)
                if x < y: tmp[sa[i]] += 1
            k *= 2
            tmp, rnk = rnk, tmp
        return sa

    def sa_is(s: list[int], upper: int) -> list[int]:
        """Induced sorting in O(n + upper) time and space."""
        n = len(s)
        if n == 0: return []
        if n == 1: return [0]
        if n == 2:
            if s[0] < s[1]: return [0, 1]
            else: return [1, 0]
        if n < 10:
            return sa_naive(s)
        if n < 100:
            return sa_doubling(s)
        ls = [0] * n
        for i in range(n - 1)[::-1]:
            ls[i] = ls[i + 1] if s[i] == s[i + 1] else s[i] < s[i + 1]
        sum_l = [0] * (upper + 1)
        sum_s = [0] * (upper + 1)
        for i in range(n):
            if ls[i]:
                sum_l[s[i] + 1] += 1
            else:
                sum_s[s[i]] += 1
        for i in range(upper):
            sum_s[i] += sum_l[i]
            if i < upper:
                sum_l[i + 1] += sum_s[i]
        lms_map = [-1] * (n + 1)
        m = 0
        for i in range(1, n):
            if not ls[i - 1] and ls[i]:
                lms_map[i] = m
                m += 1
        lms: list[int] = []
        for i in range(1, n):
            if not ls[i - 1] and ls[i]:
                lms.append(i)
        sa = [-1] * n
        buf = sum_s.copy()
        for d in lms:
            if d == n: continue
            sa[buf[s[d]]] = d
            buf[s[d]] += 1
        buf = sum_l.copy()
        sa[buf[s[n - 1]]] = n - 1
        buf[s[n - 1]] += 1
        for i in range(n):
            v = sa[i]
            if v >= 1 and not ls[v - 1]:
                sa[buf[s[v - 1]]] = v - 1
                buf[s[v - 1]] += 1
        buf = sum_l.copy()
        for i in range(n)[::-1]:
            v = sa[i]
            if v >= 1 and ls[v - 1]:
                buf[s[v - 1] + 1] -= 1
                sa[buf[s[v - 1] + 1]] = v - 1
        if m == 0: return sa
        sorted_lms: list[int] = []
        for v in sa:
            if lms_map[v] != -1: sorted_lms.append(v)
        rec_s = [0] * m
        rec_upper = 0
        rec_s[lms_map[sorted_lms[0]]] = 0
        for i in range(1, m):
            l = sorted_lms[i - 1]
            r = sorted_lms[i]
            end_l = lms[lms_map[l] + 1] if lms_map[l] + 1 < m else n
            end_r = lms[lms_map[r] + 1] if lms_map[r] + 1 < m else n
            same = True
            if end_l - l != end_r - r:
                same = False
            else:
                while l < end_l:
                    if s[l] != s[r]:
                        break
                    l += 1
                    r += 1
                if l == n or s[l] != s[r]:
                    same = False
            if not same:
                rec_upper += 1
            rec_s[lms_map[sorted_lms[i]]] = rec_upper
        rec_sa = sa_is(rec_s, rec_upper) #recursive call
        for i in range(m):
            sorted_lms[i] = lms[rec_sa[i]]
        sa = [-1] * n
        buf = sum_s.copy()
        for d in sorted_lms:
            if d == n: continue
            sa[buf[s[d]]] = d
            buf[s[d]] += 1
        buf = sum_l.copy()
        sa[buf[s[n - 1]]] = n - 1
        buf[s[n - 1]] += 1
        for i in range(n):
            v = sa[i]
            if v >= 1 and not ls[v - 1]:
                sa[buf[s[v - 1]]] = v - 1
                buf[s[v - 1]] += 1
        buf = sum_l.copy()
        for i in range(n)[::-1]:
            v = sa[i]
            if v >= 1 and ls[v - 1]:
                buf[s[v - 1] + 1] -= 1
                sa[buf[s[v - 1] + 1]] = v - 1
        return sa

    upper = max(values, default=0)
    if upper <= max(255, len(values)):
        return sa_is(values.copy(), upper)
    alphabet = sorted(set(values))
    rank = {value: i for i, value in enumerate(alphabet)}
    return sa_is([rank[value] for value in values], len(alphabet) - 1)


def _adjacent_lcp(values: list[int], arr: list[int]) -> tuple[list[int], list[int]]:
    n = len(arr)
    rnk = [0] * n
    for i in range(n):
        rnk[arr[i]] = i
    lcp = [0] * (n - 1)
    h = 0
    for i in range(n):
        if h > 0:
            h -= 1
        if rnk[i] == 0:
            continue
        j = arr[rnk[i] - 1]
        while j + h < n and i + h < n:
            if values[j + h] != values[i + h]:
                break
            h += 1
        lcp[rnk[i] - 1] = h
    return lcp, rnk


class SuffixArray:
    """
    A class implementing suffix array with SA-IS algorithm.
    Provides efficient string processing capabilities including longest common prefix computation.

    Attributes:
        n (int): Length of the input string
        str (list[int]): Input string converted to integer array
        arr (list[int]): Suffix array
        lcp (list[int]): LCP (Longest Common Prefix) array
        rnk (list[int]): Rank array (inverse of suffix array)
        rmq (SparseTable): Range Minimum Query structure for LCP array

    Examples:
        >>> sa = SuffixArray("banana")
        >>> sa.arr  # Suffix array
        [5, 3, 1, 0, 4, 2]
        >>> sa.lcp  # LCP array
        [1, 3, 0, 0, 2]

    Args:
        string: Input string.

    Space Complexity:
        O(n) after construction; O(n log n) after an LCP query builds the
        sparse table.
    """
    def __init__(self, string: str) -> None:
        '''
        Initialize SuffixArray with a string.

        Args:
            string (str): Input string to build suffix array for

        Returns:
            None.

        Time Complexity:
            O(n) for byte-range characters; O(n + sigma log sigma) otherwise,
            where sigma is the number of distinct characters.
        '''
        self.n = len(string)
        self._text = string
        self.str = [ord(c) for c in string]
        self.arr = self.build_sa()
        self.lcp, self.rnk = self.build_lcp()
        self.rmq: SparseTable[int] | None = None
        self._offsets: list[int] | None = None

    def build_sa(self) -> list[int]:
        """
        Build suffix array using SA-IS algorithm.
        Implementation includes three methods:
        - sa_naive: Simple O(n^2 log n) implementation for small strings
        - sa_doubling: O(n (log n)^2) implementation for medium strings
        - sa_is: O(n) implementation for large strings

        Returns:
            list[int]: Suffix array of the string

        Notes:
            This method automatically chooses the best algorithm based on string length:
            - n < 10: sa_naive
            - n < 100: sa_doubling
            - n >= 100: sa_is

        Time Complexity:
            O(n) for byte-range characters; O(n + sigma log sigma) otherwise.

        Examples:
            >>> SuffixArray('aba').build_sa()
            [2, 0, 1]
        """
        return _suffix_order(self.str)

    def build_lcp(self) -> tuple[list[int], list[int]]:
        """
        Build LCP (Longest Common Prefix) array and rank array.
        Uses Kasai's algorithm which runs in O(n) time.

        Returns:
            tuple[list[int], list[int]]: A tuple containing:
                - LCP array: lcp[i] is the length of longest common prefix of
                  suffixes starting at arr[i] and arr[i+1]
                - Rank array: inverse of suffix array, rnk[arr[i]] = i

        Examples:
            >>> sa = SuffixArray("banana")
            >>> sa.lcp  # LCP array
            [1, 3, 0, 0, 2]
            >>> sa.rnk  # Rank array
            [3, 2, 5, 1, 4, 0]

        Time Complexity:
            O(n)
        """
        return _adjacent_lcp(self.str, self.arr)

    def get_lcp(self, l: int, r: int) -> int:
        """
        Get length of longest common prefix of suffixes starting at positions l and r.
        Uses Range Minimum Query on LCP array to compute result in O(1) time.

        Args:
            l (int): Starting position of first suffix, in [0, n].
            r (int): Starting position of second suffix, in [0, n].

        Returns:
            int: Length of longest common prefix. Position n is the empty suffix.

        Raises:
            IndexError: If either position is outside [0, n].

        Examples:
            >>> sa = SuffixArray("banana")
            >>> sa.get_lcp(1, 3)  # Length of LCP of "anana" and "ana"
            3

        Time Complexity:
            O(n log n) on the first call, then O(1)
        """
        if not (0 <= l <= self.n and 0 <= r <= self.n):
            raise IndexError('suffix position must be within [0, n]')
        if l == self.n or r == self.n: return 0
        if l == r: return self.n - l
        if self.rmq is None:
            self.rmq = SparseTable(self.lcp, min)
        l, r = self.rnk[l], self.rnk[r]
        if l > r: l, r = r, l
        return self.rmq.prod(l, r)

    def equal_range(self, pattern: str) -> tuple[int, int]:
        """Return the half-open rank interval of suffixes starting with pattern.

        For (l, r), arr[l:r] holds the match starts in suffix order. The
        empty pattern covers all n stored suffixes, excluding position n.
        No LCP sparse table is needed.

        Time Complexity:
            O((len(pattern) + 1) log(n + 1))

        Space Complexity:
            O(len(pattern)) temporary space

        Examples:
            >>> sa = SuffixArray('banana')
            >>> l, r = sa.equal_range('ana')
            >>> sa.arr[l:r]
            [3, 1]
        """
        m = len(pattern)

        def prefix(i: int) -> str:
            return self._text[i:i + m]

        l = bisect_left(self.arr, pattern, key=prefix)
        return l, bisect_right(self.arr, pattern, lo=l, key=prefix)

    def compare_substrings(self, l1: int, r1: int, l2: int, r2: int) -> int:
        """Compare two half-open slices, returning -1, 0 or 1 in lexical order.

        Empty slices are allowed. Invalid ranges raise IndexError.

        Time Complexity:
            O(1) after the first O(n log n) LCP preprocessing

        Examples:
            >>> sa = SuffixArray('banana')
            >>> sa.compare_substrings(1, 4, 3, 6)
            0
            >>> sa.compare_substrings(1, 3, 3, 6)
            -1
        """
        if not (0 <= l1 <= r1 <= self.n and 0 <= l2 <= r2 <= self.n):
            raise IndexError('invalid substring range')
        a, b = r1 - l1, r2 - l2
        if self.get_lcp(l1, l2) >= min(a, b):
            return (a > b) - (a < b)
        return -1 if self.rnk[l1] < self.rnk[l2] else 1

    def lcp_sums(self, weights: Sequence[int] | None = None) -> list[int]:
        """Sum LCPs with all suffixes, including the suffix itself.

        Entry i is sum(weights[j] * get_lcp(i, j) for j in range(n)).
        Weights default to one and are indexed by text position.

        Time Complexity:
            O(n) without building an RMQ table

        Space Complexity:
            O(n)

        Examples:
            >>> SuffixArray('aaa').lcp_sums()
            [6, 5, 3]
            >>> SuffixArray('aaa').lcp_sums([1, 0, 0])
            [3, 2, 1]
        """
        n = self.n
        if weights is None:
            weights = [1] * n
        elif len(weights) != n:
            raise ValueError('expected one weight per suffix')
        result = [(n - i) * weights[i] for i in range(n)]
        # LCP between ranks a < b is the minimum of lcp[a:b].
        left = SuffixMinSum()
        right = SuffixMinSum()
        for i in range(n - 1):
            result[self.arr[i + 1]] += left.push(self.lcp[i], weights[self.arr[i]])
            j = n - 2 - i
            result[self.arr[j]] += right.push(self.lcp[j], weights[self.arr[j + 1]])
        return result

    def _substring_offsets(self) -> list[int]:
        if self._offsets is None:
            # Suffix i introduces the prefixes longer than its LCP with i-1.
            offsets = [0]
            for i, start in enumerate(self.arr):
                common = self.lcp[i - 1] if i else 0
                offsets.append(offsets[-1] + self.n - start - common)
            self._offsets = offsets
        return self._offsets

    def count_distinct_substrings(self) -> int:
        """Count distinct nonempty substrings.

        Time Complexity:
            O(1) after lazy O(n) preprocessing shared by rank and selection

        Examples:
            >>> SuffixArray('aba').count_distinct_substrings()
            5
        """
        return self._substring_offsets()[-1]

    def kth_substring_range(self, k: int) -> tuple[int, int]:
        """Return a half-open occurrence of distinct nonempty substring k.

        Ranks start at zero in lexicographic order. Out-of-range ranks
        raise IndexError. The occurrence has the smallest suffix rank.

        Time Complexity:
            O(log(n + 1)) after lazy O(n) preprocessing

        Examples:
            >>> SuffixArray('banana').kth_substring_range(2)
            (3, 6)
        """
        offsets = self._substring_offsets()
        if not 0 <= k < offsets[-1]:
            raise IndexError('substring rank out of range')
        i = bisect_right(offsets, k) - 1
        # The last new prefix in each block is the whole suffix.
        return self.arr[i], self.n - (offsets[i + 1] - 1 - k)

    def kth_substring(self, k: int) -> str:
        """Select the zero-based kth distinct nonempty substring in lexical order.

        Time Complexity:
            O(log(n + 1) + output length) after lazy O(n) preprocessing

        Examples:
            >>> sa = SuffixArray('aba')
            >>> [sa.kth_substring(i) for i in range(sa.count_distinct_substrings())]
            ['a', 'ab', 'aba', 'b', 'ba']
        """
        l, r = self.kth_substring_range(k)
        return self._text[l:r]

    def substring_rank(self, pattern: str) -> int:
        """Return the zero-based distinct substring rank, or -1 if absent or empty.

        Time Complexity:
            O((len(pattern) + 1) log(n + 1)) after lazy O(n) preprocessing

        Examples:
            >>> SuffixArray('banana').substring_rank('ana')
            2
        """
        l, r = self.equal_range(pattern)
        if not pattern or l == r:
            return -1
        common = self.lcp[l - 1] if l else 0
        return self._substring_offsets()[l] + len(pattern) - common - 1

    def longest_repeated_substring(self, k: int = 2) -> str:
        """Return the longest substring occurring at least k times, allowing overlaps.

        Ties favor the lexicographically smallest string. Return '' if no
        nonempty substring qualifies. Nonpositive k raises ValueError.

        Time Complexity:
            O(n)

        Space Complexity:
            O(n)

        Examples:
            >>> SuffixArray('banana').longest_repeated_substring()
            'ana'
            >>> SuffixArray('aaaa').longest_repeated_substring(3)
            'aa'
        """
        if k <= 0:
            raise ValueError('k must be positive')
        if k == 1:
            return self._text
        if k > self.n:
            return ''
        # Any k consecutive suffixes share the minimum of k-1 adjacent LCPs.
        lengths = sliding_minimum(self.lcp, k - 1)
        best = max(lengths)
        start = self.arr[lengths.index(best)]
        return self._text[start:start + best]


class LCPIntervalTree:
    """Build a compact suffix tree from an existing suffix array.

    Node 0 is the root, with parent -1. For each node v, the suffixes
    sa.arr[left[v]:right[v]] share a prefix of length depth[v]. Children
    are in suffix order, materialized only when requested. leaf[i] is the
    leaf for text position i. A leaf has the same depth as its parent
    if its suffix ends at that parent.
    Iterate postorder for bottom-up DP. No empty suffix or sentinel is added.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> tree = LCPIntervalTree(SuffixArray('banana'))
        >>> v = tree.parent[tree.leaf[3]]  # 'ana' is a prefix of 'anana'
        >>> tree.depth[v], tree.left[v], tree.right[v]
        (3, 1, 3)
        >>> sum(tree.depth[v] - tree.depth[tree.parent[v]] for v in tree.postorder if v)
        15
    """

    def __init__(self, sa: SuffixArray) -> None:
        self.parent = [-1]
        self.depth = [0]
        self.left = [0]
        self.right = [sa.n]
        self._children: list[list[int]] | None = None
        self.leaf = [0] * sa.n
        self.postorder: list[int] = []
        stack = [0]
        for i, start in enumerate(sa.arr):
            common = sa.lcp[i - 1] if i else 0
            while self.depth[stack[-1]] > common:
                v = stack.pop()
                self.right[v] = i
                self.postorder.append(v)
            parent = stack[-1]
            if self.depth[parent] < common:
                # Split the edge to the previous suffix's subtree.
                # Its root is the most recently finished node in postorder.
                child = self.postorder[-1]
                v = self._add_node(parent, common, self.left[child], sa.n)
                self.parent[child] = v
                stack.append(v)
                parent = v
            leaf = self._add_node(parent, sa.n - start, i, i + 1)
            self.leaf[start] = leaf
            self.postorder.append(leaf)
        self.postorder.extend(reversed(stack))

    def _add_node(self, parent: int, depth: int, left: int, right: int) -> int:
        v = len(self.parent)
        self.parent.append(parent)
        self.depth.append(depth)
        self.left.append(left)
        self.right.append(right)
        return v

    def __len__(self) -> int:
        return len(self.parent)

    @property
    def children(self) -> list[list[int]]:
        """Return child lists in suffix order, built on first access.

        Time Complexity:
            O(n) on first access, O(1) thereafter

        Examples:
            >>> tree = LCPIntervalTree(SuffixArray('ba'))
            >>> tree.children[0] == [tree.leaf[1], tree.leaf[0]]
            True
        """
        if self._children is None:
            children: list[list[int]] = [[] for _ in self.parent]
            for v in self.postorder:
                if v:
                    children[self.parent[v]].append(v)
            self._children = children
        return self._children


def count_distinct_substrings_by_sa(input_string: str) -> int:
    """
    Calculate the number of distinct substrings in a given string using suffix array.

    Args:
        input_string (str): Input string

    Returns:
        int: Number of distinct substrings

    Examples:
        >>> count_distinct_substrings_by_sa("banana")
        15

    Time Complexity:
        O(n) for byte-range characters; O(n + sigma log sigma) otherwise,
        where sigma is the number of distinct characters.

    Space Complexity:
        O(n)
    """
    sa = SuffixArray(input_string)
    n = len(input_string)
    total_substrings = n * (n + 1) // 2
    lcp_sum = sum(sa.lcp)
    return total_substrings - lcp_sum


def longest_common_substring(input_string_0: str, input_string_1: str) -> tuple[str, int, int, int, int]:
    """
    Find the longest common substring between two strings.

    Computes the longest substring that appears in both input strings using suffix array
    and LCP (Longest Common Prefix) array. The algorithm concatenates the two strings
    with a separator and uses the suffix array to efficiently find the longest match.

    Args:
        input_string_0: First string to compare
        input_string_1: Second string to compare

    Returns:
        A tuple containing:
            - The longest common substring (empty string if none exists)
            - Start position in input_string_0 (0 if no common substring)
            - End position in input_string_0 (0 if no common substring)
            - Start position in input_string_1 (0 if no common substring)
            - End position in input_string_1 (0 if no common substring)

    Examples:
        >>> longest_common_substring("banana", "ananas")
        ('anana', 1, 6, 0, 5)

        >>> longest_common_substring("abcdef", "xyz")
        ('', 0, 0, 0, 0)

        >>> longest_common_substring("programming", "grammars")
        ('gramm', 3, 8, 0, 5)

    Notes:
        - The separator is chosen outside the input alphabet. If every
          Unicode code point occurs, a suffix automaton is used instead.
        - If multiple longest common substrings exist, returns the first one found
        - The returned positions are 0-indexed and follow Python's slice convention
          where substring = string[start:end]

    Time Complexity:
        O(n + m + sigma log sigma), where n and m are the input lengths and
        sigma is the number of distinct characters. Byte-range input takes O(n + m).

    Space Complexity:
        O(n + m)
    """
    n = len(input_string_0)
    if not input_string_0 or not input_string_1:
        return ('', 0, 0, 0, 0)
    sep = chr(0)
    if sep in input_string_0 or sep in input_string_1:
        alphabet = set(input_string_0) | set(input_string_1)
        for code in range(0x110000):
            sep = chr(code)
            if sep not in alphabet:
                break
        else:
            return SuffixAutomaton(input_string_0).longest_common_substring(input_string_1)
    string = input_string_0 + sep + input_string_1
    sa = SuffixArray(string)
    best_len = 0
    best_s_pos = best_t_pos = -1

    for i in range(len(string) - 1):
        a, b = sa.arr[i], sa.arr[i + 1]
        if a == n or b == n:
            continue
        if (a < n) ^ (b < n):
            if sa.lcp[i] > best_len:
                best_len = sa.lcp[i]
                if a < n:
                    best_s_pos = a
                    best_t_pos = b - (n + 1)
                else:
                    best_s_pos = b
                    best_t_pos = a - (n + 1)

    if best_len == 0:
        return ('', 0, 0, 0, 0)

    return (input_string_0[best_s_pos:best_s_pos + best_len], best_s_pos, best_s_pos + best_len, best_t_pos, best_t_pos + best_len)


class GeneralizedSuffixArray:
    """Index the nonempty suffixes of several Unicode strings.

    arr holds (document, offset) pairs, with ties ordered by document.
    lcp compares adjacent suffixes. rnk[d][i] gives the rank of strings[d][i:].
    Empty documents retain their IDs and contribute no suffixes.

    Time Complexity:
        O(N + sigma log sigma) for N characters plus separators
        and sigma distinct symbols including separators

    Space Complexity:
        O(N)

    Examples:
        >>> index = GeneralizedSuffixArray(['ab', 'b'])
        >>> index.arr, index.lcp
        ([(0, 0), (0, 1), (1, 0)], [0, 1])
    """

    def __init__(self, strings: Sequence[str]) -> None:
        self.strings = list(strings)
        k = len(strings)
        # Unique terminators precede every real symbol, so the first k
        # suffixes are exactly the terminators and no LCP crosses a boundary.
        values: list[int] = []
        owner: list[int] = []
        start: list[int] = []
        for d, s in enumerate(strings):
            start.append(len(values))
            values.extend(ord(c) + k for c in s)
            values.append(d)
            owner.extend([d] * (len(s) + 1))
        order = _suffix_order(values)
        lcp, ranks = _adjacent_lcp(values, order)
        self.arr = [(owner[i], i - start[owner[i]]) for i in order[k:]]
        self.lcp = lcp[k:]
        self.rnk = [[ranks[start[d] + i] - k for i in range(len(s))] for d, s in enumerate(strings)]

    def equal_range(self, pattern: str) -> tuple[int, int]:
        """Return the rank interval of suffixes beginning with pattern.

        Time Complexity:
            O((len(pattern) + 1) log(N + 1))

        Examples:
            >>> index = GeneralizedSuffixArray(['cab', 'ab'])
            >>> l, r = index.equal_range('ab')
            >>> index.arr[l:r]
            [(0, 1), (1, 0)]
        """
        m = len(pattern)

        def prefix(pos: tuple[int, int]) -> str:
            d, i = pos
            return self.strings[d][i:i + m]

        l = bisect_left(self.arr, pattern, key=prefix)
        return l, bisect_right(self.arr, pattern, lo=l, key=prefix)

    def longest_common_substring(self, k: int | None = None) -> str:
        """Find the longest substring present in at least k distinct documents.

        Default to all documents. Return '' for no match, including an empty
        collection. Ties favor the lexicographically smallest substring.

        Time Complexity:
            O(N)

        Space Complexity:
            O(N)

        Examples:
            >>> index = GeneralizedSuffixArray(['banana', 'band', 'ananas'])
            >>> index.longest_common_substring(), index.longest_common_substring(2)
            ('an', 'anana')
        """
        size = len(self.strings)
        if k is None:
            if not size:
                return ''
            k = size
        if k <= 0:
            raise ValueError('k must be positive')
        if k > size:
            return ''
        if k == 1:
            return min(self.strings, key=lambda s: (-len(s), s))
        counts = [0] * size
        minima: deque[int] = deque()
        left = distinct = best = best_rank = 0
        for right, (d, _) in enumerate(self.arr):
            if right:
                while minima and self.lcp[minima[-1]] >= self.lcp[right - 1]:
                    minima.pop()
                minima.append(right - 1)
            if not counts[d]:
                distinct += 1
            counts[d] += 1
            while distinct >= k:
                length = self.lcp[minima[0]]
                if length > best:
                    best, best_rank = length, left
                old = self.arr[left][0]
                counts[old] -= 1
                if not counts[old]:
                    distinct -= 1
                if minima[0] == left:
                    minima.popleft()
                left += 1
        if not best:
            return ''
        d, i = self.arr[best_rank]
        return self.strings[d][i:i + best]
