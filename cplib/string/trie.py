#!/usr/bin/env python3

from array import array
from collections.abc import Iterator


class Trie:
    """
    Trie for lowercase ASCII strings.

    The structure stores explicit trie edges and node metadata useful for
    prefix queries and tree DP.
    All inserted/query strings must contain only lowercase ``'a'`` through
    ``'z'`` characters.

    Let ``L`` be the total length of inserted words, ``V`` the number of trie
    nodes, and ``A`` the alphabet size.

    Args:
        None.

    Space Complexity:
        ``O(V * A)``.

    Examples:
        >>> trie = Trie()
        >>> _ = trie.insert('abc', 2)
        >>> trie.prefix_count('ab')
        2
    """
    alphabet_size = 26
    alphabet_base = ord('a')

    def __init__(self) -> None:
        """Initialize an empty trie.

        Returns:
            None.

        Time Complexity:
            ``O(A)``.

        Space Complexity:
            ``O(A)``.
        """
        self.trie = [array('i', [-1]) * self.alphabet_size]
        self.parent = array('i', [-1])
        self.parent_char = array('i', [-1])
        self.terminal_count: list[int] = [0]
        self.subtree_count: list[int] = [0]

    @staticmethod
    def _word_bytes(word: str) -> bytes:
        wb = word.encode('ascii')
        if wb and not (wb.isalpha() and wb.islower()):
            raise ValueError('word must contain only lowercase ASCII letters')
        return wb

    def _char_id(self, char: int | str) -> int:
        if isinstance(char, int):
            return char - self.alphabet_base
        return ord(char) - self.alphabet_base

    def _char_from_id(self, char_id: int) -> str:
        return chr(char_id + self.alphabet_base)

    def __len__(self) -> int:
        """Return the number of trie nodes.

        Returns:
            Number of nodes.

        Time Complexity:
            ``O(1)``.
        """
        return len(self.trie)

    def new_node(self, parent: int, char_id: int) -> int:
        """Allocate a trie node with parent metadata.

        This low-level operation does not connect the parent's child edge or
        add word counts. Use insert for ordinary word insertion.

        Args:
            parent: Parent node index.
            char_id: Edge label from parent as an integer in ``[0, A)``.

        Returns:
            New node index.

        Raises:
            IndexError: If parent or char_id is outside its valid range.

        Time Complexity:
            ``O(A)``.

        Examples:
            >>> trie = Trie()
            >>> v = trie.new_node(0, 1)
            >>> trie.restore(v)
            'b'
        """
        if not (0 <= parent < len(self.trie) and 0 <= char_id < self.alphabet_size):
            raise IndexError('parent or char_id is out of range')
        node = len(self.trie)
        self.trie.append(array('i', [-1]) * self.alphabet_size)
        self.parent.append(parent)
        self.parent_char.append(char_id)
        self.terminal_count.append(0)
        self.subtree_count.append(0)
        return node

    def insert(self, word: str, count: int = 1) -> int:
        """Insert a word into the trie.

        Args:
            word: Word to insert.
            count: Non-negative multiplicity to add. Zero creates the path
                without recording an occurrence.

        Returns:
            Terminal node for ``word``.

        Raises:
            ValueError: If count is negative or word is not lowercase ASCII.

        Time Complexity:
            ``O(len(word))``.

        Examples:
            >>> trie = Trie()
            >>> v = trie.insert('abc', 0)
            >>> trie.restore(v), trie.count('abc')
            ('abc', 0)
        """
        if count < 0:
            raise ValueError('count must be non-negative')
        wb = self._word_bytes(word)
        node = 0
        self.subtree_count[0] += count
        for b in wb:
            c = self._char_id(b)
            nxt = self.trie[node][c]
            if nxt == -1:
                nxt = self.new_node(node, c)
                self.trie[node][c] = nxt
            node = nxt
            self.subtree_count[node] += count
        self.terminal_count[node] += count
        return node

    def erase(self, word: str, count: int = 1) -> bool:
        """Remove exactly count copies, preserving allocated nodes and IDs.

        Return False without changes if too few copies exist. Negative
        counts raise ValueError and removing zero copies always succeeds.

        Time Complexity:
            O(len(word) + 1)

        Examples:
            >>> trie = Trie()
            >>> v = trie.insert('abc', 2)
            >>> trie.erase('abc', 3), trie.erase('abc', 2)
            (False, True)
            >>> trie.node('abc') == v and not trie.starts_with('a')
            True
        """
        if count < 0:
            raise ValueError('count must be non-negative')
        node = self.node(word)
        if not count:
            return True
        if node == -1 or self.terminal_count[node] < count:
            return False
        self.terminal_count[node] -= count
        while node != -1:
            self.subtree_count[node] -= count
            node = self.parent[node]
        return True

    def lcp_sum(self, word: str) -> int:
        """Sum common prefix lengths with all stored words, with multiplicity.

        Each nonempty prefix contributes its subtree count.

        Time Complexity:
            O(len(word) + 1)

        Examples:
            >>> trie = Trie()
            >>> _ = trie.insert('abc', 2)
            >>> _ = trie.insert('a')
            >>> trie.lcp_sum('abd')
            5
        """
        wb = self._word_bytes(word)
        node = total = 0
        for b in wb:
            node = self.trie[node][self._char_id(b)]
            if node == -1:
                break
            total += self.subtree_count[node]
        return total

    def node(self, word: str) -> int:
        """Return the node reached by a word or prefix.

        Args:
            word: String to follow from the root.

        Returns:
            Node index, or ``-1`` if the path does not exist.

        Raises:
            ValueError: If word is not lowercase ASCII.

        Time Complexity:
            ``O(len(word))``.

        Examples:
            >>> trie = Trie()
            >>> v = trie.insert('ab')
            >>> trie.node('ab') == v
            True
        """
        node = 0
        wb = self._word_bytes(word)
        for b in wb:
            node = self.trie[node][self._char_id(b)]
            if node == -1:
                return -1
        return node

    def count(self, word: str) -> int:
        """Return the multiplicity of a word.

        Args:
            word: Word to count.

        Returns:
            Number of inserted copies of ``word``.

        Time Complexity:
            ``O(len(word))``.

        Examples:
            >>> trie = Trie()
            >>> _ = trie.insert('a', 3)
            >>> trie.count('a')
            3
        """
        node = self.node(word)
        return 0 if node == -1 else self.terminal_count[node]

    def contains(self, word: str) -> bool:
        """Return whether a word was inserted.

        Args:
            word: Word to check.

        Returns:
            True if ``word`` has positive multiplicity.

        Time Complexity:
            ``O(len(word))``.

        Examples:
            >>> trie = Trie()
            >>> _ = trie.insert('abc')
            >>> trie.contains('ab')
            False
        """
        return self.count(word) > 0

    def starts_with(self, prefix: str) -> bool:
        """Return whether any inserted word has the given prefix.

        Args:
            prefix: Prefix to check.

        Returns:
            True if the prefix path exists and has a terminal descendant.

        Time Complexity:
            ``O(len(prefix))``.

        Examples:
            >>> trie = Trie()
            >>> _ = trie.insert('abc')
            >>> trie.starts_with('ab')
            True
        """
        node = self.node(prefix)
        return node != -1 and self.subtree_count[node] > 0

    def prefix_count(self, prefix: str) -> int:
        """Return the number of inserted words with the given prefix.

        Args:
            prefix: Prefix to count.

        Returns:
            Total multiplicity of words with ``prefix``.

        Time Complexity:
            ``O(len(prefix))``.

        Examples:
            >>> trie = Trie()
            >>> _ = [trie.insert(w) for w in ('abc', 'ab', 'b')]
            >>> trie.prefix_count('ab')
            2
        """
        node = self.node(prefix)
        return 0 if node == -1 else self.subtree_count[node]

    def children(self, node: int) -> Iterator[tuple[int, int]]:
        """Iterate over children of a node.

        Args:
            node: Source node.

        Yields:
            Pairs ``(char_id, child_node)``.

        Raises:
            IndexError: If node is outside the allocated node range.

        Time Complexity:
            ``O(A)``.

        Examples:
            >>> trie = Trie()
            >>> _ = trie.insert('b')
            >>> list(trie.children(0))
            [(1, 1)]
        """
        if not 0 <= node < len(self.trie):
            raise IndexError('node index out of range')
        for char_id, child in enumerate(self.trie[node]):
            if child != -1:
                yield char_id, child

    def dfs_order(self) -> list[int]:
        """Return nodes in preorder DFS order.

        Returns:
            List of node indices.

        Time Complexity:
            ``O(V * A)``.

        Space Complexity:
            ``O(V)``.

        Examples:
            >>> trie = Trie()
            >>> _ = trie.insert('ab')
            >>> trie.dfs_order()
            [0, 1, 2]
        """
        order: list[int] = []
        stack = [0]
        while stack:
            node = stack.pop()
            order.append(node)
            for _, child in reversed(list(self.children(node))):
                stack.append(child)
        return order

    def postorder(self) -> list[int]:
        """Return nodes in postorder.

        Returns:
            List of node indices with children before their parents.

        Time Complexity:
            ``O(V * A)``.

        Space Complexity:
            ``O(V)``.

        Examples:
            >>> trie = Trie()
            >>> _ = trie.insert('ab')
            >>> trie.postorder()
            [2, 1, 0]
        """
        return self.dfs_order()[::-1]

    def restore(self, node: int) -> str:
        """Restore the string represented by a node.

        Args:
            node: Trie node index.

        Returns:
            String on the path from the root to ``node``.

        Raises:
            IndexError: If node is outside the allocated node range.

        Time Complexity:
            ``O(depth(node))``.

        Examples:
            >>> trie = Trie()
            >>> trie.restore(trie.insert('abc'))
            'abc'
        """
        if not 0 <= node < len(self.trie):
            raise IndexError('node index out of range')
        chars: list[str] = []
        while node:
            chars.append(self._char_from_id(self.parent_char[node]))
            node = self.parent[node]
        return ''.join(chars[::-1])

    def rank(self, word: str) -> int:
        """Count stored copies strictly smaller than word, even if absent.

        Time Complexity:
            O(26 * len(word) + 1)

        Examples:
            >>> t = Trie()
            >>> _ = [t.insert(w) for w in ('a', 'a', 'abc', 'b')]
            >>> t.rank('ab'), t.rank('b')
            (2, 3)
        """
        total = node = 0
        for b in self._word_bytes(word):
            total += self.terminal_count[node]
            c = self._char_id(b)
            row = self.trie[node]
            for child in row[:c]:
                if child != -1:
                    total += self.subtree_count[child]
            node = row[c]
            if node == -1:
                break
        return total

    def kth(self, k: int) -> str:
        """Select a zero-based copy in lexical order, raising IndexError if absent.

        Time Complexity:
            O(26 * output length + 1)

        Examples:
            >>> t = Trie()
            >>> _ = [t.insert(w) for w in ('ab', '', 'a', 'a')]
            >>> [t.kth(i) for i in range(4)]
            ['', 'a', 'a', 'ab']
        """
        if not 0 <= k < self.subtree_count[0]:
            raise IndexError('word rank out of range')
        node = 0
        while k >= self.terminal_count[node]:
            k -= self.terminal_count[node]
            for child in self.trie[node]:
                if child == -1:
                    continue
                if k < self.subtree_count[child]:
                    node = child
                    break
                k -= self.subtree_count[child]
        return self.restore(node)

    def lower_bound(self, word: str) -> str | None:
        """Return the least stored word >= word, or None if none exists.

        Time Complexity:
            O(26 * (input length + output length) + 1)

        Examples:
            >>> t = Trie()
            >>> _ = t.insert('abc')
            >>> t.lower_bound('ab')
            'abc'
        """
        k = self.rank(word)
        return self.kth(k) if k < self.subtree_count[0] else None

    def prefix_lengths(self, word: str) -> list[int]:
        """Return lengths of stored prefixes of word, once each, shortest first.

        Time Complexity:
            O(len(word) + 1)

        Examples:
            >>> t = Trie()
            >>> _ = [t.insert(w) for w in ('', 'ab', 'abc', 'abc')]
            >>> t.prefix_lengths('abcd')
            [0, 2, 3]
        """
        lengths = [0] if self.terminal_count[0] else []
        node = 0
        for i, b in enumerate(self._word_bytes(word), 1):
            node = self.trie[node][self._char_id(b)]
            if node == -1:
                break
            if self.terminal_count[node]:
                lengths.append(i)
        return lengths
