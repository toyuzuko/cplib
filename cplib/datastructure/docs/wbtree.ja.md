<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.wbtree

[English](wbtree.md)

[パッケージガイド](../README.ja.md) · [ソース](../wbtree.py)

[`ImplicitWeightBalancedTree`](#implicitweightbalancedtree) · [`PersistentImplicitWeightBalancedTree`](#persistentimplicitweightbalancedtree)

## `ImplicitWeightBalancedTree`

[メソッド](#implicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L10) · [Library Checker · dynamic_sequence_range_affine_range_sum.wbt](../../../test/library_checker/dynamic_sequence_range_affine_range_sum.wbt.test.py)

列操作用の遅延伝播付き暗黙的重み平衡木。

位置は部分木サイズで表します。ランダム優先度や高さではなく部分木の重みで平衡を保つため、乱数に頼らず対数高さを実現します。

```python
ImplicitWeightBalancedTree(
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
    mapping: Callable[[ActionT, ValueT], ValueT],
    composition: Callable[[ActionT, ActionT], ActionT],
    id: ActionT,
    *,
    commutative: bool = False,
)
```

空の暗黙的重み平衡木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 集約に使う結合的演算。 |
| `e` | `ValueT` | ``op`` の単位元。 |
| `mapping` | `Callable[[ActionT, ValueT], ValueT]` | 要素または集約値に遅延更新を適用する関数。 |
| `composition` | `Callable[[ActionT, ActionT], ActionT]` | 2 つの遅延更新値を合成する関数。 |
| `id` | `ActionT` | 遅延更新の単位元。 |
| `commutative` | `bool` | True の場合は逆順の集約値を省略します。この場合 op は可換である必要があります。 |

**構築時間** — O(1)

**空間計算量** — 前回の build 以降の最大要素数を m として O(m)。削除済みスロットは再利用します。

**計算量の記号** — ``n`` は格納されている要素の数です。

**コールバックの要件**

op は単位元 e を持つ結合演算である必要があり、可換である必要はありません。mapping(f, op(a, b)) は op(mapping(f, a), mapping(f, b)) と一致し、mapping(f, e) は e と一致する必要があります。加算のように更新が区間長に依存する場合は、その長さを ValueT に含めてください。composition(f, g) は g を先に、f を後に適用し、id は値を変えません。コールバックは入力を変更してはいけません。計算量は O(1) のコールバックと固定サイズの値を前提とします。

**使用例**

```python
from cplib.datastructure import ImplicitWeightBalancedTree

from operator import add
tree = ImplicitWeightBalancedTree(min, float('inf'), add, add, 0)
tree.build([5, 2, 8])
tree.reverse(0, 2)
tree.range_apply(1, 3, -4)
list(tree.iter())  # => [2, 1, 4]
tree.prod(0, 3)  # => 1
```

### `ImplicitWeightBalancedTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#implicitweightbalancedtreebuild) | 値から木構造を構築します。 | ``O(n)`` |
| [`size`](#implicitweightbalancedtreesize) | 格納されている要素の数を返します。 | O(1) |
| [`insert`](#implicitweightbalancedtreeinsert) | 位置 ``pos`` に ``value`` を挿入します。 | ``O(log n)`` |
| [`erase`](#implicitweightbalancedtreeerase) | 位置 ``pos`` にある要素を削除します。 | ``O(log n)`` |
| [`get`](#implicitweightbalancedtreeget) | 位置 ``pos`` の要素を返します。 | ``O(log n)`` |
| [`reverse`](#implicitweightbalancedtreereverse) | 区間 ``[l, r)`` を反転します。 | ``O(log n)`` |
| [`range_apply`](#implicitweightbalancedtreerange_apply) | 区間 ``[l, r)`` に遅延更新を適用して列を更新します。 | ``O(log n)`` |
| [`prod`](#implicitweightbalancedtreeprod) | 区間 ``[l, r)`` の集約値を返します。 | ``O(log n)`` |
| [`iter`](#implicitweightbalancedtreeiter) | すべての要素を順番に処理します。 | ``O(n)`` |
| [`__len__`](#implicitweightbalancedtree__len__) | 格納されている要素の数を返します。 | O(1) |
| [`__iter__`](#implicitweightbalancedtree__iter__) | 要素を順番に処理します。 | O(n) |

### `ImplicitWeightBalancedTree.build`

[ImplicitWeightBalancedTree のメソッド](#implicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L260)

```python
build(values: Iterable[ValueT]) -> None
```

値から木構造を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Iterable[ValueT]` | 初期列。 |

**時間計算量** — ``O(n)``

**戻り値** — なし。

### `ImplicitWeightBalancedTree.size`

[ImplicitWeightBalancedTree のメソッド](#implicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L285)

```python
size() -> int
```

格納されている要素の数を返します。

**戻り値** — 現在の列の要素数。

**時間計算量** — O(1)

### `ImplicitWeightBalancedTree.insert`

[ImplicitWeightBalancedTree のメソッド](#implicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L411)

```python
insert(pos: int, value: ValueT) -> None
```

位置 ``pos`` に ``value`` を挿入します。

**時間計算量** — ``O(log n)``

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `pos` | `int` | 列内の 0 始まりの位置。 |
| `value` | `ValueT` | 挿入する要素。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `ImplicitWeightBalancedTree.erase`

[ImplicitWeightBalancedTree のメソッド](#implicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L437)

```python
erase(pos: int) -> None
```

位置 ``pos`` にある要素を削除します。

**時間計算量** — ``O(log n)``

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `pos` | `int` | 列内の 0 始まりの位置。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `ImplicitWeightBalancedTree.get`

[ImplicitWeightBalancedTree のメソッド](#implicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L462)

```python
get(pos: int) -> ValueT
```

位置 ``pos`` の要素を返します。

**時間計算量** — ``O(log n)``

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `pos` | `int` | 列内の 0 始まりの位置。 |

**戻り値** — 指定位置に格納された要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `ImplicitWeightBalancedTree.reverse`

[ImplicitWeightBalancedTree のメソッド](#implicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L493)

```python
reverse(l: int, r: int) -> None
```

区間 ``[l, r)`` を反転します。

**時間計算量** — ``O(log n)``

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（含まない）。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `ImplicitWeightBalancedTree.range_apply`

[ImplicitWeightBalancedTree のメソッド](#implicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L523)

```python
range_apply(l: int, r: int, lazy_value: ActionT) -> None
```

区間 ``[l, r)`` に遅延更新を適用して列を更新します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（含まない）。 |
| `lazy_value` | `ActionT` | マッピング操作に渡される更新データ。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``0 <= l <= r <= size()`` が成立しない場合。 |

**時間計算量** — ``O(log n)``

### `ImplicitWeightBalancedTree.prod`

[ImplicitWeightBalancedTree のメソッド](#implicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L554)

```python
prod(l: int, r: int) -> ValueT
```

区間 ``[l, r)`` の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（含まない）。 |

**戻り値** — 列の順序に従って集約した値。区間が空の場合は ``e``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``0 <= l <= r <= size()`` が成立しない場合。 |

**時間計算量** — ``O(log n)``

### `ImplicitWeightBalancedTree.iter`

[ImplicitWeightBalancedTree のメソッド](#implicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L584)

```python
iter() -> Iterator[ValueT]
```

すべての要素を順番に処理します。

**時間計算量** — ``O(n)``

**戻り値** — 列の先頭から順に要素をたどるイテレータ。

### `ImplicitWeightBalancedTree.__len__`

[ImplicitWeightBalancedTree のメソッド](#implicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L297)

```python
__len__() -> int
```

格納されている要素の数を返します。

**戻り値** — 列内の要素数。

**時間計算量** — O(1)

### `ImplicitWeightBalancedTree.__iter__`

[ImplicitWeightBalancedTree のメソッド](#implicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L605)

```python
__iter__() -> Iterator[ValueT]
```

要素を順番に処理します。

**戻り値** — 格納された要素を反復処理するためのイテレータ。

**時間計算量** — O(n)

## `PersistentImplicitWeightBalancedTree`

[メソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L618)

遅延伝播付きの完全永続暗黙的重み平衡木。

各更新は新しい根を返し、以前の根も引き続き使えます。根は整数ハンドルで表し、各操作には対象の根を明示的に渡します。

```python
PersistentImplicitWeightBalancedTree(
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
    mapping: Callable[[ActionT, ValueT], ValueT],
    composition: Callable[[ActionT, ActionT], ActionT],
    id: ActionT,
    *,
    commutative: bool = False,
)
```

空の永続暗黙的重み平衡木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 集約に使う結合的演算。 |
| `e` | `ValueT` | ``op`` の単位元。 |
| `mapping` | `Callable[[ActionT, ValueT], ValueT]` | 要素または集約値に遅延更新を適用する関数。 |
| `composition` | `Callable[[ActionT, ActionT], ActionT]` | 2 つの遅延更新値を合成する関数。 |
| `id` | `ActionT` | 遅延更新の単位元。 |
| `commutative` | `bool` | True の場合は逆順の集約値を省略します。この場合 op は可換である必要があります。 |

**構築時間** — O(1)

**空間計算量** — O(N)

**計算量の記号** — ``N`` は、すべてのバージョンにわたる割り当て済みノードの総数です。

**コールバックの要件**

op は単位元 e を持つ結合演算である必要があり、可換である必要はありません。mapping(f, op(a, b)) は op(mapping(f, a), mapping(f, b)) と一致し、mapping(f, e) は e と一致する必要があります。加算のように更新が区間長に依存する場合は、その長さを ValueT に含めてください。composition(f, g) は g を先に、f を後に適用し、id は値を変えません。コールバックは入力を変更してはいけません。計算量は O(1) のコールバックと固定サイズの値を前提とします。

**使用例**

```python
from cplib.datastructure import PersistentImplicitWeightBalancedTree

from operator import add
tree = PersistentImplicitWeightBalancedTree(min, float('inf'), add, add, 0)
original = tree.new_root([3, 1, 4])
updated = tree.insert(original, 1, 2)
minimum, updated = tree.prod(updated, 0, 2)
minimum, tree.to_list(updated), tree.to_list(original)  # => (2, [3, 2, 1, 4], [3, 1, 4])
```

### `PersistentImplicitWeightBalancedTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`new_root`](#persistentimplicitweightbalancedtreenew_root) | 値から新しい根を構築して返します。 | O(n) |
| [`size`](#persistentimplicitweightbalancedtreesize) | 指定したバージョンの根が表す列の長さを返します。 | O(1) |
| [`split`](#persistentimplicitweightbalancedtreesplit) | ``root`` を最初の ``k`` 要素と残りの部分に分割します。 | O(log n) |
| [`merge`](#persistentimplicitweightbalancedtreemerge) | 2 つの根を連結します。 | O(log n) |
| [`insert`](#persistentimplicitweightbalancedtreeinsert) | ``pos`` に ``value`` を挿入した新しい根を返します。 | O(log n) |
| [`erase`](#persistentimplicitweightbalancedtreeerase) | ``pos`` 位置の要素を削除した新しい根を返します。 | O(log n) |
| [`reverse`](#persistentimplicitweightbalancedtreereverse) | ``[l, r)`` を反転した新しい根を返します。 | O(log n) |
| [`range_apply`](#persistentimplicitweightbalancedtreerange_apply) | 区間 ``[l, r)`` に遅延更新を適用した新しい根を返します。 | O(log n) |
| [`prod`](#persistentimplicitweightbalancedtreeprod) | ``[l, r)`` の集約値と、同じ列を表す復元後の根を返します。 | O(log n) |
| [`get`](#persistentimplicitweightbalancedtreeget) | ``pos`` の要素と、同じ列を表す復元後の根を返します。 | O(log n) |
| [`iter`](#persistentimplicitweightbalancedtreeiter) | バージョンの根が表す要素を走査します。 | O(n) |
| [`to_list`](#persistentimplicitweightbalancedtreeto_list) | ノードを割り当てずにバージョンの根が表す要素を返します。 | O(n) |

### `PersistentImplicitWeightBalancedTree.new_root`

[PersistentImplicitWeightBalancedTree のメソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L809)

```python
new_root(values: Iterable[ValueT]) -> int
```

値から新しい根を構築して返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Iterable[ValueT]` | 初期列。 |

**時間計算量** — O(n)

**戻り値** — 新しいバージョンの根。列が空の場合は 0。

### `PersistentImplicitWeightBalancedTree.size`

[PersistentImplicitWeightBalancedTree のメソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L847)

```python
size(root: int) -> int
```

指定したバージョンの根が表す列の長さを返します。

**戻り値** — root が表す列の要素数。

**時間計算量** — O(1)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 元のバージョンの有効な根。0 は空の列を表します。 |

### `PersistentImplicitWeightBalancedTree.split`

[PersistentImplicitWeightBalancedTree のメソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L862)

```python
split(root: int, k: int) -> tuple[int, int]
```

``root`` を最初の ``k`` 要素と残りの部分に分割します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 元のバージョンの有効な根。0 は空の列を表します。 |
| `k` | `int` | 左側の結果に含める要素数。 |

**戻り値** — 長さ k の接頭辞と残りの接尾辞を表す根の組。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `PersistentImplicitWeightBalancedTree.merge`

[PersistentImplicitWeightBalancedTree のメソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L921)

```python
merge(left_root: int, right_root: int) -> int
```

2 つの根を連結します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left_root` | `int` | 最初の列の根。 |
| `right_root` | `int` | 追加する列の根。 |

**戻り値** — 連結後の列の根。元の 2 バージョンも引き続き有効です。

### `PersistentImplicitWeightBalancedTree.insert`

[PersistentImplicitWeightBalancedTree のメソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L942)

```python
insert(root: int, pos: int, value: ValueT) -> int
```

``pos`` に ``value`` を挿入した新しい根を返します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 元のバージョンの有効な根。0 は空の列を表します。 |
| `pos` | `int` | 列内の 0 始まりの位置。 |
| `value` | `ValueT` | 挿入する要素。 |

**戻り値** — 更新後のバージョンの根。更新前のバージョンも引き続き使えます。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `PersistentImplicitWeightBalancedTree.erase`

[PersistentImplicitWeightBalancedTree のメソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L965)

```python
erase(root: int, pos: int) -> int
```

``pos`` 位置の要素を削除した新しい根を返します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 元のバージョンの有効な根。0 は空の列を表します。 |
| `pos` | `int` | 列内の 0 始まりの位置。 |

**戻り値** — 更新後のバージョンの根。更新前のバージョンも引き続き使えます。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `PersistentImplicitWeightBalancedTree.reverse`

[PersistentImplicitWeightBalancedTree のメソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L988)

```python
reverse(root: int, l: int, r: int) -> int
```

``[l, r)`` を反転した新しい根を返します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 元のバージョンの有効な根。0 は空の列を表します。 |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（含まない）。 |

**戻り値** — 更新後のバージョンの根。更新前のバージョンも引き続き使えます。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `PersistentImplicitWeightBalancedTree.range_apply`

[PersistentImplicitWeightBalancedTree のメソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L1016)

```python
range_apply(root: int, l: int, r: int, lazy_value: ActionT) -> int
```

区間 ``[l, r)`` に遅延更新を適用した新しい根を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 元のバージョンの有効な根。 |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（含まない）。 |
| `lazy_value` | `ActionT` | マッピング操作に渡される更新データ。 |

**戻り値**

更新後のバージョンの根。区間が空なら ``root``。元のバージョンは変わりません。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``0 <= l <= r <= size(root)`` が成立しない場合。 |

**空間計算量** — 空でない範囲の場合、追加のノードが O(log n) 個必要です。

**時間計算量** — O(log n)

### `PersistentImplicitWeightBalancedTree.prod`

[PersistentImplicitWeightBalancedTree のメソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L1049)

```python
prod(root: int, l: int, r: int) -> tuple[ValueT, int]
```

``[l, r)`` の集約値と、同じ列を表す復元後の根を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 元のバージョンの有効な根。 |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（含まない）。 |

**戻り値**

``(aggregate, restored_root)`` の組。aggregate は列の順序に従って集約した値で、空区間では ``e`` です。元の根と復元後の根はどちらも元の列を表し、引き続き使えます。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``0 <= l <= r <= size(root)`` が成立しない場合。 |

**空間計算量** — 空でない範囲の場合、追加のノードが O(log n) 個必要です。

**時間計算量** — O(log n)

### `PersistentImplicitWeightBalancedTree.get`

[PersistentImplicitWeightBalancedTree のメソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L1081)

```python
get(root: int, pos: int) -> tuple[ValueT, int]
```

``pos`` の要素と、同じ列を表す復元後の根を返します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 元のバージョンの有効な根。0 は空の列を表します。 |
| `pos` | `int` | 列内の 0 始まりの位置。 |

**戻り値** — (``value``, ``restored_root``) の組。どちらの根も変更前と同じ列を表します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `PersistentImplicitWeightBalancedTree.iter`

[PersistentImplicitWeightBalancedTree のメソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L1101)

```python
iter(root: int) -> Iterator[ValueT]
```

バージョンの根が表す要素を走査します。

**時間計算量** — O(n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 元のバージョンの有効な根。0 は空の列を表します。 |

**戻り値** — 列の先頭から順に要素をたどるイテレータ。

**空間計算量** — 補助領域は O(log n)。木のノードは新たに確保しません。

### `PersistentImplicitWeightBalancedTree.to_list`

[PersistentImplicitWeightBalancedTree のメソッド](#persistentimplicitweightbalancedtree-メソッド) · [ソース](../wbtree.py#L1136)

```python
to_list(root: int) -> list[ValueT]
```

ノードを割り当てずにバージョンの根が表す要素を返します。

**時間計算量** — O(n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 元のバージョンの有効な根。0 は空の列を表します。 |

**戻り値** — 指定したバージョンの要素を列の先頭から順に返します。

**空間計算量** — 結果の格納に O(n)、走査の補助領域に O(log n)。木のノードは新たに確保しません。
