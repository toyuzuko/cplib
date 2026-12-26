"""Exact search on finite acyclic games."""

from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable, Iterator
from math import inf
from typing import Generic, NamedTuple, TypeVar


StateT = TypeVar('StateT', bound=Hashable)
MoveT = TypeVar('MoveT')
_PositionT = TypeVar('_PositionT')
_ActionT = TypeVar('_ActionT')


def grundy_number(state: StateT, successors: Callable[[StateT], Iterable[StateT]]) -> int:
    """Compute a normal-play Grundy number by memoized postorder traversal.

    Args:
        state: Hashable initial position.
        successors: Generate the children of an impartial position.

    Returns:
        Smallest missing child value, zero for a sink.

    Raises:
        ValueError: If a reachable cycle is found.

    Time Complexity:
        Expected O(n + m) for n reachable states and m moves.

    Space Complexity:
        O(n + m)

    Examples:
        >>> grundy_number(5, lambda n: range(max(0, n - 2), n))
        2
    """
    values: dict[StateT, int] = {}
    active = {state}
    stack: list[tuple[StateT, Iterator[StateT], set[int]]] = [(state, iter(successors(state)), set())]
    while stack:
        v, children, used = stack[-1]
        for w in children:
            if w in values:
                used.add(values[w])
            elif w in active:
                raise ValueError('Grundy numbers require an acyclic game')
            else:
                active.add(w)
                stack.append((w, iter(successors(w)), set()))
                break
        else:
            mex = 0
            while mex in used:
                mex += 1
            values[v] = mex
            active.remove(v)
            stack.pop()
            if stack:
                stack[-1][2].add(mex)
    return values[state]


class GameSearchResult(NamedTuple, Generic[MoveT]):
    """Optimal value and first optimal move in generator order.

    Attributes:
        value: Exact game value.
        move: Chosen action, or None at a terminal.

    Space Complexity:
        O(1)
    """

    value: int
    move: MoveT | None


def minimax(
    state: StateT,
    moves: Callable[[StateT], Iterable[tuple[MoveT, StateT] | tuple[MoveT, StateT, int]]],
    terminal: Callable[[StateT], int | None],
    is_maximizing: Callable[[StateT], bool] | None,
    *,
    memoize: bool = True,
) -> GameSearchResult[MoveT]:
    """Solve an acyclic game from a fixed player's perspective.

    Args:
        state: Hashable initial position including the turn when relevant.
        moves: Yield (action, child) or (action, child, immediate score).
        terminal: Return an integer score or None to expand the position.
        is_maximizing: True at maximizing states and False at minimizing states.
            Pass None for alternating negamax with scores relative to the player to move.
        memoize: Reuse results for equal states within this search.

    Returns:
        Optimal value and first optimal move in generator order.

    Raises:
        ValueError: If a cycle or a nonterminal without moves is encountered.

    Time Complexity:
        Expected O(n + m) with memoization, otherwise linear in the expanded game tree.

    Space Complexity:
        O(n) with memoization, otherwise O(depth), excluding callback storage.

    Examples:
        >>> moves = lambda v: enumerate(v)
        >>> terminal = lambda v: v if isinstance(v, int) else None
        >>> minimax(((3, 1), (2, 4)), moves, terminal, lambda v: isinstance(v[0], tuple))
        GameSearchResult(value=2, move=1)
    """
    class Frame:
        __slots__ = ('state', 'options', 'maximize', 'best', 'action', 'pending', 'gain')

        def __init__(self, v: StateT) -> None:
            self.state = v
            self.options = iter(moves(v))
            self.maximize = is_maximizing is None or is_maximizing(v)
            self.best: int | None = None
            self.action: MoveT | None = None
            self.pending: MoveT
            self.gain = 0

        def update(self, score: int) -> None:
            value = self.gain + (score if is_maximizing is not None else -score)
            if self.best is None or (value > self.best if self.maximize else value < self.best):
                self.best = value
                self.action = self.pending

    end = terminal(state)
    if end is not None:
        return GameSearchResult(end, None)
    cache: dict[StateT, int] = {}
    stack = [Frame(state)]
    active = {state}
    while stack:
        frame = stack[-1]
        for edge in frame.options:
            frame.pending, child = edge[0], edge[1]
            frame.gain = edge[2] if len(edge) == 3 else 0
            if child in active:
                raise ValueError('expected an acyclic game')
            score = cache.get(child)
            if score is None:
                score = terminal(child)
                if score is None:
                    active.add(child)
                    stack.append(Frame(child))
                    break
                if memoize:
                    cache[child] = score
            frame.update(score)
        else:
            if frame.best is None:
                raise ValueError('nonterminal state has no moves')
            stack.pop()
            active.remove(frame.state)
            if not stack:
                return GameSearchResult(frame.best, frame.action)
            if memoize:
                cache[frame.state] = frame.best
            stack[-1].update(frame.best)
    raise AssertionError('missing root result')


