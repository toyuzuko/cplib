#!/usr/bin/env python3

"""Path counting on finite automata with grouped transitions."""

from collections import Counter
from collections.abc import Iterable, Iterator, Sequence

from cplib.mathematics.matrix import MatrixMod
from cplib.mathematics.polynomial import FormalPowerSeriesMod
from cplib.mathematics.recurrence import extrapolate_linear_recurrence
from cplib.string.automaton import AhoCorasick


class AutomatonDP:
    """Group letters with the same destination for counting accepted strings.

    Supply one row per state, one destination per possible letter. Use -1 to
    reject a transition. Repeated destinations are counted with multiplicity.
    For a complete AhoCorasick automaton on a-z, pass its built trie.

    Time Complexity:
        O(input size) expected

    Space Complexity:
        O(V + E) for V states and E grouped transitions

    Examples:
        >>> dp = AutomatonDP([[0, 1], [0, -1]])  # no consecutive ones
        >>> dp.counts(4)
        [5, 3]
    """

    class _TransitionMatrix(MatrixMod):
        """Isolate the modulus from matrices owned by the caller."""

    def __init__(self, transitions: Sequence[Iterable[int]]) -> None:
        self.n = len(transitions)
        self.edges: list[list[tuple[int, int]]] = []
        for row in transitions:
            counts = Counter(row)
            counts.pop(-1, None)
            if any(v < 0 or v >= self.n for v in counts):
                raise IndexError('transition destination out of range')
            self.edges.append(list(counts.items()))

    def transition_matrix(self) -> list[list[int]]:
        """Return integer multiplicities M[dest][source] for column-vector DP.

        Time Complexity:
            O(V²)

        Examples:
            >>> AutomatonDP([[0, 1, 1], [0, -1, -1]]).transition_matrix()
            [[1, 1], [2, 0]]
        """
        matrix = [[0] * self.n for _ in self.edges]
        for v, row in enumerate(self.edges):
            for dest, count in row:
                matrix[dest][v] = count
        return matrix

    def _validate(self, length: int, mod: int, start: int) -> None:
        if length < 0 or mod <= 0:
            raise ValueError('expected nonnegative length and positive modulus')
        if not 0 <= start < self.n:
            raise IndexError('start state out of range')

    def counts(self, length: int, mod: int = 998244353, *, start: int = 0, power: bool = False) -> list[int]:
        """Count length-step walks from start ending at each state modulo mod.

        Use power=True for very long walks on small automata.

        Time Complexity:
            O(V + length * (V + E)), or O(V³ log(length + 1) + V²) with power

        Space Complexity:
            O(V), or O(V²) with power

        Examples:
            >>> AutomatonDP([[0, 0]]).counts(100, 1000, power=True)
            [376]
        """
        self._validate(length, mod, start)
        dp = [0] * self.n
        dp[start] = 1 % mod
        if power and length > self.n:
            AutomatonDP._TransitionMatrix.set_mod(mod)
            matrix = AutomatonDP._TransitionMatrix(self.n, self.n, self.transition_matrix())
            return matrix.pow_vec(length, dp)
        for _ in range(length):
            dp = self._advance(dp, mod)
        return dp

    def _advance(self, dp: list[int], mod: int) -> list[int]:
        nxt = [0] * self.n
        for v, ways in enumerate(dp):
            if ways:
                for dest, count in self.edges[v]:
                    nxt[dest] += ways * count
        return [ways % mod for ways in nxt]

    def count_total(self, length: int, mod: int = 998244353, *, start: int = 0, power: bool = False) -> int:
        """Count walks to all states combined.

        With power=True, long walks can use a bounded recurrence when
        mod matches the current prime FPS modulus. Other moduli use counts.
        Neither the FPS nor the public matrix modulus is changed.

        Time Complexity:
            O(V(V + E) + M(V) log(length+2)) with a recurrence, otherwise as for counts.

        Examples:
            >>> AutomatonDP([[0, 1], [0, -1]]).count_total(4, power=True)
            8
        """
        self._validate(length, mod, start)
        if power and length > 2*self.n and mod == FormalPowerSeriesMod.get_mod():
            try:
                FormalPowerSeriesMod.get_prime_mod()
            except ValueError:
                pass
            else:
                def totals() -> Iterator[int]:
                    dp = [0] * self.n
                    dp[start] = 1
                    while True:
                        yield sum(dp) % mod
                        dp = self._advance(dp, mod)

                return extrapolate_linear_recurrence(totals(), length, order_bound=self.n)
        return sum(self.counts(length, mod, start=start, power=power)) % mod

    def count_covering(self, length: int, masks: Sequence[int], bits: int,
                       mod: int = 998244353, *, start: int = 0) -> int:
        """Count walks whose visited state masks cover all bits, including start.

        Supply one mask per state, using bits numbered 0 through bits-1.
        Intended for a small number of required features.

        Time Complexity:
            O((V + length * (V + E)) * 2^bits)

        Space Complexity:
            O(V * 2^bits)

        Examples:
            >>> dp = AutomatonDP([[0, 1], [0, 1]])
            >>> dp.count_covering(3, [0, 1], 1)
            7
        """
        self._validate(length, mod, start)
        if bits < 0 or len(masks) != self.n or any(m < 0 or m.bit_length() > bits for m in masks):
            raise ValueError('expected one valid mask per state')
        size = 1 << bits
        dp = [[0] * size for _ in self.edges]
        dp[start][masks[start]] = 1
        for _ in range(length):
            nxt = [[0] * size for _ in self.edges]
            for v, row in enumerate(dp):
                for mask, ways in enumerate(row):
                    if ways:
                        for dest, count in self.edges[v]:
                            new = mask | masks[dest]
                            nxt[dest][new] = (nxt[dest][new] + ways * count) % mod
            dp = nxt
        return sum(row[-1] for row in dp) % mod


def count_avoiding(length: int, patterns: Iterable[str], alphabet: str, mod: int = 998244353,
                   *, power: bool = False) -> int:
    """Count strings avoiding all given lowercase ASCII patterns modulo mod.

    Letters of alphabet must be distinct and lowercase ASCII. Missing
    letters in a pattern make that pattern irrelevant. An empty pattern
    forbids every string, including the empty string. Only reachable safe
    states are kept. Choose power=True for large lengths and small V.

    Time Complexity:
        O(L + length * (V + E)) or O(L + V³ log(length + 1) + V²)
        with power, for total pattern size L and V safe states with E grouped edges

    Space Complexity:
        O(L + V), or O(L + V²) with power

    Examples:
        >>> count_avoiding(4, ['aa'], 'ab')
        8
        >>> count_avoiding(20, ['aa'], 'ab', power=True)
        17711
    """
    if length < 0 or mod <= 0:
        raise ValueError('expected nonnegative length and positive modulus')
    if len(set(alphabet)) != len(alphabet) or any(not 'a' <= c <= 'z' for c in alphabet):
        raise ValueError('expected distinct lowercase ASCII letters')
    ac = AhoCorasick()
    for pattern in patterns:
        ac.insert(pattern)
    ac.build()
    if ac.has_match(0):
        return 0
    ids = {0: 0}
    order = [0]
    rows: list[list[int]] = []
    for state in order:
        row: list[int] = []
        for c in alphabet:
            v = ac.transition(state, c)
            if ac.has_match(v):
                continue
            if v not in ids:
                ids[v] = len(order)
                order.append(v)
            row.append(ids[v])
        rows.append(row)
    return AutomatonDP(rows).count_total(length, mod, power=power)
