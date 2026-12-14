#!/usr/bin/env python3

"""Deterministic automata for matching substrings and subsequences."""

from __future__ import annotations

from array import array
from collections.abc import Iterator, Sequence


def prefix_function(pattern: Sequence[object]) -> list[int]:
    """Return KMP border lengths for all nonempty prefixes.

    pi[i] is the longest proper prefix of pattern[:i+1] that is also
    its suffix. Only equality and random access are required.

    Time Complexity:
        O(m)

    Space Complexity:
        O(m)

    Examples:
        >>> prefix_function('ababaca')
        [0, 0, 1, 2, 3, 0, 1]
        >>> prefix_function([4, 4, 4])
        [0, 1, 2]
    """
    pi = [0] * len(pattern)
    j = 0
    for i in range(1, len(pattern)):
        while j and pattern[i] != pattern[j]:
            j = pi[j - 1]
        if pattern[i] == pattern[j]:
            j += 1
        pi[i] = j
    return pi


class AhoCorasick:
    """
    Aho-Corasick automaton for multi-pattern matching on lowercase ASCII.

    The trie stores inserted patterns, ``build`` adds failure links, and
    ``search`` streams all matched patterns together with their start indices.
    All inserted patterns and searched texts must contain only lowercase
    ``'a'`` through ``'z'`` characters.

    Let ``L`` be the total length of inserted patterns, ``V`` the number of
    trie nodes, ``P`` the number of patterns and ``A = 26``. After building,
    trie[v][i] is the transition for letter i (0 = 'a'). Use match_ids(v)
    to follow output links without copying matches into each state.

    Args:
        None.

    Space Complexity:
        ``O(L + V * A + P)``.

    Examples:
        >>> ac = AhoCorasick()
        >>> _ = ac.insert('he')
        >>> _ = ac.insert('she')
        >>> ac.build()
        >>> list(ac.search('ushers'))
        [('she', 1), ('he', 2)]
    """
    alphabet_size = 26
    alphabet_base = ord('a')

    def __init__(self) -> None:
        """Initialize the empty automaton.

        Returns:
            None.

        Time Complexity:
            ``O(A)``.

        Space Complexity:
            ``O(A)``.
        """
        self.trie = [array('i', [-1]) * self.alphabet_size]
        self.fail = array('i', [0])
        self.par  = array('i', [-1])
        self._terminal: list[array[int]] = [array('i')]
        self._output: list[array[int]] | None = None
        self._exit = array('i', [-1])
        self._order = array('i')
        self.word_pool = bytearray()
        self.word_start = array('i')
        self.word_len   = array('i')
        self.built = False

    def _char_id(self, char: int | str) -> int:
        if isinstance(char, int):
            return char - self.alphabet_base
        return ord(char) - self.alphabet_base

    def insert(self, word: str) -> int:
        """
        Insert a lowercase ASCII pattern into the trie.

        Args:
            word: Pattern to insert. The empty pattern matches every position,
                including the start and end of the text.

        Returns:
            The terminal trie node for ``word``. Pattern ids used by
            search_ids are assigned separately in insertion order, starting
            at zero. Duplicate insertions receive separate pattern ids.

        Raises:
            RuntimeError: If build has already been called.
            ValueError: If word contains a character outside 'a' through 'z'.

        Time Complexity:
            ``O(len(word))``.

        Space Complexity:
            ``O(len(word) * A)`` in the worst case for newly added trie nodes,
            plus ``O(len(word))`` for stored pattern bytes.

        Examples:
            >>> ac = AhoCorasick()
            >>> ac.insert('he') == ac.insert('he')
            True
        """
        if self.built:
            raise RuntimeError('cannot insert after build')
        node = 0
        wb = word.encode('ascii')
        if wb and not (wb.isalpha() and wb.islower()):
            raise ValueError('word must contain only lowercase ASCII letters')
        for b in wb:
            c = self._char_id(b)
            if self.trie[node][c] == -1:
                self.trie[node][c] = len(self.trie)
                self.trie.append(array('i', [-1]) * self.alphabet_size)
                self.fail.append(0)
                self.par.append(node)
                self._terminal.append(array('i'))
                self._exit.append(-1)
            node = self.trie[node][c]
        idx = len(self.word_start)
        self.word_start.append(len(self.word_pool))
        self.word_len.append(len(wb))
        self.word_pool.extend(wb)
        self._terminal[node].append(idx)
        return node

    def build(self) -> None:
        """Complete transitions and build failure and output links once.

        Time Complexity:
            O(V * A)

        Space Complexity:
            O(V)

        Examples:
            >>> ac = AhoCorasick()
            >>> v = ac.insert('aa')
            >>> ac.build()
            >>> ac.trie[v][0] == v
            True
        """
        if self.built:
            return
        # Retain the BFS queue for reverse propagation in count_occurrences.
        order = self._order
        for c, child in enumerate(self.trie[0]):
            if child == -1:
                self.trie[0][c] = 0
            else:
                order.append(child)
        for v in order:
            f = self.fail[v]
            self._exit[v] = f if self._terminal[f] else self._exit[f]
            fallback = self.trie[f]
            for c, child in enumerate(self.trie[v]):
                if child == -1:
                    self.trie[v][c] = fallback[c]
                else:
                    self.fail[child] = fallback[c]
                    order.append(child)
        self.built = True

    @property
    def output(self) -> list[array[int]]:
        """Return the legacy output table, materializing inherited IDs on demand.

        Before build this contains only direct terminals. After build the first
        access takes O(V + Z) time and space for Z matches across all states.
        Use match_ids for individual states.

        Examples:
            >>> ac = AhoCorasick()
            >>> a, ba = ac.insert('a'), ac.insert('ba')
            >>> ac.build()
            >>> list(ac.output[ba])
            [1, 0]
        """
        if not self.built:
            return self._terminal
        if self._output is None:
            rows = [ids[:] for ids in self._terminal]
            for v in self._order:
                rows[v].extend(rows[self.fail[v]])
            self._output = rows
        return self._output

    def transition(self, state: int, char: str) -> int:
        """Read one lowercase ASCII letter, starting at state 0 for empty text.

        Time Complexity:
            O(1) after build, called automatically if needed.

        Examples:
            >>> ac = AhoCorasick()
            >>> v = ac.insert('ab')
            >>> ac.transition(v, 'a') == ac.transition(0, 'a')
            True
        """
        if not 0 <= state < len(self.trie):
            raise IndexError('state index out of range')
        if len(char) != 1 or not 'a' <= char <= 'z':
            raise ValueError('expected one lowercase ASCII letter')
        if not self.built:
            self.build()
        return self.trie[state][self._char_id(char)]

    def has_match(self, state: int) -> bool:
        """Test whether any pattern ends at this state, including suffix matches.

        Time Complexity:
            O(1) after automatic build

        Examples:
            >>> ac = AhoCorasick()
            >>> _ = ac.insert('a')
            >>> ac.has_match(ac.transition(0, 'a'))
            True
        """
        if not 0 <= state < len(self.trie):
            raise IndexError('state index out of range')
        if not self.built:
            self.build()
        return bool(self._terminal[state]) or self._exit[state] != -1

    def match_ids(self, state: int) -> Iterator[int]:
        """Yield IDs ending here, longest first, breaking ties by insertion order.

        Time Complexity:
            O(1 + matches) after automatic build.

        Space Complexity:
            O(1)

        Examples:
            >>> ac = AhoCorasick()
            >>> a, ba = ac.insert('a'), ac.insert('ba')
            >>> list(ac.match_ids(ba))
            [1, 0]
        """
        if not 0 <= state < len(self.trie):
            raise IndexError('state index out of range')
        if not self.built:
            self.build()
        while state != -1:
            yield from self._terminal[state]
            state = self._exit[state]

    def _states(self, text: str) -> Iterator[int]:
        if not self.built:
            self.build()
        node = 0
        yield node
        for char in text:
            c = self._char_id(char)
            if not 0 <= c < self.alphabet_size:
                raise ValueError('text must contain only lowercase ASCII letters')
            node = self.trie[node][c]
            yield node

    def count_occurrences(self, text: str) -> list[int]:
        """Count overlapping occurrences per inserted ID without listing matches.

        Empty patterns occur at all len(text) + 1 boundaries. Repeated calls
        scan independent texts.

        Time Complexity:
            O(len(text) + V + P) after automatic build.

        Space Complexity:
            O(V + P)

        Examples:
            >>> ac = AhoCorasick()
            >>> _ = [ac.insert(w) for w in ('aa', 'a', 'aa', '')]
            >>> ac.count_occurrences('aaa')
            [2, 3, 2, 4]
        """
        visits = [0] * len(self.trie)
        for v in self._states(text):
            visits[v] += 1
        # Each visit also matches every suffix along the failure path.
        for v in reversed(self._order):
            visits[self.fail[v]] += visits[v]
        counts = [0] * len(self.word_len)
        for v, ids in enumerate(self._terminal):
            for j in ids:
                counts[j] = visits[v]
        return counts

    def _word_at(self, idx: int) -> str:
        """Return the stored pattern by id.

        Time Complexity:
            ``O(pattern length)``.

        Space Complexity:
            ``O(pattern length)`` for the decoded string.
        """
        s = self.word_start[idx]
        e = s + self.word_len[idx]
        return self.word_pool[s:e].decode('ascii')

    def search_ids(self, text: str) -> Iterator[tuple[int, int]]:
        """
        Yield all matched pattern ids in ``text``.

        Args:
            text: Lowercase ASCII text to scan.

        Yields:
            Pairs ``(pattern_id, start_index)`` for each match.

        Let ``R`` be the number of reported matches.

        Raises:
            ValueError: If text contains a character outside 'a' through 'z'.

        Time Complexity:
            ``O(len(text) + R)`` after build. The first search also builds
            failure links if needed.

        Space Complexity:
            ``O(1)`` besides the yielded output.

        Examples:
            >>> ac = AhoCorasick()
            >>> _ = ac.insert('aa')
            >>> list(ac.search_ids('aaa'))
            [(0, 0), (0, 1)]
        """
        for end, node in enumerate(self._states(text)):
            for j in self.match_ids(node):
                yield j, end - self.word_len[j]

    def search(self, text: str) -> Iterator[tuple[str, int]]:
        """
        Yield all matches of the inserted patterns in ``text``.

        Args:
            text: Lowercase ASCII text to scan.

        Yields:
            Pairs ``(pattern, start_index)`` for each match.

        Let ``R`` be the number of reported matches and ``M`` the total length
        of reported pattern strings decoded for output.

        Time Complexity:
            ``O(len(text) + R + M)``.

        Space Complexity:
            ``O(max matched pattern length)`` for each yielded decoded string.

        Examples:
            >>> ac = AhoCorasick()
            >>> _ = ac.insert('ab')
            >>> list(ac.search('bab'))
            [('ab', 1)]
        """
        for j, start in self.search_ids(text):
            yield self._word_at(j), start