def negamax(
    state: StateT,
    moves: Callable[[StateT], Iterable[tuple[MoveT, StateT] | tuple[MoveT, StateT, int]]],
    terminal: Callable[[StateT], int | None],
    *,
    memoize: bool = True,
) -> GameSearchResult[MoveT]:
    """Maximize immediate score minus the opponent's value on alternating turns.

    Args:
        state: Hashable initial position.
        moves: Yield (action, child) or (action, child, immediate score).
        terminal: Score for the player to move, or None at nonterminals.
        memoize: Reuse results for equal states within this search.

    Returns:
        Optimal value and first optimal move in generator order.

    Raises:
        ValueError: If a cycle or a nonterminal without moves is encountered.

    Time Complexity:
        Expected O(n + m) with memoization, otherwise linear in the expanded game tree.

    Examples:
        >>> def moves(n):
        ...     return ((k, n - k) for k in (1, 2) if k <= n)
        >>> negamax(5, moves, lambda n: -1 if n == 0 else None)
        GameSearchResult(value=1, move=2)
    """
    return minimax(state, moves, terminal, None, memoize=memoize)


class AlphaBetaSearch(Generic[StateT, MoveT]):
    """Search to termination with negamax alpha-beta pruning and reusable bounds.

    States must be hashable and describe a finite acyclic game. Include the
    player to move where necessary. Keep callbacks stable until clear is called.

    Attributes:
        nodes: Calls including cache hits in the latest search.
        cutoffs: Pruning events in the latest search.
        cache_hits: Reused exact values or bounds in the latest search.

    Space Complexity:
        O(depth) plus one entry per cached state.

    Examples:
        >>> moves = lambda n: ((k, n - k) for k in (1, 2) if k <= n)
        >>> solver = AlphaBetaSearch(moves, lambda n: -1 if n == 0 else None)
        >>> solver.solve(5)
        GameSearchResult(value=1, move=2)
        >>> solver.solve(6)
        GameSearchResult(value=-1, move=1)
    """

    class _Frame(Generic[_PositionT, _ActionT]):
        __slots__ = ('state', 'options', 'start', 'alpha', 'beta', 'best', 'action')

        def __init__(self, v: _PositionT, options: Iterable[tuple[_ActionT, _PositionT]], alpha: float, beta: float) -> None:
            self.state = v
            self.options = iter(options)
            self.start = self.alpha = alpha
            self.beta = beta
            self.best: GameSearchResult[_ActionT] | None = None
            self.action: _ActionT

    def __init__(
        self,
        moves: Callable[[StateT], Iterable[tuple[MoveT, StateT]]],
        terminal: Callable[[StateT], int | None],
        *,
        use_transposition_table: bool = True,
    ) -> None:
        """Configure the move and terminal callbacks.

        Args:
            moves: Generate (action, child) pairs in search order.
            terminal: Score for the player to move, or None at nonterminals.
            use_transposition_table: Cache exact values and bounds across calls.

        Time Complexity:
            O(1)
        """
        self._moves = moves
        self._terminal = terminal
        self._reuse = use_transposition_table
        # -1 is an upper bound, 0 exact, +1 a lower bound.
        self._cache: dict[StateT, tuple[int, GameSearchResult[MoveT]]] = {}
        self.nodes = self.cutoffs = self.cache_hits = 0

    def clear(self) -> None:
        """Discard cached positions and reset statistics.

        Time Complexity:
            O(n) for n cached states.
        """
        self._cache.clear()
        self.nodes = self.cutoffs = self.cache_hits = 0

    def solve(self, state: StateT) -> GameSearchResult[MoveT]:
        """Search with a full root window and reset per-search counters.

        Args:
            state: Hashable initial position.

        Returns:
            Optimal value and first optimal move in generator order.

        Raises:
            ValueError: If a cycle or a nonterminal without moves is encountered.

        Time Complexity:
            O(b**d) in the worst case for branching factor b and depth d.
        """
        self.nodes = self.cutoffs = self.cache_hits = 0
        moves = self._moves

        result = self._lookup(state, -inf, inf)
        if result is not None:
            return result
        stack = [self._Frame(state, moves(state), -inf, inf)]
        active = {state}
        while stack:
            frame = stack[-1]
            if result is not None:
                value = -result.value
                if frame.best is None or value > frame.best.value:
                    frame.best = GameSearchResult(value, frame.action)
                frame.alpha = max(frame.alpha, value)
                if frame.alpha >= frame.beta:
                    self.cutoffs += 1
            if frame.alpha < frame.beta:
                edge = next(frame.options, None)
                if edge is not None:
                    frame.action, child = edge
                    if child in active:
                        raise ValueError('expected an acyclic game')
                    result = self._lookup(child, -frame.beta, -frame.alpha)
                    if result is None:
                        active.add(child)
                        stack.append(self._Frame(child, moves(child), -frame.beta, -frame.alpha))
                    continue

            result = frame.best
            if result is None:
                raise ValueError('nonterminal state has no moves')
            if self._reuse:
                bound = 1 if result.value >= frame.beta else -1 if result.value <= frame.start else 0
                self._cache[frame.state] = bound, result
            active.remove(frame.state)
            stack.pop()
        assert result is not None
        return result

    def _lookup(self, state: StateT, alpha: float, beta: float) -> GameSearchResult[MoveT] | None:
        self.nodes += 1
        entry = self._cache.get(state)
        if entry is not None:
            bound, saved = entry
            # Reuse a one-sided bound only when it proves a cutoff on its own.
            if not bound or (saved.value >= beta if bound > 0 else saved.value <= alpha):
                self.cache_hits += 1
                return saved
        end = self._terminal(state)
        if end is None:
            return None
        result: GameSearchResult[MoveT] = GameSearchResult(end, None)
        if self._reuse:
            self._cache[state] = 0, result
        return result


