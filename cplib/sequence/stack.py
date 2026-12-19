#!/usr/bin/env python3

from collections.abc import Callable, Iterator, Sequence

from cplib.graph.base import Node
from cplib.graph.core import Tree
from cplib.tools.type import KeyT


def matched_interval_areas(text: str, open_char: str = '(', close_char: str = ')', area_func: Callable[[int, int], int] | None = None) -> list[int]:
    """
    Compute merged areas for matched character intervals.

    Each ``close_char`` is matched with the nearest unmatched preceding
    ``open_char``. Intervals contained in a newly matched interval are merged
    into it.

    Args:
        text: Input string.
        open_char: Character that starts an interval.
        close_char: Character that closes an interval.
        area_func: Function receiving ``(left, right)`` matched indices and
            returning the interval area. If omitted, ``right - left`` is used.

    Returns:
        Merged interval areas from left to right.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> matched_interval_areas('(())()')  # Nested spans contribute 3 + 1.
        [4, 1]
    """
    stack: list[int] = []
    intervals: list[tuple[int, int]] = []
    for i, c in enumerate(text):
        if c == open_char:
            stack.append(i)
        elif c == close_char and stack:
            left = stack.pop()
            area = i - left if area_func is None else area_func(left, i)
            while intervals and intervals[-1][0] > left:
                area += intervals.pop()[1]
            intervals.append((left, area))
    return [area for _, area in intervals]


def cartesian_parents(arr: Sequence[KeyT]) -> list[int]:
    """Return parent indices of the min-Cartesian tree, using -1 for the root.

    Equal minima favor the leftmost index. The empty sequence gives [].

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> cartesian_parents([3, 1, 1, 2])
        [1, -1, 1, 2]
    """
    parents = [-1] * len(arr)
    stack: list[int] = []
    for i, x in enumerate(arr):
        child = -1
        while stack and x < arr[stack[-1]]:
            child = stack.pop()
        if stack:
            parents[i] = stack[-1]
        if child != -1:
            parents[child] = i
        stack.append(i)
    return parents


def cartesian_tree(arr: Sequence[KeyT]) -> Tree:
    """
    Build a Cartesian tree from the given sequence of comparable elements.

    Args:
        arr: Non-empty sequence of mutually comparable elements.

    Returns:
        Built min-Cartesian tree with original indices as vertices. In-order
        traversal visits indices in their original order. Equal minima choose
        the leftmost index as their ancestor.

    Raises:
        ValueError: If ``arr`` is empty.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> tree = cartesian_tree([3, 1, 1, 2])
        >>> tree.root
        1
    """
    n = len(arr)
    if n == 0:
        raise ValueError('arr must be non-empty')
    par = cartesian_parents(arr)
    tree = Tree(n)
    root = -1
    for u, v in enumerate(par):
        if v != -1:
            tree.add_edge(Node(v), Node(u))
        else:
            root = u
    tree.build(Node(root))
    return tree


def largest_rectangle_area(histogram: Sequence[int]) -> int:
    """
    Return the largest rectangle area in a histogram.

    Args:
        histogram: Non-negative bar heights.

    Returns:
        Maximum rectangle area.

    Raises:
        ValueError: If a height is negative.

    Time Complexity:
        O(n), where ``n`` is ``len(histogram)``.

    Space Complexity:
        O(n)

    Examples:
        >>> largest_rectangle_area([2, 1, 5, 6, 2, 3])  # Two bars of height at least 5
        10
    """
    stack: list[tuple[int, int]] = []
    best = 0
    for i in range(len(histogram) + 1):
        height = histogram[i] if i < len(histogram) else 0
        if height < 0:
            raise ValueError('histogram heights must be non-negative')
        start = i
        while stack and stack[-1][1] > height:
            left, h = stack.pop()
            area = h * (i - left)
            if area > best:
                best = area
            start = left
        if not stack or stack[-1][1] < height:
            stack.append((start, height))
    return best


def _nearest_indices(arr: Sequence[KeyT], *, previous: bool, smaller: bool, strict: bool) -> list[int]:
    n = len(arr)
    answer = [-1 if previous else n] * n
    stack: list[int] = []
    for i in (range(n) if previous else range(n - 1, -1, -1)):
        value = arr[i]
        while stack:
            candidate = arr[stack[-1]]
            if smaller:
                keep = candidate < value if strict else not value < candidate
            else:
                keep = value < candidate if strict else not candidate < value
            if keep:
                answer[i] = stack[-1]
                break
            stack.pop()
        stack.append(i)
    return answer


def previous_smaller_indices(arr: Sequence[KeyT], *, strict: bool = True) -> list[int]:
    """Find the nearest smaller element to the left of each index.

    Return -1 where absent. Allow equal values when strict=False.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> previous_smaller_indices([2, 2, 1, 3])
        [-1, -1, -1, 2]
        >>> previous_smaller_indices([2, 2, 1, 3], strict=False)
        [-1, 0, -1, 2]
    """
    return _nearest_indices(arr, previous=True, smaller=True, strict=strict)


def previous_greater_indices(arr: Sequence[KeyT], *, strict: bool = True) -> list[int]:
    """Find the nearest greater element to the left of each index.

    Return -1 where absent. Allow equal values when strict=False.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> previous_greater_indices([3, 1, 4, 2])
        [-1, 0, -1, 2]
    """
    return _nearest_indices(arr, previous=True, smaller=False, strict=strict)


