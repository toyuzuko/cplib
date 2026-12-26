#!/usr/bin/env python3

from __future__ import annotations

from collections.abc import Sequence
from random import SystemRandom

from cplib.datastructure.segtree import LazySegmentTree, SegmentTree
from cplib.datastructure.treap import ImplicitTreap
from cplib.mathematics.finite_field import BinaryField64


class _SubstringHash:
    """Comparisons shared by static and dynamic hashes of the same domain."""

    n: int
    base: int
    _domain: str

    def get_hash(self, l: int, r: int) -> int:
        raise NotImplementedError

    def get_reverse_hash(self, l: int, r: int) -> int:
        raise NotImplementedError

    def is_palindrome(self, l: int, r: int) -> bool:
        """Compare forward and reverse hashes of [l, r). Collisions are possible.

        Time Complexity:
            O(1) static, O(log(n + 1)) dynamic

        Examples:
            >>> rh = DynamicRollingHashMersenneMod('abc')
            >>> rh.set_char(2, 'a')
            >>> rh.is_palindrome(0, 3)
            True
        """
        return self.get_hash(l, r) == self.get_reverse_hash(l, r)

    def _common_length(self, i: int, j: int, other: _SubstringHash | None,
                       limit: int | None, backwards: bool) -> int:
        if other is None:
            other = self
        if self._domain != other._domain or self.base != other.base:
            raise ValueError('hash domains and bases must agree')
        if not (0 <= i <= self.n and 0 <= j <= other.n):
            raise IndexError('position out of range')
        hi = min(i, j) if backwards else min(self.n - i, other.n - j)
        if limit is not None:
            if limit < 0:
                raise ValueError('limit must be nonnegative')
            hi = min(hi, limit)
        lo = 0
        while lo < hi:
            mid = (lo + hi + 1) // 2
            a, b = (i - mid, j - mid) if backwards else (i, j)
            if self.get_hash(a, a + mid) == other.get_hash(b, b + mid):
                lo = mid
            else:
                hi = mid - 1
        return lo

    def lcp(self, i: int, j: int, other: _SubstringHash | None = None, limit: int | None = None) -> int:
        """Hash-based common prefix length starting at i and j, capped by limit.

        Position j refers to other (default self). Bases must agree. Collisions
        can overestimate the result. Use SuffixArray for exact static queries.

        Time Complexity:
            O(log n) static, O(log^2 n) with updates for maximum size n

        Examples:
            >>> rh = RollingHashMersenneMod('banana')
            >>> rh.lcp(1, 3)
            3
            >>> rh.lcp(1, 0, RollingHashMersenneMod('ananas'), limit=4)
            4
        """
        return self._common_length(i, j, other, limit, False)

    def lcs(self, i: int, j: int, other: _SubstringHash | None = None, limit: int | None = None) -> int:
        """Hash-based common suffix length of self[:i] and other[:j], capped by limit.

        Both ends are exclusive. The default other is self. Bases must agree.
        Hash collisions can overestimate the result.

        Time Complexity:
            O(log n) static, O(log^2 n) with updates for maximum size n

        Examples:
            >>> RollingHashMersenneMod('banana').lcs(4, 6)
            3
        """
        return self._common_length(i, j, other, limit, True)


class _RollingHashBase:
    """Shared arithmetic for hashes with the first character at power zero."""

    n: int
    base: int
    _domain = 'mersenne61'
    pow: list[int]
    mod = 2 ** 61 - 1
    mask30 = (1 << 30) - 1
    mask31 = (1 << 31) - 1

    @classmethod
    def _mod(cls, x: int) -> int:
        x = (x >> 61) + (x & cls.mod)
        if x >= cls.mod: x -= cls.mod
        return x

    @classmethod
    def _mul(cls, x: int, y: int) -> int:
        x = cls._mod(x)
        y = cls._mod(y)
        xh = x >> 31
        xl = x & cls.mask31
        yh = y >> 31
        yl = y & cls.mask31
        m = xh * yl + xl * yh
        mh = m >> 30
        ml = m & cls.mask30
        return cls._mod(xh * yh * 2 + mh + (ml << 31) + xl * yl)

    @classmethod
    def mul(cls, x: int, y: int) -> int:
        """Multiply arbitrary integers modulo 2**61 - 1.

        Args:
            x: First integer, possibly negative.
            y: Second integer, possibly negative.

        Returns:
            Canonical residue of x * y in [0, mod).

        Time Complexity:
            O(1) for bounded machine-size operands; input reduction depends
            on the bit lengths of larger integers.

        Examples:
            >>> RollingHashMersenneMod.mul(-1, -2)
            2
        """
        return cls._mul(x % cls.mod, y % cls.mod)

    def concat(self, left: int, right: int, left_length: int) -> int:
        """Hash the concatenation of two same-base hashes in left-to-right order.

        left_length must be between zero and the precomputed capacity n.

        Time Complexity:
            O(1)

        Examples:
            >>> rh = RollingHashMersenneMod('abc')
            >>> rh.concat(rh.get_hash(0, 1), rh.get_hash(1, 3), 1) == rh.get_hash(0, 3)
            True
        """
        if not 0 <= left_length <= self.n:
            raise ValueError('left length exceeds the power table')
        return self._mod(left + self._mul(right, self.pow[left_length]))