class ProofResult(NamedTuple, Generic[MoveT]):
    """Truth of a game proposition and a witnessing root action if applicable.

    Attributes:
        proven: Whether the proposition holds under optimal play.
        move: First proven child action of a proven OR root, otherwise None.

    Space Complexity:
        O(1)
    """

    proven: bool
    move: MoveT | None


class ProofNumberSearch(Generic[StateT, MoveT]):
    """Prove or disprove a proposition by expanding the most proving leaf.

    A finite acyclic game is required. Each occurrence of a shared state
    has its own proof and disproof numbers in the search tree.

    Space Complexity:
        O(t) for t generated tree nodes.

    Examples:
        >>> def moves(state):
        ...     n, turn = state
        ...     return ((k, (n - k, 1 - turn)) for k in (1, 2) if k <= n)
        >>> end = lambda s: s[1] == 1 if s[0] == 0 else None
        >>> solver = ProofNumberSearch(moves, end, lambda s: s[1] == 0)
        >>> solver.solve((5, 0))
        ProofResult(proven=True, move=2)
    """

    def __init__(
        self,
        moves: Callable[[StateT], Iterable[tuple[MoveT, StateT]]],
        terminal: Callable[[StateT], bool | None],
        is_or_node: Callable[[StateT], bool],
    ) -> None:
        """Configure an AND/OR tree.

        Args:
            moves: Generate (action, child) pairs in search order.
            terminal: Truth at a terminal, or None at nonterminals.
            is_or_node: True if one proven child suffices, False if all are required.

        Time Complexity:
            O(1)
        """
        self._moves = moves
        self._terminal = terminal
        self._is_or_node = is_or_node

    def solve(self, state: StateT) -> ProofResult[MoveT]:
        """Expand until the root is proven or disproven.

        Args:
            state: Hashable initial position.

        Returns:
            Truth and a witnessing move for a proven nonterminal OR root.

        Raises:
            ValueError: If a cycle or a nonterminal without moves is encountered.

        Time Complexity:
            O(t * b * d) for t generated nodes, maximum degree b and depth d.
        """
        class Node:
            __slots__ = ('state', 'action', 'children', 'proof', 'disproof', 'is_or')

            def __init__(self, state: StateT, action: MoveT | None, end: bool | None) -> None:
                self.state = state
                self.action = action
                self.children: list[Node] = []
                self.proof, self.disproof = (1, 1) if end is None else (0, inf) if end else (inf, 0)
                self.is_or = False

            def update(self) -> None:
                if self.is_or:
                    self.proof = min(child.proof for child in self.children)
                    self.disproof = sum(child.disproof for child in self.children)
                else:
                    self.proof = sum(child.proof for child in self.children)
                    self.disproof = min(child.disproof for child in self.children)

        root = Node(state, None, self._terminal(state))
        while root.proof and root.disproof:
            path = [root]
            leaf = root
            while leaf.children:
                if leaf.is_or:
                    leaf = min(leaf.children, key=lambda child: child.proof)
                else:
                    leaf = min(leaf.children, key=lambda child: child.disproof)
                path.append(leaf)
            ancestors = {node.state for node in path}
            leaf.is_or = self._is_or_node(leaf.state)
            for action, child in self._moves(leaf.state):
                if child in ancestors:
                    raise ValueError('expected an acyclic game')
                leaf.children.append(Node(child, action, self._terminal(child)))
            if not leaf.children:
                raise ValueError('nonterminal state has no moves')
            for node in reversed(path):
                node.update()
        if root.is_or and not root.proof:
            return ProofResult(True, next(c.action for c in root.children if not c.proof))
        return ProofResult(root.proof == 0, None)
