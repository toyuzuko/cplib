#!/usr/bin/env python3

"""Shared type parameters and ordering protocol.

Use ``T`` for an element with no more specific role, ``KeyT`` for ordered
keys, and ``ValueT`` for stored values or aggregates of the same type.
Use ``AggregateT`` when an aggregate differs from the stored value type,
and ``ActionT`` for updates applied to values. ``StateT`` describes a search
state; ``StateT_contra`` is its contravariant counterpart for consumers.
``VertexValueT`` and ``EdgeValueT`` describe graph payloads, while ``PointT``
and ``PathT`` describe tree-DP cluster values. These are type parameters,
not nominal identifiers such as the graph's ``Node`` and ``EdgeNum``.
"""

from typing import TypeVar, Protocol

T = TypeVar('T')
ValueT = TypeVar('ValueT')
AggregateT = TypeVar('AggregateT')
ActionT = TypeVar('ActionT')
StateT = TypeVar('StateT')
StateT_contra = TypeVar('StateT_contra', contravariant=True)
VertexValueT = TypeVar('VertexValueT')
EdgeValueT = TypeVar('EdgeValueT')
PointT = TypeVar('PointT')
PathT = TypeVar('PathT')

KeyT = TypeVar('KeyT', bound='Comparable')


class Comparable(Protocol):
    """
    Protocol for types that define a strict weak ordering.

    Any type implementing this protocol must provide ``__lt__``. That is
    enough for generic code that only needs to compare values or sort them.

    Space Complexity:
        The protocol adds no storage to the implementing type.

    Examples:
        >>> class Key:
        ...     def __init__(self, value):
        ...         self.value = value
        ...     def __lt__(self, other):
        ...         return self.value < other.value
        >>> def smaller(a: Comparable, b: Comparable) -> bool:
        ...     return a < b
        >>> smaller(Key(1), Key(3))
        True
    """
    def __lt__(self: KeyT, other: KeyT, /) -> bool: ...
