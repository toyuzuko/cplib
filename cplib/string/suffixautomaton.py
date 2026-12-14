#!/usr/bin/env python3

"""Online suffix automata with dictionary or compact array transitions."""

from __future__ import annotations

from array import array


class SuffixAutomaton:
    """
    A class implementing suffix automaton for a single string.
    Provides efficient string processing capabilities including substring queries,
    distinct substring counting, and longest common substring computation.

    Attributes:
        next (list[dict[str, int]]): Transition table for each automaton state
        link (list[int]): Suffix link of each state
        length (list[int]): Maximum length represented by each state
        occurrence_count (list[int]): Online terminal counts, before suffix-link
            propagation. Use build_occurrence_counts() for total occurrences.
        last (int): Index of the current terminal state

    Args:
        string: Initial string used to build the automaton.

    Space Complexity:
        - O(n)

    Examples:
        >>> sam = SuffixAutomaton("banana")
        >>> sam.contains("ana")
        True
        >>> sam.count_distinct_substrings()
        15
    """
    def __init__(self, string: str = "") -> None:
        '''
        Initialize SuffixAutomaton with a string.

        Args:
            string (str): Input string to build suffix automaton for

        Returns:
            None.

        Time Complexity:
            - O(len(string)) amortized

        Examples:
            >>> sam = SuffixAutomaton("aba")
            >>> len(sam)
            4
        '''
        self.next: list[dict[str, int]] = [{}]
        self.link: list[int] = [-1]
        self.length: list[int] = [0]
        self.occurrence_count: list[int] = [0]
        self._first_pos: list[int] = [-1]
        self._distinct = 0
        self._bounds: tuple[array[int], array[int], array[int]] | None = None
        self.last = 0
        for char in string:
            self.extend(char)

    def __len__(self) -> int:
        '''
        Return the number of states in the automaton.

        Returns:
            int: Number of states

        Time Complexity:
            - O(1)
        '''
        return len(self.next)

    def extend(self, char: str) -> int:
        """
        Extend the automaton by appending one character.

        Args:
            char (str): A string containing exactly one character.

        Returns:
            int: Index of the new terminal state

        Raises:
            ValueError: If char does not contain exactly one character.

        Time Complexity:
            - O(1) amortized

        Examples:
            >>> sam = SuffixAutomaton()
            >>> sam.extend("a")
            1
        """
        if len(char) != 1:
            raise ValueError('char must contain exactly one character')
        cur = len(self.next)
        self.next.append({})
        self.link.append(0)
        self.length.append(self.length[self.last] + 1)
        self.occurrence_count.append(1)
        self._first_pos.append(self.length[cur] - 1)

        p = self.last
        while p != -1 and char not in self.next[p]:
            self.next[p][char] = cur
            p = self.link[p]

        if p == -1:
            self.link[cur] = 0
        else:
            q = self.next[p][char]
            if self.length[p] + 1 == self.length[q]:
                self.link[cur] = q
            else:
                clone = len(self.next)
                self.next.append(self.next[q].copy())
                self.link.append(self.link[q])
                self.length.append(self.length[p] + 1)
                self.occurrence_count.append(0)
                self._first_pos.append(self._first_pos[q])
                while p != -1 and self.next[p].get(char) == q:
                    self.next[p][char] = clone
                    p = self.link[p]
                self.link[q] = clone
                self.link[cur] = clone

        # Cloning only splits an existing interval. The new substrings are
        # exactly the suffixes longer than the link of the new state.
        self._bounds = None
        self._distinct += self.length[cur] - self.length[self.link[cur]]
        self.last = cur
        return cur

    def transition(self, state: int, char: str) -> int:
        """
        Get the transition destination from a state by one character.

        Args:
            state (int): Source state
            char (str): Transition character

        Returns:
            int: Destination state, or -1 if the transition does not exist

        Raises:
            IndexError: If state is outside the allocated state range.
            ValueError: If char does not contain exactly one character.

        Time Complexity:
            - O(1) average

        Examples:
            >>> sam = SuffixAutomaton("ab")
            >>> sam.transition(0, "a")
            1
        """
        if not 0 <= state < len(self.next):
            raise IndexError('state index out of range')
        if len(char) != 1:
            raise ValueError('char must contain exactly one character')
        return self.next[state].get(char, -1)

    def contains(self, substring: str) -> bool:
        """
        Check whether a substring appears in the built string.

        Args:
            substring (str): Query substring

        Returns:
            bool: True if substring appears, otherwise False

        Time Complexity:
            - O(len(substring)) average

        Examples:
            >>> sam = SuffixAutomaton("banana")
            >>> sam.contains("nan")
            True
        """
        return self._state(substring) != -1

    def count_distinct_substrings(self) -> int:
        """
        Count the number of distinct substrings.

        Returns:
            int: Number of distinct substrings

        Time Complexity:
            - O(1)

        Examples:
            >>> sam = SuffixAutomaton("aba")
            >>> sam.count_distinct_substrings()
            5
        """
        return self._distinct

    def _end_positions(self) -> tuple[array[int], array[int], array[int]]:
        if self._bounds is not None:
            return self._bounds
        # Each non-clone state contributes one prefix end. A state's end
        # positions form a contiguous interval in a suffix-link tree DFS.
        n = len(self.next)
        head = array('i', [-1]) * n
        sibling = array('i', [-1]) * n
        for v in range(1, n):
            p = self.link[v]
            sibling[v] = head[p]
            head[p] = v
        left = array('i', [0]) * n
        right = array('i', [0]) * n
        ends = array('i')
        # Consume the child lists in place and return along suffix links.
        v = 0
        while v != -1:
            child = head[v]
            if child == -1:
                right[v] = len(ends)
                v = self.link[v]
            else:
                head[v] = sibling[child]
                v = child
                left[v] = len(ends)
                if self.occurrence_count[v]:
                    ends.append(self._first_pos[v])
        self._bounds = left, right, ends
        return self._bounds

    def build_occurrence_counts(self) -> list[int]:
        """Return end-position counts for all states. The root count is n.

        Time Complexity:
            O(n)

        Space Complexity:
            O(n)

        Examples:
            >>> sam = SuffixAutomaton("aaa")
            >>> sam.build_occurrence_counts()
            [3, 3, 2, 1]
        """
        left, right, _ = self._end_positions()
        return [r - l for l, r in zip(left, right)]

    def _state(self, pattern: str) -> int:
        v = 0
        for c in pattern:
            v = self.next[v].get(c, -1)
            if v == -1:
                break
        return v

    def count_occurrences(self, pattern: str) -> int:
        """Count overlapping matches. The empty pattern matches n+1 times.

        Time Complexity:
            O(len(pattern) + 1) after O(n) indexing per modified text

        Examples:
            >>> SuffixAutomaton('banana').count_occurrences('ana')
            2
        """
        if not pattern:
            return self.length[self.last] + 1
        v = self._state(pattern)
        if v == -1:
            return 0
        left, right, _ = self._end_positions()
        return right[v] - left[v]

    def occurrences(self, pattern: str, *, ordered: bool = True) -> list[int]:
        """Return match starts in increasing order or, if unordered, DFS order.

        Time Complexity:
            O(m + k log(k + 1)) for k matches after O(n) indexing
            per modified text, or O(m + k) with ordered=False

        Examples:
            >>> SuffixAutomaton('banana').occurrences('ana')
            [1, 3]
        """
        if not pattern:
            return list(range(self.length[self.last] + 1))
        v = self._state(pattern)
        if v == -1:
            return []
        left, right, ends = self._end_positions()
        starts = [ends[i] + 1 - len(pattern) for i in range(left[v], right[v])]
        if ordered:
            starts.sort()
        return starts

    def frequency_histogram(self) -> list[int]:
        """Count distinct nonempty substrings occurring exactly k times at index k.

        Time Complexity:
            O(n)

        Space Complexity:
            O(n)

        Examples:
            >>> SuffixAutomaton('aba').frequency_histogram()
            [0, 4, 1, 0]
        """
        left, right, _ = self._end_positions()
        result = [0] * (self.length[self.last] + 1)
        for v in range(1, len(self.next)):
            result[right[v] - left[v]] += self.length[v] - self.length[self.link[v]]
        return result

    def longest_common_substring(self, other: str) -> tuple[str, int, int, int, int]:
        """
        Find the longest common substring with another string.

        Args:
            other (str): String to compare against

        Returns:
            tuple[str, int, int, int, int]: A tuple containing:
                - The longest common substring
                - Start position in the source string
                - End position in the source string
                - Start position in the other string
                - End position in the other string

        Time Complexity:
            - O(len(other)) average

        Examples:
            >>> sam = SuffixAutomaton("banana")
            >>> sam.longest_common_substring("ananas")
            ('anana', 1, 6, 0, 5)
        """
        state = 0
        length = 0
        best_len = 0
        best_other_r = 0
        best_state = 0

        for i, char in enumerate(other):
            while state != 0 and char not in self.next[state]:
                state = self.link[state]
                length = self.length[state]
            nxt = self.next[state].get(char)
            if nxt is None:
                state = 0
                length = 0
                continue
            state = nxt
            length += 1
            if length > best_len:
                best_len = length
                best_other_r = i + 1
                best_state = state

        if best_len == 0:
            return ("", 0, 0, 0, 0)

        other_l = best_other_r - best_len
        self_r = self.first_pos(best_state) + 1
        self_l = self_r - best_len
        return (other[other_l:best_other_r], self_l, self_r, other_l, best_other_r)

    def first_pos(self, state: int) -> int:
        """
        Return one end position of substrings represented by a state.

        Args:
            state (int): Target state

        Returns:
            int: One end position in the source string, or -1 for the root.

        Raises:
            IndexError: If state is outside the allocated state range.

        Time Complexity:
            - O(1)

        Examples:
            >>> sam = SuffixAutomaton("banana")
            >>> sam.first_pos(sam.transition(0, "b"))
            0
        """
        if not 0 <= state < len(self.next):
            raise IndexError('state index out of range')
        return self._first_pos[state]