class KMPAutomaton:
    """Match a single pattern with constant-time transitions, including overlaps.

    State i means the longest matching prefix has length i. Start at 0.
    Reaching len(pattern) reports a match. The empty pattern matches at
    every boundary. next[c][i] stores transitions for characters in the
    pattern, and all other characters reset the state to zero.

    Time Complexity:
        O(m * (sigma + 1)) for m characters and sigma distinct letters

    Space Complexity:
        O(m * (sigma + 1))

    Examples:
        >>> ac = KMPAutomaton('aba')
        >>> state = 0
        >>> for c in 'ababa':
        ...     state = ac.transition(state, c)
        ...     print(state)
        1
        2
        3
        2
        3
    """

    def __init__(self, pattern: str) -> None:
        self.n = len(pattern)
        pi = prefix_function(pattern)
        self.next: dict[str, array[int]] = {}
        for c in dict.fromkeys(pattern):
            column = array('i', [0]) * (self.n + 1)
            for i, char in enumerate(pattern):
                if char == c:
                    column[i] = i + 1
                elif i:
                    column[i] = column[pi[i - 1]]
            column[self.n] = column[pi[-1]]
            self.next[c] = column

    def transition(self, state: int, char: str) -> int:
        """Consume one character, also allowing transitions from the final state.

        Time Complexity:
            O(1) expected

        Examples:
            >>> KMPAutomaton('aaa').transition(3, 'a')
            3
        """
        if not 0 <= state <= self.n:
            raise IndexError('state index out of range')
        if len(char) != 1:
            raise ValueError('expected one character')
        column = self.next.get(char)
        return 0 if column is None else column[state]


