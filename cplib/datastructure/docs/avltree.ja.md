<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.avltree

[English](avltree.md)

[パッケージガイド](../README.ja.md) · [ソース](../avltree.py)

[`AVLTree`](#avltree) · [`ImplicitAVLTree`](#implicitavltree) · [`PersistentImplicitAVLTree`](#persistentimplicitavltree)

## `AVLTree`

[メソッド](#avltree-メソッド) · [ソース](../avltree.py#L10) · [Library Checker · ordered_set.avl](../../../test/library_checker/ordered_set.avl.test.py)

順序付き集合演算のための AVL 木実装。

重複しないキーを格納し、部分木の高さに基づいて平衡を保ちます。木の高さはキー数に対して対数的です。ノードの情報はフィールドごとの配列に格納し、添字 ``0`` はノードが存在しないことを表します。

```python
AVLTree()
```

空の AVL 木を初期化します。

**構築時間** — O(1)

**空間計算量**

直近の構築以降の最大キー数を m として O(m + 1)。削除済みノードのスロットは再利用のために保持します。

**計算量の記号** — ``n`` は保存されているキーの数です。

**使用例**

```python
from cplib.datastructure import AVLTree

tree = AVLTree()
tree.build([7, 2, 5])
tree.add(5)  # Keys are unique.  => False
tree.bisect_left(4), tree.successor(4)  # => (1, 5)
list(tree.iter())  # => [2, 5, 7]
```

### `AVLTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#avltreebuild) | キーから木を構築します。 | is_sorted=True の場合は O(k)、それ以外の場合は O(k log k) となります。ここで k は keys の長さを表します。 |
| [`size`](#avltreesize) | 格納されているキー数を返します。 | O(1) |
| [`add`](#avltreeadd) | キーを追加します。 | ``O(log n)`` |
| [`discard`](#avltreediscard) | 指定した値が存在する場合に削除します。 | n を格納キー数として O(log n)。 |
| [`remove`](#avltreeremove) | キーを削除します。 | ``O(log n)`` |
| [`contains`](#avltreecontains) | ``key`` が存在するかどうかを返します。 | ``O(log n)`` |
| [`index`](#avltreeindex) | キーを昇順に並べたとき、``key`` が最初に現れる位置の添字を返します。 | n を格納要素数として O(log n)。 |
| [`bisect_left`](#avltreebisect_left) | ``key`` より小さい要素の個数を返します。 | n を格納要素数として O(log n)。 |
| [`bisect_right`](#avltreebisect_right) | ``key`` 以下の要素の数を返します。 | n を格納要素数として O(log n)。 |
| [`successor`](#avltreesuccessor) | ``key`` 以上の最小の格納キーを返します。 | n を格納キー数として O(log n)。 |
| [`predecessor`](#avltreepredecessor) | ``key`` 以下の最大の格納キーを返します。 | n を格納キー数として O(log n)。 |
| [`get`](#avltreeget) | キーを昇順に並べたときの添字 ``index`` にあるキーを返します。 | ``O(log n)`` |
| [`iter`](#avltreeiter) | ソート順ですべてのキーを走査します。 | ``O(n)`` |
| [`__len__`](#avltree__len__) | 格納されているキー数を返します。 | O(1) |
| [`__iter__`](#avltree__iter__) | キーを昇順に走査します。 | O(n) |

### `AVLTree.build`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L151)

```python
build(keys: list[KeyT], is_sorted: bool = False) -> None
```

キーから木を構築します。

どちらも相手より小さくないキーを同じものとみなし、重複を除きます。以前の内容とノードプールは破棄します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `keys` | `list[KeyT]` | 保存するキー。 |
| `is_sorted` | `bool` | True の場合、``keys`` はすでにソート済みとみなされます。 |

**時間計算量**

is_sorted=True の場合は O(k)、それ以外の場合は O(k log k) となります。ここで k は keys の長さを表します。

**戻り値** — なし。

### `AVLTree.size`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L180)

```python
size() -> int
```

格納されているキー数を返します。

**時間計算量** — O(1)

**戻り値** — 保存されているキーの数。

### `AVLTree.add`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L204)

```python
add(key: KeyT, validity_check: bool = True) -> bool
```

キーを追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `KeyT` | 追加するキー。 |
| `validity_check` | `bool` | False の場合、呼び出し元はキーが存在しないことを保証してください。 |

**戻り値** — 追加した場合 True、そうでなければ False。``validity_check=False`` なら成功を前提とします。

**注意点**

``validity_check=False`` を指定すると、既存のキーを挿入することで集合の不変条件が破られます。このオプションは、キーが確実に存在しない場合にのみ使用してください。

**時間計算量** — ``O(log n)``

### `AVLTree.discard`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L323)

```python
discard(key: KeyT) -> bool
```

指定した値が存在する場合に削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `KeyT` | 削除する値。 |

**戻り値** — 削除した場合は True、そうでなければ False。

**時間計算量** — n を格納キー数として O(log n)。

### `AVLTree.remove`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L372)

```python
remove(key: KeyT) -> None
```

キーを削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `KeyT` | 削除するキー。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | ``key`` が存在しない場合。 |

**時間計算量** — ``O(log n)``

### `AVLTree.contains`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L391)

```python
contains(key: KeyT) -> bool
```

``key`` が存在するかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `KeyT` | 検索するキー。 |

**時間計算量** — ``O(log n)``

**戻り値** — 順序比較で等価なキーが存在する場合は True、そうでなければ False。

### `AVLTree.index`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L414)

```python
index(key: KeyT) -> int
```

キーを昇順に並べたとき、``key`` が最初に現れる位置の添字を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `KeyT` | 検索値。 |

**戻り値** — 最初に出現する位置の添字（0 始まり）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 値が存在しない場合。 |

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — n を格納要素数として O(log n)。

### `AVLTree.bisect_left`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L446)

```python
bisect_left(key: KeyT) -> int
```

``key`` より小さい要素の個数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `KeyT` | 検索値。 |

**戻り値** — ソート順での挿入位置（0 からサイズまで）。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — n を格納要素数として O(log n)。

### `AVLTree.bisect_right`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L477)

```python
bisect_right(key: KeyT) -> int
```

``key`` 以下の要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `KeyT` | 検索値。 |

**戻り値** — ソート順での挿入位置（0 からサイズまで）。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — n を格納要素数として O(log n)。

### `AVLTree.successor`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L508)

```python
successor(key: KeyT, inclusive: bool = True) -> KeyT | None
```

``key`` 以上の最小の格納キーを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `KeyT` | 検索キー。未登録のキーも指定できます。 |
| `inclusive` | `bool` | False の場合、検索キーよりも厳密に大きいキーを要求します。 |

**戻り値** — 一致する格納キー。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索キーと順序同値なキーをすべて飛ばします。

**時間計算量** — n を格納キー数として O(log n)。

**空間計算量** — O(1) の補助記憶領域。

### `AVLTree.predecessor`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L540)

```python
predecessor(key: KeyT, inclusive: bool = True) -> KeyT | None
```

``key`` 以下の最大の格納キーを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `KeyT` | 検索キー。未登録のキーも指定できます。 |
| `inclusive` | `bool` | False の場合、検索キーよりも厳密に小さいキーを要求します。 |

**戻り値** — 一致する格納キー。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索キーと順序同値なキーをすべて飛ばします。

**時間計算量** — n を格納キー数として O(log n)。

**空間計算量** — O(1) の補助記憶領域。

### `AVLTree.get`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L572)

```python
get(index: int) -> KeyT
```

キーを昇順に並べたときの添字 ``index`` にあるキーを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `index` | `int` | 昇順に並べたときの添字（0 始まり）。 |

**戻り値** — ``index`` で指定されたキー。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | index が [0, size()) の範囲外の場合。 |

**時間計算量** — ``O(log n)``

### `AVLTree.iter`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L602)

```python
iter() -> Iterator[KeyT]
```

ソート順ですべてのキーを走査します。

**時間計算量** — ``O(n)``

**戻り値** — 昇順でキーを反復処理するイテレータです。

### `AVLTree.__len__`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L192)

```python
__len__() -> int
```

格納されているキー数を返します。

**戻り値** — 木内のキーの数。

**時間計算量** — O(1)

### `AVLTree.__iter__`

[AVLTree のメソッド](#avltree-メソッド) · [ソース](../avltree.py#L622)

```python
__iter__() -> Iterator[KeyT]
```

キーを昇順に走査します。

**戻り値** — 格納されているキーを走査するイテレータ。

**時間計算量** — O(n)

## `ImplicitAVLTree`

[メソッド](#implicitavltree-メソッド) · [ソース](../avltree.py#L635) · [Library Checker · dynamic_sequence_range_affine_range_sum.avl](../../../test/library_checker/dynamic_sequence_range_affine_range_sum.avl.test.py)

列操作用の遅延伝播付き暗黙的 AVL 木。

位置は部分木の大きさで表します。挿入、削除、区間の逆順化、区間更新、区間集約に対応し、木の高さは最悪時も要素数に対して対数です。ノードの情報はフィールドごとの配列に格納し、添字 ``0`` はノードが存在しないことを表します。

```python
ImplicitAVLTree(
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
    mapping: Callable[[ActionT, ValueT], ValueT],
    composition: Callable[[ActionT, ActionT], ActionT],
    id: ActionT,
    *,
    commutative: bool = False,
)
```

空の暗黙的 AVL 木を初期化します。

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
from cplib.datastructure import ImplicitAVLTree

from operator import add
tree = ImplicitAVLTree(min, float('inf'), add, add, 0)
tree.build([5, 2, 8])
tree.reverse(0, 2)
tree.range_apply(1, 3, -4)
list(tree.iter())  # => [2, 1, 4]
tree.prod(0, 3)  # => 1
```

### `ImplicitAVLTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#implicitavltreebuild) | 値から木構造を構築します。 | ``O(n)`` |
| [`size`](#implicitavltreesize) | 格納されている要素の数を返します。 | O(1) |
| [`insert`](#implicitavltreeinsert) | 位置 ``pos`` に ``value`` を挿入します。 | ``O(log n)`` |
| [`erase`](#implicitavltreeerase) | 位置 ``pos`` にある要素を削除します。 | ``O(log n)`` |
| [`get`](#implicitavltreeget) | 位置 ``pos`` の要素を返します。 | ``O(log n)`` |
| [`reverse`](#implicitavltreereverse) | 区間 ``[l, r)`` を反転します。 | ``O(log n)`` |
| [`range_apply`](#implicitavltreerange_apply) | 区間 ``[l, r)`` に遅延更新を適用して列を更新します。 | ``O(log n)`` |
| [`prod`](#implicitavltreeprod) | 区間 ``[l, r)`` の集約値を返します。 | ``O(log n)`` |
| [`iter`](#implicitavltreeiter) | すべての要素を順番に処理します。 | ``O(n)`` |
| [`__len__`](#implicitavltree__len__) | 格納されている要素の数を返します。 | O(1) |
| [`__iter__`](#implicitavltree__iter__) | 要素を順番に処理します。 | O(n) |

### `ImplicitAVLTree.build`

[ImplicitAVLTree のメソッド](#implicitavltree-メソッド) · [ソース](../avltree.py#L890)

```python
build(values: Iterable[ValueT]) -> None
```

値から木構造を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Iterable[ValueT]` | 初期列。 |

**時間計算量** — ``O(n)``

**戻り値** — なし。

### `ImplicitAVLTree.size`

[ImplicitAVLTree のメソッド](#implicitavltree-メソッド) · [ソース](../avltree.py#L916)

```python
size() -> int
```

格納されている要素の数を返します。

**戻り値** — 現在の列の要素数。

**時間計算量** — O(1)

### `ImplicitAVLTree.insert`

[ImplicitAVLTree のメソッド](#implicitavltree-メソッド) · [ソース](../avltree.py#L1042)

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

### `ImplicitAVLTree.erase`

[ImplicitAVLTree のメソッド](#implicitavltree-メソッド) · [ソース](../avltree.py#L1068)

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

### `ImplicitAVLTree.get`

[ImplicitAVLTree のメソッド](#implicitavltree-メソッド) · [ソース](../avltree.py#L1093)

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

### `ImplicitAVLTree.reverse`

[ImplicitAVLTree のメソッド](#implicitavltree-メソッド) · [ソース](../avltree.py#L1124)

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

### `ImplicitAVLTree.range_apply`

[ImplicitAVLTree のメソッド](#implicitavltree-メソッド) · [ソース](../avltree.py#L1154)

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

### `ImplicitAVLTree.prod`

[ImplicitAVLTree のメソッド](#implicitavltree-メソッド) · [ソース](../avltree.py#L1185)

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

### `ImplicitAVLTree.iter`

[ImplicitAVLTree のメソッド](#implicitavltree-メソッド) · [ソース](../avltree.py#L1215)

```python
iter() -> Iterator[ValueT]
```

すべての要素を順番に処理します。

**時間計算量** — ``O(n)``

**戻り値** — 列の先頭から順に要素をたどるイテレータ。

### `ImplicitAVLTree.__len__`

[ImplicitAVLTree のメソッド](#implicitavltree-メソッド) · [ソース](../avltree.py#L928)

```python
__len__() -> int
```

格納されている要素の数を返します。

**戻り値** — 列内の要素数。

**時間計算量** — O(1)

### `ImplicitAVLTree.__iter__`

[ImplicitAVLTree のメソッド](#implicitavltree-メソッド) · [ソース](../avltree.py#L1236)

```python
__iter__() -> Iterator[ValueT]
```

要素を順番に処理します。

**戻り値** — 格納された要素を反復処理するためのイテレータ。

**時間計算量** — O(n)

## `PersistentImplicitAVLTree`

[メソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1249)

遅延伝播付きの完全永続暗黙的 AVL 木。

更新ごとに新しい根を返し、以前の根も引き続き使えます。根は整数ハンドルで表します。区間コピー、区間更新、区間集約などに使える永続的な列です。

```python
PersistentImplicitAVLTree(
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
    mapping: Callable[[ActionT, ValueT], ValueT],
    composition: Callable[[ActionT, ActionT], ActionT],
    id: ActionT,
    *,
    commutative: bool = False,
)
```

空の永続暗黙的 AVL 木を初期化します。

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
from cplib.datastructure import PersistentImplicitAVLTree

from operator import add
tree = PersistentImplicitAVLTree(min, float('inf'), add, add, 0)
original = tree.new_root([3, 1, 4])
updated = tree.insert(original, 1, 2)
minimum, updated = tree.prod(updated, 0, 2)
minimum, tree.to_list(updated), tree.to_list(original)  # => (2, [3, 2, 1, 4], [3, 1, 4])
```

### `PersistentImplicitAVLTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`new_root`](#persistentimplicitavltreenew_root) | 値から新しい根を構築して返します。 | O(n) |
| [`size`](#persistentimplicitavltreesize) | 指定したバージョンの根が表す列の長さを返します。 | O(1) |
| [`split`](#persistentimplicitavltreesplit) | ``root`` を最初の ``k`` 要素と残りの部分に分割します。 | O(log n) |
| [`merge`](#persistentimplicitavltreemerge) | 2 つの根を連結します。 | O(log n) |
| [`insert`](#persistentimplicitavltreeinsert) | ``pos`` に ``value`` を挿入した新しい根を返します。 | O(log n) |
| [`erase`](#persistentimplicitavltreeerase) | ``pos`` 位置の要素を削除した新しい根を返します。 | O(log n) |
| [`reverse`](#persistentimplicitavltreereverse) | ``[l, r)`` を反転した新しい根を返します。 | O(log n) |
| [`range_apply`](#persistentimplicitavltreerange_apply) | 区間 ``[l, r)`` に遅延更新を適用した新しい根を返します。 | O(log n) |
| [`prod`](#persistentimplicitavltreeprod) | ``[l, r)`` の集約値と、同じ列を表す復元後の根を返します。 | O(log n) |
| [`get`](#persistentimplicitavltreeget) | ``pos`` の要素と、同じ列を表す復元後の根を返します。 | O(log n) |
| [`iter`](#persistentimplicitavltreeiter) | バージョンの根が表す要素を走査します。 | O(n) |
| [`to_list`](#persistentimplicitavltreeto_list) | ノードを割り当てずにバージョンの根が表す要素を返します。 | O(n) |

### `PersistentImplicitAVLTree.new_root`

[PersistentImplicitAVLTree のメソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1438)

```python
new_root(values: Iterable[ValueT]) -> int
```

値から新しい根を構築して返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Iterable[ValueT]` | 初期列。 |

**時間計算量** — O(n)

**戻り値** — 新しいバージョンの根。列が空の場合は 0。

### `PersistentImplicitAVLTree.size`

[PersistentImplicitAVLTree のメソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1476)

```python
size(root: int) -> int
```

指定したバージョンの根が表す列の長さを返します。

**戻り値** — root が表す列の要素数。

**時間計算量** — O(1)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 元のバージョンの有効な根。0 は空の列を表します。 |

### `PersistentImplicitAVLTree.split`

[PersistentImplicitAVLTree のメソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1491)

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

### `PersistentImplicitAVLTree.merge`

[PersistentImplicitAVLTree のメソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1550)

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

### `PersistentImplicitAVLTree.insert`

[PersistentImplicitAVLTree のメソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1571)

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

### `PersistentImplicitAVLTree.erase`

[PersistentImplicitAVLTree のメソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1594)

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

### `PersistentImplicitAVLTree.reverse`

[PersistentImplicitAVLTree のメソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1617)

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

### `PersistentImplicitAVLTree.range_apply`

[PersistentImplicitAVLTree のメソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1645)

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

### `PersistentImplicitAVLTree.prod`

[PersistentImplicitAVLTree のメソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1678)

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

### `PersistentImplicitAVLTree.get`

[PersistentImplicitAVLTree のメソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1710)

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

### `PersistentImplicitAVLTree.iter`

[PersistentImplicitAVLTree のメソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1730)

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

### `PersistentImplicitAVLTree.to_list`

[PersistentImplicitAVLTree のメソッド](#persistentimplicitavltree-メソッド) · [ソース](../avltree.py#L1765)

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
