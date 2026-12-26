#!/usr/bin/env python3

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Hashable, Sequence
from dataclasses import dataclass
from functools import cmp_to_key
from operator import index
from typing import NamedTuple


class SubsetSumResult(NamedTuple):
    """
    Result of a subset-sum style meet-in-the-middle query.

    Attributes:
        total: Sum of the selected values.
        indices: Indices of the selected values in increasing order.

    Space Complexity:
        O(k), where ``k`` is the number of selected values.

    Examples:
        >>> values = [2, 4, 7]
        >>> result = subset_sum_meet_in_the_middle(values, 9)
        >>> [values[i] for i in result.indices]
        [2, 7]
    """

    total: int
    indices: list[int]


def _subset_sums_with_masks(values: Sequence[int], offset: int = 0) -> list[tuple[int, int]]:
    states = [(0, 0)]
    for i, value in enumerate(values):
        bit = 1 << (offset + i)
        states += [(total + value, mask | bit) for total, mask in states]
    return states


def _indices_from_mask(mask: int, n: int) -> list[int]:
    return [i for i in range(n) if (mask >> i) & 1]


def subset_sum_meet_in_the_middle(values: Sequence[int], target: int) -> SubsetSumResult | None:
    """
    Find one subset whose sum is exactly ``target``.

    Args:
        values: Input values. Negative values are allowed.
        target: Required sum.

    Returns:
        ``SubsetSumResult`` for one feasible subset, or ``None`` if no subset
        has sum ``target``.

    Time Complexity:
        O(n 2^(n/2))

    Space Complexity:
        O(2^(n/2))

    Examples:
        >>> subset_sum_meet_in_the_middle([8, -3, 2], target=5)
        SubsetSumResult(total=5, indices=[0, 1])
        >>> subset_sum_meet_in_the_middle([2, 4], target=3) is None
        True
    """
    n = len(values)
    mid = n // 2
    left = _subset_sums_with_masks(values[:mid])
    right = _subset_sums_with_masks(values[mid:], mid)
    right_by_sum: dict[int, int] = {}
    for total, mask in right:
        if total not in right_by_sum:
            right_by_sum[total] = mask
    for left_total, left_mask in left:
        right_mask = right_by_sum.get(target - left_total)
        if right_mask is not None:
            return SubsetSumResult(target, _indices_from_mask(left_mask | right_mask, n))
    return None


def maximum_subset_sum_at_most_meet_in_the_middle(values: Sequence[int], limit: int) -> SubsetSumResult | None:
    """
    Find a maximum-sum subset whose sum is at most ``limit``.

    Args:
        values: Input values. Negative values are allowed.
        limit: Upper bound on the selected sum.

    Returns:
        ``SubsetSumResult`` for one optimal subset, or ``None`` if every subset
        has sum greater than ``limit``.

    Time Complexity:
        O(n 2^(n/2))

    Space Complexity:
        O(2^(n/2))

    Examples:
        >>> maximum_subset_sum_at_most_meet_in_the_middle([3, 5, 9], limit=11)
        SubsetSumResult(total=9, indices=[2])
    """
    n = len(values)
    mid = n // 2
    left = _subset_sums_with_masks(values[:mid])
    right = sorted(_subset_sums_with_masks(values[mid:], mid))
    right_sums = [total for total, _ in right]
    best_total: int | None = None
    best_mask = 0
    for left_total, left_mask in left:
        j = bisect_right(right_sums, limit - left_total) - 1
        if j < 0:
            continue
        total = left_total + right[j][0]
        if best_total is None or total > best_total:
            best_total = total
            best_mask = left_mask | right[j][1]
    if best_total is None:
        return None
    return SubsetSumResult(best_total, _indices_from_mask(best_mask, n))


@dataclass(slots=True)
class KnapsackItem:
    """One item description for unified knapsack solving.

    Attributes:
        weight: Non-negative item weight.
        value: Item value.
        count: Multiplicity of the item.
            - ``1`` for 0/1 knapsack
            - integer ``>= 0`` for bounded knapsack
            - ``-1`` for unbounded knapsack

    Space Complexity:
        ``O(1)``

    Examples:
        >>> item = KnapsackItem(weight=2, value=3, count=-1)
        >>> knapsack([item], capacity=7)
        9
    """

    weight: int
    value: int
    count: int = 1