def next_smaller_indices(arr: Sequence[KeyT], *, strict: bool = True) -> list[int]:
    """Find the nearest smaller element to the right of each index.

    Return len(arr) where absent. Allow equal values when strict=False.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> next_smaller_indices([3, 1, 4, 2])
        [1, 4, 3, 4]
    """
    return _nearest_indices(arr, previous=False, smaller=True, strict=strict)


def next_greater_indices(arr: Sequence[KeyT], *, strict: bool = True) -> list[int]:
    """Find the nearest greater element to the right of each index.

    Return len(arr) where absent. Allow equal values when strict=False.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> next_greater_indices([3, 1, 4, 2])
        [2, 2, 4, 4]
    """
    return _nearest_indices(arr, previous=False, smaller=False, strict=strict)


def _extremum_spans(arr: Sequence[int], *, minimum: bool) -> Iterator[tuple[int, int, int]]:
    """Yield each extremum with its numbers of possible left and right endpoints."""
    stack: list[int] = []
    n = len(arr)
    for r in range(n + 1):
        while stack:
            i = stack[-1]
            # Equal values stay on the stack so the leftmost wins ties.
            if r < n and (arr[i] <= arr[r] if minimum else arr[i] >= arr[r]):
                break
            stack.pop()
            l = stack[-1] if stack else -1
            yield arr[i], i - l, r - i
        if r < n:
            stack.append(r)


def sum_subarray_minimums(arr: Sequence[int]) -> int:
    """Sum the minimum values of all nonempty contiguous subarrays.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> sum_subarray_minimums([3, 1, 4])  # 3 + 1 + 4 + 1 + 1 + 1
        11
    """
    return sum(x * left * right for x, left, right in _extremum_spans(arr, minimum=True))


def sum_subarray_maximums(arr: Sequence[int]) -> int:
    """Sum the maximum values of all nonempty contiguous subarrays.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> sum_subarray_maximums([3, 1, 4])  # 3 + 1 + 4 + 3 + 4 + 4
        19
    """
    return sum(x * left * right for x, left, right in _extremum_spans(arr, minimum=False))


def _extremum_sums_by_length(arr: Sequence[int], *, minimum: bool) -> list[int]:
    n = len(arr)
    diff = [0] * (n + 2)
    for x, left, right in _extremum_spans(arr, minimum=minimum):
        # The counts by length are the convolution of two runs of ones.
        # Its second difference has just four terms, including cancellations.
        diff[0] += x
        diff[left] -= x
        diff[right] -= x
        diff[left + right] += x
    slope = total = 0
    for i in range(n):
        slope += diff[i]
        total += slope
        diff[i] = total
    del diff[n:]
    return diff


def min_sums_by_length(arr: Sequence[int]) -> list[int]:
    """Return the sum of window minima for each length from 1 to n, in order.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> min_sums_by_length([3, 1, 4])  # Lengths 1, 2, 3
        [8, 2, 1]
    """
    return _extremum_sums_by_length(arr, minimum=True)


def max_sums_by_length(arr: Sequence[int]) -> list[int]:
    """Return the sum of window maxima for each length from 1 to n, in order.

    Time Complexity:
        O(n)

    Space Complexity:
        O(n)

    Examples:
        >>> max_sums_by_length([3, 1, 4])  # Lengths 1, 2, 3
        [8, 7, 4]
    """
    return _extremum_sums_by_length(arr, minimum=False)


class SuffixMinSum:
    """Maintain the weighted sum of minima of all nonempty suffixes.

    After appending x[i] with weight w[i], the sum is
    sum(w[j] * min(x[j:i+1]) for j in range(i+1)).
    Each weight belongs to a suffix start, even when its minimum changes.

    Space Complexity:
        O(n) after n pushes

    Examples:
        >>> sums = SuffixMinSum()
        >>> [sums.push(x) for x in [3, 1, 4]]
        [3, 2, 6]
    """

    def __init__(self) -> None:
        self.stack: list[tuple[int, int]] = []
        self.total = 0

    def push(self, x: int, weight: int = 1) -> int:
        """Append x and return the new suffix minimum sum.

        Time Complexity:
            O(1) amortized

        Examples:
            >>> sums = SuffixMinSum()
            >>> sums.push(3, weight=2)
            6
            >>> sums.push(1, weight=5)  # 2 * min(3, 1) + 5 * 1
            7
        """
        # All larger minima collapse into the group with new minimum x.
        while self.stack and self.stack[-1][0] >= x:
            value, count = self.stack.pop()
            self.total -= value * count
            weight += count
        self.stack.append((x, weight))
        self.total += x * weight
        return self.total


class SuffixMaxSum:
    """Maintain the weighted sum of maxima of all nonempty suffixes.

    After appending x[i] with weight w[i], the sum is
    sum(w[j] * max(x[j:i+1]) for j in range(i+1)).

    Space Complexity:
        O(n) after n pushes

    Examples:
        >>> sums = SuffixMaxSum()
        >>> [sums.push(x) for x in [3, 1, 4]]
        [3, 4, 12]
    """

    def __init__(self) -> None:
        self._negated = SuffixMinSum()

    def push(self, x: int, weight: int = 1) -> int:
        """Append x and return the new suffix maximum sum.

        Time Complexity:
            O(1) amortized

        Examples:
            >>> sums = SuffixMaxSum()
            >>> sums.push(3, weight=2)
            6
            >>> sums.push(1, weight=5)  # 2 * max(3, 1) + 5 * 1
            11
        """
        return -self._negated.push(-x, weight)
