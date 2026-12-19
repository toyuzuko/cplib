#!/usr/bin/env python3

from collections.abc import Sequence

from cplib.sequence.stack import largest_rectangle_area, sum_subarray_minimums


def grid_square_area(grid: Sequence[Sequence[int]], available_value: int = 0) -> int:
    """
    Return the largest square area consisting only of one cell value.

    Args:
        grid: Rectangular grid.
        available_value: Cell value treated as usable.

    Returns:
        Maximum square area.

    Raises:
        ValueError: If ``grid`` is not rectangular.

    Time Complexity:
        O(hw), where ``h`` and ``w`` are grid dimensions.

    Space Complexity:
        O(w)

    Examples:
        >>> grid_square_area([[0, 0, 1], [0, 0, 0]])
        4
    """
    if not grid:
        return 0
    w = len(grid[0])
    prev = [0] * (w + 1)
    best = 0
    for row in grid:
        if len(row) != w:
            raise ValueError('grid must be rectangular')
        cur = [0] * (w + 1)
        for j, value in enumerate(row, 1):
            if value == available_value:
                side = min(prev[j - 1], prev[j], cur[j - 1]) + 1
                cur[j] = side
                if side > best:
                    best = side
        prev = cur
    return best * best


def count_squares_in_grid(grid: Sequence[Sequence[int]], available_value: int = 0) -> int:
    """
    Count square subgrids consisting only of one cell value.

    Args:
        grid: Rectangular grid.
        available_value: Cell value treated as usable.

    Returns:
        Number of square subgrids.

    Raises:
        ValueError: If ``grid`` is not rectangular.

    Time Complexity:
        O(hw), where ``h`` and ``w`` are grid dimensions.

    Space Complexity:
        O(w)

    Examples:
        >>> count_squares_in_grid([[0, 0], [0, 0]])  # Four unit squares and one 2x2 square
        5
    """
    if not grid:
        return 0
    w = len(grid[0])
    prev = [0] * (w + 1)
    total = 0
    for row in grid:
        if len(row) != w:
            raise ValueError('grid must be rectangular')
        cur = [0] * (w + 1)
        for j, value in enumerate(row, 1):
            if value == available_value:
                side = min(prev[j - 1], prev[j], cur[j - 1]) + 1
                cur[j] = side
                total += side
        prev = cur
    return total


def grid_rectangle_area(grid: Sequence[Sequence[int]], available_value: int = 0) -> int:
    """
    Return the largest rectangle area consisting only of one cell value.

    Args:
        grid: Rectangular grid.
        available_value: Cell value treated as usable.

    Returns:
        Maximum rectangle area.

    Raises:
        ValueError: If ``grid`` is not rectangular.

    Time Complexity:
        O(hw), where ``h`` and ``w`` are grid dimensions.

    Space Complexity:
        O(w)

    Examples:
        >>> grid_rectangle_area([[1, 1, 1], [1, 1, 0]], available_value=1)
        4
    """
    if not grid:
        return 0
    w = len(grid[0])
    heights = [0] * w
    best = 0
    for row in grid:
        if len(row) != w:
            raise ValueError('grid must be rectangular')
        for j, value in enumerate(row):
            if value == available_value:
                heights[j] += 1
            else:
                heights[j] = 0
        area = largest_rectangle_area(heights)
        if area > best:
            best = area
    return best


def count_rectangles_in_grid(grid: Sequence[Sequence[int]], available_value: int = 0) -> int:
    """
    Count rectangular subgrids consisting only of one cell value.

    Args:
        grid: Rectangular grid.
        available_value: Cell value treated as usable.

    Returns:
        Number of rectangular subgrids.

    Raises:
        ValueError: If ``grid`` is not rectangular.

    Time Complexity:
        O(hw), where ``h`` and ``w`` are grid dimensions.

    Space Complexity:
        O(w)

    Examples:
        >>> count_rectangles_in_grid([[0, 0], [0, 1]])
        5
    """
    if not grid:
        return 0
    w = len(grid[0])
    heights = [0] * w
    total = 0
    for row in grid:
        if len(row) != w:
            raise ValueError('grid must be rectangular')
        for j, value in enumerate(row):
            if value == available_value:
                heights[j] += 1
            else:
                heights[j] = 0

        # Each horizontal interval admits exactly min(heights[l:r]) heights.
        total += sum_subarray_minimums(heights)
    return total