def count_distinct_substrings(input_string: str) -> int:
    """
    Calculate the number of distinct substrings in a given string.

    Args:
        input_string (str): Input string

    Returns:
        int: Number of distinct substrings

    Time Complexity:
        - O(len(input_string)) amortized

    Space Complexity:
        - O(len(input_string))

    Examples:
        >>> count_distinct_substrings("banana")
        15
    """
    return SuffixAutomaton(input_string).count_distinct_substrings()


class CompactSuffixAutomaton:
    """
    Memory-efficient suffix automaton for substring queries.

    Transitions are stored as linked arrays instead of one dictionary per state.
    This is useful when the source string is large and the main operation is
    ``contains`` rather than enumerating transitions.

    Args:
        string: Initial string used to build the automaton.

    Space Complexity:
        O(number of states + number of transitions).

    Examples:
        >>> CompactSuffixAutomaton('abracadabra').contains('cad')
        True
    """
    def __init__(self, string: str = '') -> None:
        """
        Initialize the automaton.

        Args:
            string: Input string to build from.

        Returns:
            None.

        Time Complexity:
            O(len(string) * A) in the worst case, where ``A`` is the maximum
            out-degree scanned by a transition lookup.
        """
        self.length = array('i', [0])
        self.link = array('i', [-1])
        self.head = array('i', [-1])
        self.to = array('i')
        self.char = array('i')
        self.next = array('i')
        self.last = 0
        for ch in string:
            self.extend(ch)

    def __len__(self) -> int:
        """
        Return the number of states.

        Returns:
            Number of states.

        Time Complexity:
            O(1)
        """
        return len(self.length)

    def _new_state(self, length: int, link: int = 0) -> int:
        state = len(self.length)
        self.length.append(length)
        self.link.append(link)
        self.head.append(-1)
        return state

    def _find_edge(self, state: int, c: int) -> int:
        edge = self.head[state]
        while edge != -1:
            if self.char[edge] == c:
                return edge
            edge = self.next[edge]
        return -1

    def _add_edge(self, state: int, c: int, dest: int) -> None:
        self.char.append(c)
        self.to.append(dest)
        self.next.append(self.head[state])
        self.head[state] = len(self.to) - 1

    def _copy_transitions(self, src: int, dst: int) -> None:
        edge = self.head[src]
        while edge != -1:
            self._add_edge(dst, self.char[edge], self.to[edge])
            edge = self.next[edge]

    def transition(self, state: int, char: str | int) -> int:
        """
        Get the transition destination from a state by one character.

        Args:
            state: Source state.
            char: A single character or its Unicode code point in [0, 0x10ffff].

        Returns:
            Destination state, or ``-1`` if the transition does not exist.

        Raises:
            IndexError: If state is outside the allocated state range.
            ValueError: If char is not one character or a valid code point.

        Time Complexity:
            O(out-degree of ``state``).

        Examples:
            >>> CompactSuffixAutomaton('abc').transition(0, 'd')
            -1
        """
        if not 0 <= state < len(self.length):
            raise IndexError('state index out of range')
        if isinstance(char, str) and len(char) != 1:
            raise ValueError('char must contain exactly one character')
        c = ord(char) if isinstance(char, str) else char
        if not 0 <= c <= 0x10ffff:
            raise ValueError('code point must be within [0, 0x10ffff]')
        edge = self._find_edge(state, c)
        return -1 if edge == -1 else self.to[edge]

    def extend(self, char: str | int) -> int:
        """
        Extend the automaton by appending one character.

        Args:
            char: A single character or its Unicode code point in [0, 0x10ffff].

        Returns:
            Index of the new terminal state.

        Raises:
            ValueError: If char is not one character or a valid code point.

        Time Complexity:
            O(A) amortized in typical small-alphabet use, where ``A`` is the
            maximum scanned out-degree.

        Examples:
            >>> sam = CompactSuffixAutomaton()
            >>> sam.extend(ord('a'))
            1
        """
        if isinstance(char, str) and len(char) != 1:
            raise ValueError('char must contain exactly one character')
        c = ord(char) if isinstance(char, str) else char
        if not 0 <= c <= 0x10ffff:
            raise ValueError('code point must be within [0, 0x10ffff]')
        cur = self._new_state(self.length[self.last] + 1)
        p = self.last
        while p != -1 and self._find_edge(p, c) == -1:
            self._add_edge(p, c, cur)
            p = self.link[p]

        if p == -1:
            self.link[cur] = 0
        else:
            q = self.to[self._find_edge(p, c)]
            if self.length[p] + 1 == self.length[q]:
                self.link[cur] = q
            else:
                clone = self._new_state(self.length[p] + 1, self.link[q])
                self._copy_transitions(q, clone)
                while p != -1:
                    edge = self._find_edge(p, c)
                    if edge == -1 or self.to[edge] != q:
                        break
                    self.to[edge] = clone
                    p = self.link[p]
                self.link[q] = clone
                self.link[cur] = clone

        self.last = cur
        return cur

    def contains(self, substring: str) -> bool:
        """
        Check whether a substring appears in the built string.

        Args:
            substring: Query substring.

        Returns:
            True if ``substring`` appears, otherwise False.

        Time Complexity:
            O(len(substring) * A), where ``A`` is the maximum scanned out-degree.

        Examples:
            >>> CompactSuffixAutomaton('banana').contains('naa')
            False
        """
        state = 0
        for ch in substring:
            state = self.transition(state, ch)
            if state == -1:
                return False
        return True