class SubsequenceAutomaton:
    """Index a fixed string for subsequence queries over a small alphabet.

    State i is the first unused position. next[c][i] is one past the
    first occurrence of c at or after i, or -1 if missing. Only letters
    present in the text have columns. All states 0 through n accept.

    Time Complexity:
        O(n * (sigma + 1)) for sigma distinct text characters

    Space Complexity:
        O(n * sigma + 1) entries, plus O(n) optional integer
        counts that may each have O(n) bits without a limit

    Examples:
        >>> ac = SubsequenceAutomaton('banana')
        >>> ac.contains('bnn'), ac.contains('nab')
        (True, False)
    """

    def __init__(self, text: str) -> None:
        self.n = len(text)
        self._text = text
        self._counts: list[int] = []
        self._cap: int | None = None
        self.next: dict[str, array[int]] = {}
        for c in sorted(set(text)):
            column = array('i', [-1]) * (self.n + 1)
            end = -1
            for i in range(self.n - 1, -1, -1):
                if text[i] == c:
                    end = i + 1
                column[i] = end
            self.next[c] = column

    def transition(self, state: int, char: str) -> int:
        """Consume the earliest available char, returning the new state or -1.

        Time Complexity:
            O(1) expected

        Examples:
            >>> ac = SubsequenceAutomaton('banana')
            >>> ac.transition(2, 'a'), ac.transition(6, 'a')
            (4, -1)
        """
        if not 0 <= state <= self.n:
            raise IndexError('state index out of range')
        if len(char) != 1:
            raise ValueError('expected one character')
        column = self.next.get(char)
        return -1 if column is None else column[state]

    def contains(self, pattern: str, l: int = 0, r: int | None = None) -> bool:
        """Test whether pattern is a subsequence of text[l:r].

        Time Complexity:
            O(len(pattern) + 1) expected

        Examples:
            >>> ac = SubsequenceAutomaton('banana')
            >>> ac.contains('aa', 1, 4), ac.contains('aa', 2, 4)
            (True, False)
        """
        if r is None:
            r = self.n
        if not 0 <= l <= r <= self.n:
            raise IndexError('invalid subsequence range')
        for c in pattern:
            l = self.transition(l, c)
            if l == -1 or l > r:
                return False
        return True

    def _suffix_counts(self, cap: int | None) -> list[int]:
        # Count nonempty continuations by their unique earliest first match.
        # Retain only the previous contribution for each letter. Saturate
        # once the total reaches cap, since counts grow towards the left.
        if self._counts and (self._cap is None or (cap is not None and cap <= self._cap)):
            return self._counts
        dp = [0] * (self.n + 1)
        last: dict[str, int] = {}
        total = 0
        for i in range(self.n - 1, -1, -1):
            c = self._text[i]
            if cap is None or total < cap:
                ways = total + 1
                total += ways - last.get(c, 0)
                last[c] = ways
                if cap is not None and total >= cap:
                    total = cap
            dp[i] = total
        self._counts, self._cap = dp, cap
        return dp

    def count_distinct_subsequences(self, limit: int | None = None) -> int:
        """Count distinct nonempty subsequences, optionally capped at limit.

        Exact counts may require O(n) bits each. Use a cap for long strings.

        Time Complexity:
            O(n) arithmetic operations on a cache miss

        Examples:
            >>> SubsequenceAutomaton('aba').count_distinct_subsequences()
            6
        """
        if limit is not None and limit < 0:
            raise ValueError('limit must be nonnegative')
        count = self._suffix_counts(limit)[0]
        return count if limit is None else min(count, limit)

    def kth_subsequence(self, k: int) -> str:
        """Select distinct nonempty subsequence k in zero-based lexical order.

        Counts are capped at k+1. Invalid ranks raise IndexError.

        Time Complexity:
            O(n + sigma * output length) arithmetic operations

        Examples:
            >>> ac = SubsequenceAutomaton('aba')
            >>> [ac.kth_subsequence(k) for k in range(6)]
            ['a', 'aa', 'ab', 'aba', 'b', 'ba']
        """
        if k < 0:
            raise IndexError('subsequence rank out of range')
        dp = self._suffix_counts(k + 1)
        if k >= dp[0]:
            raise IndexError('subsequence rank out of range')
        state = 0
        result: list[str] = []
        while k >= 0:
            for c, column in self.next.items():
                end = column[state]
                if end == -1:
                    continue
                if k <= dp[end]:
                    result.append(c)
                    state = end
                    k -= 1
                    break
                k -= dp[end] + 1
        return ''.join(result)

    def subsequence_rank(self, word: str, limit: int | None = None) -> int:
        """Return the zero-based distinct rank, or -1 for empty or missing words.

        Supply limit to cap both the answer and the cached counts for long texts.

        Time Complexity:
            O(sigma * len(word)) after O(n) integer operations

        Examples:
            >>> SubsequenceAutomaton('aba').subsequence_rank('ba')
            5
            >>> SubsequenceAutomaton('aba').subsequence_rank('ba', limit=4)
            4
        """
        if limit is not None and limit < 0:
            raise ValueError('limit must be nonnegative')
        if not word or not self.contains(word):
            return -1
        dp = self._suffix_counts(limit)
        rank = state = 0
        for c in word:
            for letter, column in self.next.items():
                if letter == c:
                    state = column[state]
                    break
                end = column[state]
                if end != -1:
                    rank += 1 + dp[end]
            rank += 1
            if limit is not None and rank > limit:
                return limit
        return rank - 1