class RollingHashMersenneMod(_RollingHashBase, _SubstringHash):
    """
    A class implementing rolling hash with Mersenne prime modulo (2^61 - 1).
    Hash equality can have collisions. ``search_substring`` checks the actual
    characters; ``get_hash`` and ``search_hash`` do not guarantee text equality.

    Attributes:
        mod (int): The Mersenne prime modulo (2^61 - 1)
        mask30 (int): Bit mask for 30 bits
        mask31 (int): Bit mask for 31 bits
        str (str): The input string
        n (int): Length of the input string
        base (int): Base for hash calculation
        inv (int): Modular multiplicative inverse of base
        pow (list[int]): Powers of base mod p
        ipow (list[int]): Powers of base inverse mod p
        hash (list[int]): Prefix hashes of the string

    Examples:
        >>> rh = RollingHashMersenneMod("abcabc")
        >>> rh.search_substring("abc")  # Find first occurrence of "abc"
        0
        >>> rh.search_substring("abc", 1)  # Find "abc" starting from index 1
        3

    Args:
        string: Input string.
        base: Hash base in ``[1, mod)``. Defaults to 911382323.

    Space Complexity:
        O(n) in the constructor input size or configured capacity
    """
    def __init__(self, string: str, base: int = 911382323) -> None:
        """Precompute hashes and powers for a string.

        Args:
            string: Input string.
            base: Hash base in ``[1, mod)``.

        Returns:
            None.

        Raises:
            ValueError: If the base is outside ``[1, mod)``.

        Time Complexity:
            O(n), where n is the string length.

        Space Complexity:
            O(n).
        """
        if not 0 < base < self.mod:
            raise ValueError('base must be in [1, mod)')
        self.str = string
        self.n = n = len(string)
        self.base = base
        self.inv = self._pow(base, self.mod - 2)
        self.pow = [0] * (n + 1)
        self.pow[0] = 1
        self.ipow = [0] * (n + 1)
        self.ipow[0] = 1
        for i in range(1, n + 1):
            self.pow[i] = self._mod(self._mul(self.pow[i - 1], self.base))
        for i in range(1, n + 1):
            self.ipow[i] = self._mod(self._mul(self.ipow[i - 1], self.inv))
        self.hash = [0] * (n + 1)
        self._reverse = [0] * (n + 1)
        for i in range(1, n + 1):
            c = ord(string[i - 1])
            self.hash[i] = self._mod(self.hash[i - 1] + self._mul(self.pow[i - 1], c))
            self._reverse[i] = self._mod(self._mul(self._reverse[i - 1], base) + c)

    def get_reverse_hash(self, l: int, r: int) -> int:
        """Hash the reversed slice string[l:r][::-1].

        Time Complexity:
            O(1)

        Examples:
            >>> rh = RollingHashMersenneMod('abba')
            >>> rh.get_reverse_hash(0, 2) == rh.get_hash(2, 4)
            True
        """
        assert 0 <= l <= r <= self.n
        return self._mod(self._reverse[r] - self._mul(self._reverse[l], self.pow[r - l]))

    @classmethod
    def _pow(cls, x: int, n: int) -> int:
        if n == 0: return 1
        y = cls._pow(cls._mod(cls._mul(x, x)), n // 2)
        if n % 2 == 1: y = cls._mod(cls._mul(x, y))
        return y

    def search_substring(self, substring: str, l: int = 0, r: int | None = None) -> int:
        """
        Find an exact substring, checking characters to reject hash collisions.

        Args:
            substring (str): The substring to search for
            l (int, optional): Left boundary of search range. Defaults to 0.
            r (int | None, optional): Right boundary of search range. Defaults to None.

        Returns:
            int: First occurrence fully inside [l, r), or -1 if not found.
                An empty substring matches at l.

        Examples:
            >>> rh = RollingHashMersenneMod("abcabc")
            >>> rh.search_substring("abc")
            0
            >>> rh.search_substring("abc", 1)
            3

        Raises:
            AssertionError: If ``0 <= l <= r <= n`` does not hold.

        Time Complexity:
            O(m + w + c * m), where m is the pattern length,
            w = max(0, r - l - m + 1), and c is the number of hash candidates
            checked before returning. Hash collisions can make this O(w * m + m).

        Space Complexity:
            O(1) auxiliary space
        """
        if r is None: r = self.n
        assert 0 <= l <= r <= self.n
        m = len(substring)
        if m > r - l: return -1
        if m == 0: return l
        subh = 0
        for i in range(m):
            subh += self._mul(self.pow[i], ord(substring[i]))
            subh = self._mod(subh)
        while l + m <= r:
            candidate = self.search_hash(m, subh, l, r)
            if candidate == -1: return -1
            if self.str.startswith(substring, candidate): return candidate
            l = candidate + 1
        return -1

    def get_hash(self, l: int, r: int) -> int:
        """
        Get hash value of substring [l,r).

        Args:
            l (int): Left boundary (inclusive)
            r (int): Right boundary (exclusive)

        Returns:
            int: Hash value of substring [l,r)

        Examples:
            >>> rh = RollingHashMersenneMod("abcabc")
            >>> h1 = rh.get_hash(0, 3)  # hash of "abc"
            >>> h2 = rh.get_hash(3, 6)  # hash of "abc"
            >>> h1 == h2
            True

        Raises:
            AssertionError: If ``0 <= l <= r <= n`` is false.

        Time Complexity:
            O(1)
        """
        assert 0 <= l <= r <= self.n
        return self._mod(self._mul(self._mod(self.hash[r] - self.hash[l]), self.ipow[l]))

    def search_hash(self, substring_length: int, substring_hash: int, l: int = 0, r: int | None = None) -> int:
        """
        Search by hash value without checking character equality.

        Args:
            substring_length (int): Non-negative length of the substring
            substring_hash (int): Hash value of the substring
            l (int, optional): Left boundary of search range. Defaults to 0.
            r (int | None, optional): Right boundary of search range. Defaults to None.

        Returns:
            int: Index of first occurrence of substring with given hash in range [l,r), or -1 if not found

        Examples:
            >>> rh = RollingHashMersenneMod("abcabc")
            >>> h = rh.get_hash(0, 3)  # hash of "abc"
            >>> rh.search_hash(3, h, 1)  # find "abc" by hash starting from index 1
            3

        Raises:
            AssertionError: If the length is negative or ``0 <= l <= r <= n``
                does not hold.

        Time Complexity:
            O(1 + max(0, r - l - substring_length + 1))

        Space Complexity:
            O(1) auxiliary space
        """
        if r is None: r = self.n
        assert 0 <= l <= r <= self.n
        assert substring_length >= 0
        if substring_length == 0: return l if substring_hash == 0 else -1
        if r - l < substring_length: return -1
        p = self.pow[substring_length - 1]
        rol = self._mod(self._mul(self._mod(self.hash[substring_length + l] - self.hash[l]), self.ipow[l]))
        if rol == substring_hash: return l
        for i in range(r - l - substring_length):
            rol = self._mod(rol - ord(self.str[i + l]))
            rol = self._mod(self._mul(rol, self.inv))
            rol = self._mod(rol + self._mul(ord(self.str[i + substring_length + l]), p))
            if rol == substring_hash: return i + l + 1
        return -1


class DynamicRollingHashMersenneMod(_RollingHashBase, _SubstringHash):
    """
    A class implementing dynamic rolling hash with Mersenne prime modulo (2^61 - 1).
    This implementation allows for character modifications and uses a segment tree
    for efficient updates and range queries.
    It uses the same Unicode code-point encoding as RollingHashMersenneMod,
    so hashes agree when the base and substring are the same.
    Hash equality can have collisions. ``search_substring`` checks the actual
    characters; ``get_hash`` and ``search_hash`` do not guarantee text equality.

    Attributes:
        mod (int): The Mersenne prime modulo (2^61 - 1)
        mask30 (int): Bit mask for 30 bits
        mask31 (int): Bit mask for 31 bits
        str (str): The original input string, before updates
        n (int): Length of the input string
        base (int): Base for hash calculation
        pow (list[int]): Powers of base mod p
        segtree (SegmentTree): Segment tree for maintaining hash values

    Examples:
        >>> drh = DynamicRollingHashMersenneMod("abcabc")
        >>> drh.search_substring("abc")  # Find first occurrence of "abc"
        0
        >>> drh.set_char(0, 'x')  # Change first character to 'x'
        >>> drh.search_substring("abc")  # Now first "abc" starts at index 3
        3

    Args:
        string: Input string.
        base: Hash base in ``[1, mod)``. Defaults to 911382323.

    Space Complexity:
        O(n) in the constructor input size or configured capacity
    """
    def __init__(self, string: str, base: int = 911382323) -> None:
        """Build a segment tree of hashes for a mutable string.

        Args:
            string: Initial string.
            base: Hash base in ``[1, mod)``.

        Returns:
            None.

        Raises:
            ValueError: If the base is outside ``[1, mod)``.

        Time Complexity:
            O(n), where n is the string length.

        Space Complexity:
            O(n).
        """
        if not 0 < base < self.mod:
            raise ValueError('base must be in [1, mod)')
        self.str = string
        self._chars = list(string)
        self.n = n = len(string)
        self.base = base
        self.pow = [0] * (n + 1)
        self.pow[0] = 1
        for i in range(1, n + 1):
            self.pow[i] = self._mod(self._mul(self.pow[i - 1], self.base))

        def merge(x: tuple[int, int], y: tuple[int, int]) -> tuple[int, int]:
            return self._mod(x[0] + self._mul(y[0], self.pow[x[1]])), x[1] + y[1]

        self.segtree = SegmentTree[tuple[int, int]](n, merge, (0, 0))
        self._reverse = SegmentTree[tuple[int, int]](n, merge, (0, 0))
        leaves = [(ord(c), 1) for c in string]
        self.segtree.build(leaves)
        leaves.reverse()
        self._reverse.build(leaves)

    def set_char(self, i: int, c: str) -> None:
        """
        Set character at index i to c.

        Args:
            i (int): Index to modify, in [0, n).
            c (str): A string containing exactly one character.

        Returns:
            None. Updates the character and its hash.

        Raises:
            AssertionError: If i is out of range or c is not one character.

        Examples:
            >>> drh = DynamicRollingHashMersenneMod("abcabc")
            >>> drh.set_char(0, 'x')
            >>> drh.search_substring("xbc")
            0

        Time Complexity:
            O(log n)

        Space Complexity:
            O(1) auxiliary space
        """
        assert 0 <= i < self.n and len(c) == 1
        leaf = (ord(c), 1)
        self.segtree.set(i, leaf)
        self._reverse.set(self.n - i - 1, leaf)
        self._chars[i] = c

    def get_reverse_hash(self, l: int, r: int) -> int:
        """Hash the current slice [l, r) in reverse order.

        Time Complexity:
            O(log(n + 1))

        Examples:
            >>> rh = DynamicRollingHashMersenneMod('abcd')
            >>> rh.set_char(2, 'b')
            >>> rh.get_reverse_hash(1, 3) == rh.get_hash(1, 3)
            True
        """
        assert 0 <= l <= r <= self.n
        return self._reverse.prod(self.n - r, self.n - l)[0]

    def get_hash(self, l: int, r: int) -> int:
        """
        Get hash value of substring [l,r).

        Args:
            l (int): Left boundary (inclusive)
            r (int): Right boundary (exclusive)

        Returns:
            int: Hash value of substring [l,r)

        Examples:
            >>> drh = DynamicRollingHashMersenneMod("abcabc")
            >>> h1 = drh.get_hash(0, 3)  # hash of "abc"
            >>> h2 = drh.get_hash(3, 6)  # hash of "abc"
            >>> h1 == h2
            True

        Raises:
            AssertionError: If ``0 <= l <= r <= n`` is false.

        Time Complexity:
            O(log n)

        Space Complexity:
            O(1) auxiliary space
        """
        assert 0 <= l <= r <= self.n
        return self.segtree.prod(l, r)[0]

    def search_substring(self, substring: str, l: int = 0, r: int | None = None) -> int:
        """
        Find an exact substring in the current string, rejecting hash collisions.

        Args:
            substring (str): The substring to search for
            l (int, optional): Left boundary of search range. Defaults to 0.
            r (int | None, optional): Right boundary of search range. Defaults to None.

        Returns:
            int: First occurrence fully inside [l, r), or -1 if not found.
                An empty substring matches at l.

        Examples:
            >>> drh = DynamicRollingHashMersenneMod("abcabc")
            >>> drh.search_substring("abc")
            0
            >>> drh.set_char(0, 'x')
            >>> drh.search_substring("abc")
            3

        Raises:
            AssertionError: If ``0 <= l <= r <= n`` does not hold.

        Time Complexity:
            O(m + w * log(n + 1) + c * m), where m is the pattern length,
            w = max(0, r - l - m + 1), and c is the number of hash candidates
            checked before returning.

        Space Complexity:
            O(1) auxiliary space
        """
        if r is None: r = self.n
        assert 0 <= l <= r <= self.n
        m = len(substring)
        if m > r - l: return -1
        if m == 0: return l
        subh = 0
        for i in range(m):
            subh += self._mul(self.pow[i], ord(substring[i]))
            subh = self._mod(subh)
        while l + m <= r:
            candidate = self.search_hash(m, subh, l, r)
            if candidate == -1: return -1
            if all(self._chars[candidate + j] == c for j, c in enumerate(substring)):
                return candidate
            l = candidate + 1
        return -1

    def search_hash(self, substring_length: int, substring_hash: int, l: int = 0, r: int | None = None) -> int:
        """
        Search by hash value without checking character equality.

        Args:
            substring_length (int): Non-negative length of the substring
            substring_hash (int): Hash value of the substring
            l (int, optional): Left boundary of search range. Defaults to 0.
            r (int | None, optional): Right boundary of search range. Defaults to None.

        Returns:
            int: Index of first occurrence of substring with given hash in range [l,r), or -1 if not found

        Examples:
            >>> drh = DynamicRollingHashMersenneMod("abcabc")
            >>> h = drh.get_hash(0, 3)  # hash of "abc"
            >>> drh.search_hash(3, h, 1)  # find "abc" by hash starting from index 1
            3

        Raises:
            AssertionError: If the length is negative or ``0 <= l <= r <= n``
                does not hold.

        Time Complexity:
            O(1 + max(0, r - l - substring_length + 1) * log(n + 1))

        Space Complexity:
            O(1) auxiliary space
        """
        if r is None: r = self.n
        assert 0 <= l <= r <= self.n
        assert substring_length >= 0
        if substring_length == 0: return l if substring_hash == 0 else -1
        if r - l < substring_length: return -1
        for i in range(r - l - substring_length + 1):
            if self.get_hash(i + l, i + l + substring_length) == substring_hash: return i + l
        return -1


def find_2d_pattern(grid: Sequence[str], pattern: Sequence[str], row_base: int = 972663749, col_base: int = 911382323) -> list[tuple[int, int]]:
    """
    Find all top-left positions where a 2D character pattern appears.

    Args:
        grid: Rectangular text grid.
        pattern: Rectangular pattern grid.
        row_base: Rolling-hash base for the vertical direction, in [1, mod).
        col_base: Rolling-hash base for the horizontal direction, in [1, mod).

    Returns:
        List of exact matching ``(row, column)`` positions in row-major order.
        Horizontal hash candidates are checked against pattern row strings;
        vertical candidates are checked against their row-id sequences.
        Empty grids or zero-width patterns return [].

    Raises:
        ValueError: If ``grid`` or ``pattern`` is not rectangular or either
            base is outside [1, mod).

    Time Complexity:
        O(HW + RC + K_h * C + K_v * R), where H * W is the grid size,
        R * C is the pattern size, and K_h and K_v are the numbers of
        horizontal and vertical hash candidates checked, respectively.

    Space Complexity:
        O(HW)

    Examples:
        >>> find_2d_pattern(['ababc', 'cdcdc'], ['ab', 'cd'])
        [(0, 0), (0, 2)]
    """
    mod = RollingHashMersenneMod.mod
    if not (0 < row_base < mod and 0 < col_base < mod):
        raise ValueError('hash bases must be in [1, mod)')
    h, w = len(grid), len(grid[0]) if grid else 0
    r, c = len(pattern), len(pattern[0]) if pattern else 0
    for row in grid:
        if len(row) != w:
            raise ValueError('grid must be rectangular')
    for row in pattern:
        if len(row) != c:
            raise ValueError('pattern must be rectangular')
    if r == 0 or c == 0 or h < r or w < c:
        return []

    row_ids = {row: i + 1 for i, row in enumerate(pattern)}
    row_patterns: dict[int, dict[str, int]] = {}
    for row, label in row_ids.items():
        value = 0
        for ch in row:
            value = (value * col_base + ord(ch) + 1) % mod
        row_patterns.setdefault(value, {})[row] = label
    pattern_ids = [row_ids[row] for row in pattern]

    columns: list[list[int]] = [[] for _ in range(w - c + 1)]
    col_power = pow(col_base, c, mod)
    for row in grid:
        value = 0
        for ch in row[:c]:
            value = (value * col_base + ord(ch) + 1) % mod
        for j in range(w - c + 1):
            candidates = row_patterns.get(value)
            columns[j].append(candidates.get(row[j:j + c], 0) if candidates is not None else 0)
            if j + c < w:
                value = (value * col_base + ord(row[j + c]) + 1 - (ord(row[j]) + 1) * col_power) % mod

    pattern_hash = 0
    for label in pattern_ids:
        pattern_hash = (pattern_hash * row_base + label) % mod
    row_power = pow(row_base, r, mod)
    matches: list[list[int]] = [[] for _ in range(h - r + 1)]
    for j, column in enumerate(columns):
        value = 0
        for label in column[:r]:
            value = (value * row_base + label) % mod
        for i in range(h - r + 1):
            if value == pattern_hash and column[i:i + r] == pattern_ids:
                matches[i].append(j)
            if i + r < h:
                value = (value * row_base + column[i + r] - column[i] * row_power) % mod
    return [(i, j) for i, row in enumerate(matches) for j in row]


class EditableRollingHash(_RollingHashBase, _SubstringHash):
    """Bidirectional hash of an editable string using an implicit treap.

    Supports the same hashes, concat, lcp, lcs and is_palindrome as the
    fixed-size rolling hashes. Comparisons are subject to hash collisions.
    Lengths and indices always refer to the current text.

    Time Complexity:
        O(n) construction, expected O(log n) edits and range hashes

    Space Complexity:
        O(maximum length reached)

    Examples:
        >>> rh = EditableRollingHash('abc')
        >>> rh.reverse(1, 3)
        >>> rh.insert(1, 'b')
        >>> str(rh)
        'abcb'
        >>> rh.is_palindrome(1, 4)
        True
    """

    def __init__(self, string: str = '', base: int = 911382323) -> None:
        if not 0 < base < self.mod:
            raise ValueError('base must be in [1, mod)')
        self.base = base
        self.n = len(string)
        self.pow = [1]
        for _ in string:
            self.pow.append(self._mul(self.pow[-1], base))

        def merge(x: tuple[int, int], y: tuple[int, int]) -> tuple[int, int]:
            return self._mod(x[0] + self._mul(y[0], self.pow[x[1]])), x[1] + y[1]

        self._tree = ImplicitTreap[tuple[int, int], None](
            merge, (0, 0), lambda _, x: x, lambda _a, _b: None, None
        )
        self._tree.build([(ord(c), 1) for c in string])

    def __len__(self) -> int:
        return self.n

    def __str__(self) -> str:
        return ''.join(chr(c) for c, _ in self._tree.iter())

    def insert(self, i: int, c: str) -> None:
        """Insert one character before position i, allowing i == len(self).

        Time Complexity:
            O(log(n + 2)) expected amortized

        Examples:
            >>> rh = EditableRollingHash('ab')
            >>> rh.insert(1, 'x')
            >>> str(rh)
            'axb'
        """
        if len(c) != 1:
            raise ValueError('expected one character')
        if not 0 <= i <= self.n:
            raise IndexError('insert position out of range')
        if self.n + 1 == len(self.pow):
            self.pow.append(self._mul(self.pow[-1], self.base))
        self._tree.insert(i, (ord(c), 1))
        self.n += 1

    def erase(self, i: int) -> None:
        """Remove the character at position i.

        Time Complexity:
            O(log(n + 1)) expected

        Examples:
            >>> rh = EditableRollingHash('abc')
            >>> rh.erase(1)
            >>> str(rh)
            'ac'
        """
        self._tree.erase(i)
        self.n -= 1

    def set_char(self, i: int, c: str) -> None:
        """Replace one character at position i.

        Time Complexity:
            O(log(n + 1)) expected

        Examples:
            >>> rh = EditableRollingHash('abc')
            >>> rh.set_char(2, 'a')
            >>> str(rh)
            'aba'
        """
        if len(c) != 1:
            raise ValueError('expected one character')
        self.erase(i)
        self.insert(i, c)

    def reverse(self, l: int, r: int) -> None:
        """Reverse [l, r) in place.

        Time Complexity:
            O(log(n + 1)) expected

        Examples:
            >>> rh = EditableRollingHash('abc')
            >>> rh.reverse(0, 2)
            >>> str(rh)
            'bac'
        """
        self._tree.reverse(l, r)

    def move(self, l: int, r: int, dest: int) -> None:
        """Cut [l, r) and insert it before dest in the shortened string.

        Time Complexity:
            O(log(n + 1)) expected

        Examples:
            >>> rh = EditableRollingHash('abcdef')
            >>> rh.move(1, 3, 4)
            >>> str(rh)
            'adefbc'
        """
        if not 0 <= l <= r <= self.n or not 0 <= dest <= self.n - (r - l):
            raise IndexError('invalid move range or destination')
        if l == r or dest == l:
            return
        # Rotate the two adjacent blocks by reversing each, then both.
        a, b, c = (dest, l, r) if dest < l else (l, r, dest + r - l)
        self.reverse(a, b)
        self.reverse(b, c)
        self.reverse(a, c)

    def get_hash(self, l: int, r: int) -> int:
        """Hash the current slice [l, r).

        Time Complexity:
            O(log(n + 1)) expected

        Examples:
            >>> EditableRollingHash('abc').get_hash(1, 2) == ord('b')
            True
        """
        return self._tree.prod(l, r)[0]

    def get_reverse_hash(self, l: int, r: int) -> int:
        """Hash the current slice [l, r) from right to left.

        Time Complexity:
            O(log(n + 1)) expected

        Examples:
            >>> rh = EditableRollingHash('abba')
            >>> rh.get_reverse_hash(0, 2) == rh.get_hash(2, 4)
            True
        """
        return self._tree.prod(l, r, reverse=True)[0]


class RollingHashBinaryField64(_SubstringHash):
    """Bidirectional polynomial hashes of strings or integer sequences over GF(2^64).

    Strings use Unicode code points. Integers use their low 64 bits. The
    first element has exponent zero. Equal-length sequences with a common
    base satisfy H(a XOR b) = H(a) XOR H(b) for elementwise XOR. Compare
    lengths too, since zeros can have no effect. Hash collisions are possible.
    The default base is sampled once per process and shared with the dynamic
    version. Supply an explicit base for reproducible hashes.

    Time Complexity:
        O(n) construction.

    Space Complexity:
        O(n)

    Examples:
        >>> a = RollingHashBinaryField64([3, 5])
        >>> b = RollingHashBinaryField64([2, 6])
        >>> (a.get_hash(0, 2) ^ b.get_hash(0, 2)) == RollingHashBinaryField64([1, 3]).get_hash(0, 2)
        True
        >>> RollingHashBinaryField64('banana').lcp(1, 3)
        3
    """

    _domain = 'binary64'
    _default_base: int | None = None

    def _initialize(self, n: int, base: int | None) -> None:
        if base is None:
            if RollingHashBinaryField64._default_base is None:
                RollingHashBinaryField64._default_base = SystemRandom().randrange(2, 1 << 64)
            base = RollingHashBinaryField64._default_base
        if not 2 <= base <= BinaryField64.mask:
            raise ValueError('expected a base in [2, 2^64)')
        self.base = base
        self.n = n
        self.pow = [1]
        for _ in range(n):
            self.pow.append(BinaryField64.multiply(self.pow[-1], base))

    @staticmethod
    def _value(x: int | str) -> int:
        return ord(x) if isinstance(x, str) else x & BinaryField64.mask

    def _bounds(self, l: int, r: int) -> None:
        if not 0 <= l <= r <= self.n:
            raise IndexError('invalid hash interval')

    def __init__(self, values: str | Sequence[int], base: int | None = None) -> None:
        self._initialize(len(values), base)
        self._suffix = [0]*(self.n+1)
        self._reverse = [0]*(self.n+1)
        mul = BinaryField64.multiply
        for i in range(self.n-1, -1, -1):
            self._suffix[i] = self._value(values[i]) ^ mul(self.base, self._suffix[i+1])
        for i, x in enumerate(values):
            self._reverse[i+1] = self._value(x) ^ mul(self.base, self._reverse[i])

    def get_hash(self, l: int, r: int) -> int:
        """Return the forward hash of [l, r).

        Time Complexity:
            O(1)

        Examples:
            >>> RollingHashBinaryField64([4, 5, 6], base=2).get_hash(0, 2)
            14
        """
        self._bounds(l, r)
        return self._suffix[l] ^ BinaryField64.multiply(self.pow[r-l], self._suffix[r])

    def get_reverse_hash(self, l: int, r: int) -> int:
        """Return the hash of [l, r) read from right to left.

        Time Complexity:
            O(1)

        Examples:
            >>> RollingHashBinaryField64('abc').get_reverse_hash(0, 2) == RollingHashBinaryField64('ba').get_hash(0, 2)
            True
        """
        self._bounds(l, r)
        return self._reverse[r] ^ BinaryField64.multiply(self.pow[r-l], self._reverse[l])

    def concat(self, left: int, right: int, left_length: int) -> int:
        """Combine two hashes with this base, given the left length in [0, n].

        Time Complexity:
            O(1)

        Examples:
            >>> h = RollingHashBinaryField64('abc')
            >>> h.concat(h.get_hash(0, 1), h.get_hash(1, 3), 1) == h.get_hash(0, 3)
            True
        """
        if not 0 <= left_length <= self.n:
            raise ValueError('left length exceeds the power table')
        return (left & BinaryField64.mask) ^ BinaryField64.multiply(self.pow[left_length], right)


class DynamicRollingHashBinaryField64(RollingHashBinaryField64):
    """Bidirectional GF(2^64) hashes with point assignment and range XOR.

    Use the same base as RollingHashBinaryField64 for cross-comparisons.
    Hash collisions are possible.

    Time Complexity:
        O(n) construction and O(log(n+1)) per query or update.
        Common prefix and suffix queries take O(log²(n+1)).

    Space Complexity:
        O(n)

    Examples:
        >>> h = DynamicRollingHashBinaryField64([1, 2, 3])
        >>> h.range_xor(1, 3, 2)
        >>> h.is_palindrome(0, 3)
        True
    """

    def __init__(self, values: str | Sequence[int], base: int | None = None) -> None:
        self._initialize(len(values), base)
        geometric = [0]
        for i in range(self.n):
            geometric.append(geometric[-1] ^ self.pow[i])

        def merge(a: tuple[int, int, int], b: tuple[int, int, int]) -> tuple[int, int, int]:
            if not a[2]:
                return b
            if not b[2]:
                return a
            return self.concat(a[0], b[0], a[2]), self.concat(b[1], a[1], b[2]), a[2]+b[2]

        def apply(mask: int, node: tuple[int, int, int]) -> tuple[int, int, int]:
            if not mask:
                return node
            delta = BinaryField64.multiply(geometric[node[2]], mask)
            return node[0] ^ delta, node[1] ^ delta, node[2]

        self._tree = LazySegmentTree[tuple[int, int, int], int](
            self.n, merge, (0, 0, 0), apply, lambda x, y: x ^ y, 0)
        self._tree.build([(x, x, 1) for x in map(self._value, values)])

    def set(self, i: int, value: int | str) -> None:
        """Assign one integer or character at position i.

        Time Complexity:
            O(log(n+1))

        Examples:
            >>> h = DynamicRollingHashBinaryField64('abc')
            >>> h.set(2, 'a')
            >>> h.is_palindrome(0, 3)
            True
        """
        self._bounds(i, i+1)
        x = self._value(value)
        self._tree.set(i, (x, x, 1))

    def range_xor(self, l: int, r: int, mask: int) -> None:
        """XOR every element in [l, r) with the low 64 bits of mask.

        Time Complexity:
            O(log(n+1))

        Examples:
            >>> h = DynamicRollingHashBinaryField64([3, 7])
            >>> h.range_xor(0, 1, 4)
            >>> h.get_hash(0, 1)
            7
        """
        self._bounds(l, r)
        self._tree.range_apply(l, r, mask & BinaryField64.mask)

    def get_hash(self, l: int, r: int) -> int:
        """Return the forward hash of [l, r).

        Time Complexity:
            O(log(n+1))

        Examples:
            >>> DynamicRollingHashBinaryField64('abc').get_hash(1, 2)
            98
        """
        self._bounds(l, r)
        return self._tree.prod(l, r)[0]

    def get_reverse_hash(self, l: int, r: int) -> int:
        """Return the hash of [l, r) read from right to left.

        Time Complexity:
            O(log(n+1))

        Examples:
            >>> DynamicRollingHashBinaryField64([4, 5], base=2).get_reverse_hash(0, 2)
            13
        """
        self._bounds(l, r)
        return self._tree.prod(l, r)[1]