class KnapsackResult(NamedTuple):
    """Result of a knapsack query with reconstruction.

    Attributes:
        value: Maximum obtainable total value.
        chosen: Chosen multiplicity for each original item.

    Space Complexity:
        ``O(n)``, where ``n`` is the number of original items.

    Examples:
        >>> items = [KnapsackItem(2, 5, count=2), KnapsackItem(3, 6)]
        >>> result = knapsack(items, capacity=4, restore=True)
        >>> result.value, result.chosen
        (10, [2, 0])
    """

    value: int
    chosen: list[int]


def bounded_knapsack_small_values(items: Sequence[KnapsackItem], capacity: int, *, window: int | None = None) -> int:
    """
    Return the bounded-knapsack optimum for small item values.

    This routine is intended for instances where item weights and multiplicities
    can be very large, but each item value is small. It computes a density-order
    greedy solution, then searches the bounded neighborhood of that solution by
    value-difference DP.

    Args:
        items: Bounded items. Each ``count`` must be non-negative.
        capacity: Non-negative total weight limit.
        window: Absolute value-difference window around the greedy solution. If
            omitted, ``4 * sum(item.value)`` over the positive-value,
            positive-weight items that fit individually is used. A smaller
            custom window may exclude the optimum.

    Returns:
        Maximum achievable total value with the default window. A custom
        window returns the best value found within that window.

    Raises:
        ValueError: If ``capacity``, an item weight, multiplicity, or
            ``window`` is negative.

    Time Complexity:
        O(n log n + n * (window + 1) + sum(item.value)) for retained items,
        where ``n`` is ``len(items)``. Integer arithmetic is treated as O(1).

    Space Complexity:
        O(n + window)

    Examples:
        >>> items = [KnapsackItem(3, 4, count=2), KnapsackItem(4, 5, count=2)]
        >>> bounded_knapsack_small_values(items, capacity=8)
        10
    """
    if window is not None and window < 0:
        raise ValueError('window must be non-negative')
    if capacity < 0:
        raise ValueError('capacity must be non-negative')
    filtered: list[KnapsackItem] = []
    base_value = 0
    for item in items:
        if item.weight < 0:
            raise ValueError('item weights must be non-negative')
        if item.count < 0:
            raise ValueError('item counts must be non-negative')
        if item.value <= 0:
            continue
        if item.count == 0:
            continue
        if item.weight == 0:
            base_value += item.value * item.count
        elif item.weight <= capacity:
            filtered.append(item)
    if not filtered:
        return base_value

    def compare(a: KnapsackItem, b: KnapsackItem) -> int:
        lhs = a.value * b.weight
        rhs = b.value * a.weight
        if lhs != rhs:
            return -1 if lhs > rhs else 1
        if a.weight != b.weight:
            return -1 if a.weight < b.weight else 1
        return 0

    sorted_items = sorted(filtered, key=cmp_to_key(compare))
    take: list[int] = []
    greedy_value = 0
    greedy_weight = 0
    remaining = capacity
    for item in sorted_items:
        count = min(item.count, remaining // item.weight)
        take.append(count)
        greedy_value += item.value * count
        weight = item.weight * count
        greedy_weight += weight
        remaining -= weight

    if window is None:
        window = 4 * sum(item.value for item in sorted_items)
    inf = capacity + sum(item.weight * item.count for item in sorted_items) + 1
    offset = window
    size = window * 2 + 1
    dp = [inf] * size
    dp[offset] = 0
    for item, base_count in zip(sorted_items, take):
        value = item.value
        weight = item.weight
        lower = -base_count
        upper = item.count - base_count
        ndp = [inf] * size
        for residue in range(value):
            q_min = -((window + residue) // value)
            q_max = (window - residue) // value
            que_q: list[int] = []
            que_v: list[int] = []
            head = 0
            add_q = q_min
            for q in range(q_min, q_max + 1):
                limit = min(q - lower, q_max)
                while add_q <= limit:
                    idx = offset + residue + add_q * value
                    if 0 <= idx < size and dp[idx] < inf:
                        candidate = dp[idx] - add_q * weight
                        while len(que_v) > head and que_v[-1] >= candidate:
                            que_v.pop()
                            que_q.pop()
                        que_q.append(add_q)
                        que_v.append(candidate)
                    add_q += 1
                expire = q - upper
                while head < len(que_q) and que_q[head] < expire:
                    head += 1
                if head < len(que_q):
                    idx = offset + residue + q * value
                    if 0 <= idx < size:
                        ndp[idx] = q * weight + que_v[head]
        dp = ndp

    best = greedy_value
    for delta in range(window + 1):
        if greedy_weight + dp[offset + delta] <= capacity:
            value = greedy_value + delta
            if value > best:
                best = value
    return base_value + best


def knapsack(
    items: Sequence[KnapsackItem], capacity: int, *, restore: bool = False, mitm_threshold: int = 40,
    limits: Sequence[int] | None = None, groups: Sequence[Hashable] | None = None, max_groups: int | None = None,
) -> int | KnapsackResult:
    """Return the maximum obtainable value under a weight limit.

    This is a unified entry point for several knapsack variants. Each item may
    be 0/1, bounded, or unbounded depending on ``count``.

    Without extra restrictions the function converts the instance to an equivalent 0/1 problem
    and then chooses one of:

    - meet-in-the-middle for small item count
    - weight-based DP when the capacity side is smaller
    - value-based DP when the total value side is smaller

    Args:
        items: Items described by ``(weight, value, count)``.
        capacity: Non-negative total weight limit.
        restore: Whether to also return the number of times each original item
            is chosen.
        mitm_threshold: Use meet-in-the-middle when the expanded 0/1 item count
            is at most this threshold.
        limits: For 0/1 items, the maximum weight already chosen before taking each item in input order.
        groups: For 0/1 items, one group label per item. Supply with max_groups and without limits.
        max_groups: Nonnegative upper bound on the number of distinct groups chosen.

    Returns:
        Maximum achievable total value. When ``restore=True``, returns
        ``KnapsackResult(value, chosen)`` where ``chosen[i]`` is the chosen
        multiplicity of ``items[i]``.

    Raises:
        ValueError: If ``capacity`` or ``mitm_threshold`` is negative, an item
            has invalid weight or multiplicity, or positive-value unbounded
            zero-weight items make the optimum unbounded.
            Extra constraints must match the item count and require 0/1 items.

    Time Complexity:
        Meet-in-the-middle branch: ``O(m 2^(m/2))`` where ``m`` is the expanded
        0/1 item count. DP branches take ``O(m * min(capacity, total_value))``.
        With prefix limits or a binding group bound the weight DP takes O(n W G)
        for W = capacity + 1 and G = max_groups + 1 (G = 1 for prefix limits).
        Restoration in this branch also uses n-bit mask operations.

    Space Complexity:
        Meet-in-the-middle: ``O(2^ceil(m/2) + n)``. Value-only DP:
        ``O(m + n + min(capacity, total_value))``. Restoring DP:
        ``O(m + n + m * min(capacity, total_value))``, where ``n = len(items)``.
        With prefix limits or a binding group bound use O(n + W G) space,
        plus an n-bit mask per state when restoring.

    Examples:
        >>> items = [
        ...     KnapsackItem(weight=2, value=3, count=3),   # At most three.
        ...     KnapsackItem(weight=3, value=4, count=-1),  # Unlimited.
        ... ]
        >>> knapsack(items, capacity=10)
        14
        >>> knapsack(items, capacity=10, restore=True)
        KnapsackResult(value=14, chosen=[2, 2])
        >>> items = [KnapsackItem(1, v) for v in (2, 3, 4)]
        >>> knapsack(items, 3, groups='aab', max_groups=1)
        5
        >>> knapsack(items, 3, limits=[0, 0, 1], restore=True)
        KnapsackResult(value=7, chosen=[0, 1, 1])
    """

    def meet_in_the_middle(items: Sequence[tuple[int, int]], capacity: int) -> int:
        half = len(items) // 2
        left = items[:half]
        right = items[half:]
        left_states = [(0, 0)]
        for weight, value in left:
            size = len(left_states)
            for i in range(size):
                cur_weight, cur_value = left_states[i]
                next_weight = cur_weight + weight
                if next_weight <= capacity:
                    left_states.append((next_weight, cur_value + value))
        left_states.sort()
        filtered: list[tuple[int, int]] = []
        best = -1
        for weight, value in left_states:
            if value > best:
                filtered.append((weight, value))
                best = value
        left_weights = [weight for weight, _ in filtered]
        right_states = [(0, 0)]
        for weight, value in right:
            size = len(right_states)
            for i in range(size):
                cur_weight, cur_value = right_states[i]
                next_weight = cur_weight + weight
                if next_weight <= capacity:
                    right_states.append((next_weight, cur_value + value))
        ans = 0
        for weight, value in right_states:
            rem = capacity - weight
            j = bisect_right(left_weights, rem) - 1
            if j >= 0 and ans < value + filtered[j][1]:
                ans = value + filtered[j][1]
        return ans

    def meet_in_the_middle_restore(items: Sequence[tuple[int, int, int, int]], capacity: int, item_count: int) -> KnapsackResult:
        half = len(items) // 2
        left = items[:half]
        right = items[half:]
        left_states = [(0, 0, 0)]
        for idx, (weight, value, _, _) in enumerate(left):
            size = len(left_states)
            bit = 1 << idx
            for i in range(size):
                cur_weight, cur_value, mask = left_states[i]
                next_weight = cur_weight + weight
                if next_weight <= capacity:
                    left_states.append((next_weight, cur_value + value, mask | bit))
        left_states.sort()
        filtered: list[tuple[int, int, int]] = []
        best = -1
        for weight, value, mask in left_states:
            if value > best:
                filtered.append((weight, value, mask))
                best = value
        left_weights = [weight for weight, _, _ in filtered]
        best_value = 0
        best_left_mask = 0
        best_right_mask = 0
        right_states = [(0, 0, 0)]
        for idx, (weight, value, _, _) in enumerate(right):
            size = len(right_states)
            bit = 1 << idx
            for i in range(size):
                cur_weight, cur_value, mask = right_states[i]
                next_weight = cur_weight + weight
                if next_weight <= capacity:
                    right_states.append((next_weight, cur_value + value, mask | bit))
        for weight, value, right_mask in right_states:
            rem = capacity - weight
            j = bisect_right(left_weights, rem) - 1
            if j >= 0 and best_value < value + filtered[j][1]:
                best_value = value + filtered[j][1]
                best_left_mask = filtered[j][2]
                best_right_mask = right_mask
        chosen = [0] * item_count
        for idx, (_, _, original, amount) in enumerate(left):
            if (best_left_mask >> idx) & 1:
                chosen[original] += amount
        for idx, (_, _, original, amount) in enumerate(right):
            if (best_right_mask >> idx) & 1:
                chosen[original] += amount
        return KnapsackResult(best_value, chosen)

    def weight_dp(items: Sequence[tuple[int, int]], capacity: int) -> int:
        dp = [0] * (capacity + 1)
        for weight, value in items:
            for cur in range(capacity, weight - 1, -1):
                cand = dp[cur - weight] + value
                if cand > dp[cur]:
                    dp[cur] = cand
        return max(dp)

    def value_dp(items: Sequence[tuple[int, int]], capacity: int) -> int:
        total_value = sum(value for _, value in items)
        inf = capacity + 1
        dp = [inf] * (total_value + 1)
        dp[0] = 0
        for weight, value in items:
            for cur in range(total_value, value - 1, -1):
                cand = dp[cur - value] + weight
                if cand < dp[cur]:
                    dp[cur] = cand
        for value in range(total_value, -1, -1):
            if dp[value] <= capacity:
                return value
        return 0

    def weight_dp_restore(items: Sequence[tuple[int, int, int, int]], capacity: int, item_count: int) -> KnapsackResult:
        neg_inf = -(1 << 60)
        dp = [neg_inf] * (capacity + 1)
        take = [bytearray(capacity + 1) for _ in range(len(items))]
        dp[0] = 0
        for idx, (weight, value, _, _) in enumerate(items):
            for cur in range(capacity, weight - 1, -1):
                cand = dp[cur - weight] + value
                if cand > dp[cur]:
                    dp[cur] = cand
                    take[idx][cur] = 1
        best_weight = 0
        for weight in range(1, capacity + 1):
            if dp[weight] > dp[best_weight]:
                best_weight = weight
        chosen = [0] * item_count
        cur = best_weight
        for idx in range(len(items) - 1, -1, -1):
            if take[idx][cur]:
                weight, _, original, amount = items[idx]
                chosen[original] += amount
                cur -= weight
        return KnapsackResult(dp[best_weight], chosen)

    def value_dp_restore(items: Sequence[tuple[int, int, int, int]], capacity: int, item_count: int) -> KnapsackResult:
        total_value = sum(value for _, value, _, _ in items)
        inf = capacity + 1
        dp = [inf] * (total_value + 1)
        take = [bytearray(total_value + 1) for _ in range(len(items))]
        dp[0] = 0
        for idx, (weight, value, _, _) in enumerate(items):
            for cur in range(total_value, value - 1, -1):
                cand = dp[cur - value] + weight
                if cand < dp[cur]:
                    dp[cur] = cand
                    take[idx][cur] = 1
        best_value = 0
        for value in range(total_value, -1, -1):
            if dp[value] <= capacity:
                best_value = value
                break
        chosen = [0] * item_count
        cur = best_value
        for idx in range(len(items) - 1, -1, -1):
            if take[idx][cur]:
                _, value, original, amount = items[idx]
                chosen[original] += amount
                cur -= value
        return KnapsackResult(best_value, chosen)

    def solve_constrained(
        items: Sequence[KnapsackItem], capacity: int, bounds: list[int],
        groups: list[list[int]], count: int, restore: bool,
    ) -> int | KnapsackResult:
        # dp[g][w] is the optimum at EXACT weight w using at most g groups.
        # Nonpositive items never help, so -1 is a safe unreachable marker.
        dp = [[0]+[-1]*capacity for _ in range(count+1)]
        masks = [[0]*(capacity+1) for _ in dp] if restore else []
        for group in groups:
            # The whole group costs one slot, even when we take several items.
            for g in range(count, 0, -1):
                active = dp[g-1].copy()
                selected = masks[g-1].copy() if restore else []
                for i in group:
                    w, v = items[i].weight, items[i].value
                    if w > capacity or v <= 0:
                        continue
                    bit = 1 << i if restore else 0
                    for prev in range(min(capacity-w, bounds[i]), -1, -1):
                        x = active[prev]
                        if x >= 0 and x+v > active[prev+w]:
                            active[prev+w] = x+v
                            if restore:
                                selected[prev+w] = selected[prev] | bit
                old = dp[g]
                for w, value in enumerate(active):
                    if value > old[w]:
                        old[w] = value
                        if restore:
                            masks[g][w] = selected[w]
        best = max(dp[count])
        if not restore:
            return best
        mask = masks[count][dp[count].index(best)]
        return KnapsackResult(best, [(mask >> i) & 1 for i in range(len(items))])

    if capacity < 0:
        raise ValueError('capacity must be non-negative')
    if mitm_threshold < 0:
        raise ValueError('mitm_threshold must be non-negative')
    if (groups is None) != (max_groups is None):
        raise ValueError('supply groups and max_groups together')
    if limits is not None and groups is not None:
        raise ValueError('grouping would change the order used for prefix limits')
    if limits is not None or groups is not None:
        n = len(items)
        if any(item.weight < 0 or item.count != 1 for item in items):
            raise ValueError('extra constraints require nonnegative weights and count=1')
        capacity = min(capacity, sum(item.weight for item in items))
        if limits is not None:
            bounds = list(map(index, limits))
            if len(bounds) != n or any(x < 0 for x in bounds):
                raise ValueError('expected one nonnegative prefix limit per item')
            # The last chosen item bounds the total weight of a feasible subset.
            upper = max((x+item.weight for x, item in zip(bounds, items)), default=0)
            return solve_constrained(items, min(capacity, upper), bounds, [list(range(n))], 1, restore)
        assert groups is not None and max_groups is not None
        budget = index(max_groups)
        if budget < 0:
            raise ValueError('max_groups must be nonnegative')
        partition: dict[Hashable, list[int]] = {}
        for i, group in zip(range(n), groups, strict=True):
            partition.setdefault(group, []).append(i)
        if not budget:
            return KnapsackResult(0, [0]*n) if restore else 0
        if budget < len(partition):
            return solve_constrained(items, capacity, [capacity]*n, list(partition.values()), budget, restore)
        # All groups fit. Use the ordinary algorithm selection below.
    expanded: list[tuple[int, int]] = []
    expanded_restore: list[tuple[int, int, int, int]] = []
    base_value = 0
    base_chosen = [0] * len(items)
    for item_index, item in enumerate(items):
        weight = item.weight
        value = item.value
        count = item.count
        if weight < 0:
            raise ValueError('item weights must be non-negative')
        if count == 0:
            continue
        if count < -1:
            raise ValueError('item count must be -1 or non-negative')
        if weight == 0:
            if count == -1:
                if value > 0:
                    raise ValueError('positive-value zero-weight unbounded items make the optimum unbounded')
                continue
            if value > 0:
                base_value += value * count
                base_chosen[item_index] += count
            continue
        if weight > capacity or value <= 0:
            continue
        limit = capacity // weight if count == -1 else min(count, capacity // weight)
        take = 1
        while limit > 0:
            used = min(take, limit)
            entry = (weight * used, value * used)
            expanded.append(entry)
            expanded_restore.append((entry[0], entry[1], item_index, used))
            limit -= used
            take <<= 1
    if not expanded:
        return KnapsackResult(base_value, base_chosen) if restore else base_value
    if restore:
        if len(expanded_restore) <= mitm_threshold:
            result = meet_in_the_middle_restore(expanded_restore, capacity, len(items))
            chosen = [base_chosen[i] + result.chosen[i] for i in range(len(items))]
            return KnapsackResult(base_value + result.value, chosen)
        total_value = sum(value for _, value, _, _ in expanded_restore)
        if capacity <= total_value:
            result = weight_dp_restore(expanded_restore, capacity, len(items))
        else:
            result = value_dp_restore(expanded_restore, capacity, len(items))
        chosen = [base_chosen[i] + result.chosen[i] for i in range(len(items))]
        return KnapsackResult(base_value + result.value, chosen)
    if len(expanded) <= mitm_threshold:
        return base_value + meet_in_the_middle(expanded, capacity)
    total_value = sum(value for _, value in expanded)
    if capacity <= total_value:
        return base_value + weight_dp(expanded, capacity)
    return base_value + value_dp(expanded, capacity)


def fractional_knapsack(items: Sequence[tuple[int, int]], capacity: int) -> float:
    """
    Return the maximum value obtainable when items can be split.

    Args:
        items: Pairs ``(value, weight)`` for each item. Non-positive values
            need not be selected; all weights must be positive.
        capacity: Maximum total weight.

    Returns:
        Maximum obtainable value.

    Raises:
        ValueError: If ``capacity`` is negative or an item weight is not
            positive.

    Time Complexity:
        O(n log n), where ``n = len(items)``.

    Space Complexity:
        O(n)

    Examples:
        >>> fractional_knapsack([(10, 2), (12, 4)], capacity=3)  # 10 + 12/4
        13.0
    """
    if capacity < 0:
        raise ValueError('capacity must be non-negative')
    for _, weight in items:
        if weight <= 0:
            raise ValueError('item weights must be positive')

    def compare(a: tuple[int, int], b: tuple[int, int]) -> int:
        av, aw = a
        bv, bw = b
        left = av * bw
        right = bv * aw
        if left == right:
            return 0
        return -1 if left > right else 1

    total = 0.0
    remaining = capacity
    for value, weight in sorted(items, key=cmp_to_key(compare)):
        if remaining == 0 or value <= 0:
            break
        take = weight if weight <= remaining else remaining
        total += value * take / weight
        remaining -= take
    return total


def subset_sum_bitset(values: Sequence[int], limit: int) -> int:
    """
    Encode achievable 0/1 subset sums up to ``limit`` in a Python integer.

    Args:
        values: Non-negative integer values; each occurrence may be used once.
        limit: Inclusive non-negative upper bound on represented sums.

    Returns:
        A bit mask whose bit ``s`` is set iff a subset sums to ``s``.
        Bit zero is always set, representing the empty subset. This does not
        restore the selected indices; use the meet-in-the-middle routine when
        restoration or negative input values are needed.

    Raises:
        ValueError: If ``limit`` or any input value is negative.

    Examples:
        >>> bits = subset_sum_bitset([2, 3, 3], 6)
        >>> [s for s in range(7) if (bits >> s) & 1]
        [0, 2, 3, 5, 6]

    Time Complexity:
        O(n ceil((L + 1) / w)) machine-word operations, where
        ``L = min(limit, sum(values))`` and ``w`` is the integer digit width.

    Space Complexity:
        O(ceil((L + 1) / w)) machine words, excluding the input.
    """
    if limit < 0:
        raise ValueError('limit must be non-negative')
    total = 0
    for value in values:
        if value < 0:
            raise ValueError('values must be non-negative')
        if value <= limit:
            total += value
    limit = min(limit, total)
    mask = (1 << (limit + 1)) - 1
    reachable = 1
    for value in values:
        if 0 < value <= limit:
            reachable |= (reachable << value) & mask
    return reachable
