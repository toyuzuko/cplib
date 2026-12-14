<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.treap

[English](treap.md)

[パッケージガイド](../README.ja.md) · [ソース](../treap.py)

[`ImplicitTreap`](#implicittreap) · [`Treap`](#treap) · [`TreapMultiset`](#treapmultiset) · [`SegmentedImplicitTreap`](#segmentedimplicittreap)

## `ImplicitTreap`

[メソッド](#implicittreap-メソッド) · [ソース](../treap.py#L8) · [Library Checker · dynamic_sequence_range_affine_range_sum](../../../test/library_checker/dynamic_sequence_range_affine_range_sum.test.py) · [Library Checker · range_reverse_range_sum](../../../test/library_checker/range_reverse_range_sum.test.py)

列操作用の遅延伝播付き暗黙的 Treap。

Treap（tree + heap）は、ランダムな優先度で平衡を保つランダム化二分探索木です。この暗黙版はキーを明示せず、位置をキーとして使うため、列操作に適しています。

```python
ImplicitTreap(
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
    mapping: Callable[[ActionT, ValueT], ValueT],
    composition: Callable[[ActionT, ActionT], ActionT],
    id: ActionT,
    *,
    commutative: bool = False,
)
```

要素なしで、モノイド演算を使う ImplicitTreap を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | ValueT に対する二項演算（結合法則を満たす必要あり） |
| `e` | `ValueT` | 演算 op の単位元。 |
| `mapping` | `Callable[[ActionT, ValueT], ValueT]` | ActionT 型の遅延更新値を ValueT 型の要素に適用する関数。 |
| `composition` | `Callable[[ActionT, ActionT], ActionT]` | ActionT に対する二項演算（結合法則を満たす必要あり） |
| `id` | `ActionT` | composition の単位元。 |
| `commutative` | `bool` | True の場合は逆順の集約値を省略します。この場合 op は可換である必要があります。 |

**構築時間** — O(1)

**時間計算量**

- `insert`・`erase` は期待 `O(log n)`。
- `get`・`prod` は期待 `O(log n)`。
- `reverse`・`range_apply` は期待 `O(log n)`。
- `build` は `O(n)`。

**型パラメータ**

ValueT: 要素の型。op に関してモノイドを成す必要があります。ActionT: 遅延更新値の型。合成に関してモノイドを成す必要があります。

**使用例**

```python
from cplib.datastructure import ImplicitTreap

# Range sum with range add
def op(a, b): return (a[0] + b[0], a[1] + b[1])
def mapping(f, x): return (x[0] + f * x[1], x[1])
def composition(f, g): return f + g
treap = ImplicitTreap(op, (0, 0), mapping, composition, 0)
treap.build([(x, 1) for x in [1, 2, 3, 4, 5]])
treap.range_apply(1, 4, 10)  # Add 10 to elements at positions [1, 4)
print(treap.prod(0, 5)[0])  # Sum of all elements  => 45
```

**空間計算量** — 前回の build 以降の最大要素数を m として O(m)。削除済みスロットは再利用します。

**コールバックの要件**

op は単位元 e を持つ結合演算である必要があり、可換である必要はありません。mapping(f, op(a, b)) は op(mapping(f, a), mapping(f, b)) と一致し、mapping(f, e) は e と一致する必要があります。加算のように更新が区間長に依存する場合は、その長さを ValueT に含めてください。composition(f, g) は g を先に、f を後に適用し、id は値を変えません。コールバックは入力を変更してはいけません。計算量は O(1) のコールバックと固定サイズの値を前提とします。

### `ImplicitTreap` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#implicittreapbuild) | 配列から Treap を構築します。 | n = len(arr) として O(n)。 |
| [`size`](#implicittreapsize) | Treap の要素数を取得します。 | O(1) |
| [`insert`](#implicittreapinsert) | 要素を指定した位置に挿入します。 | 期待計算量 ``O(log n)``。 |
| [`erase`](#implicittreaperase) | 指定位置の要素を削除します。 | 期待計算量 ``O(log n)``。 |
| [`get`](#implicittreapget) | 指定した位置の要素を取得します。 | 期待計算量 ``O(log n)``。 |
| [`reverse`](#implicittreapreverse) | 区間 [l, r) の要素の順序を逆にします。 | 期待計算量 ``O(log n)``。 |
| [`range_apply`](#implicittreaprange_apply) | 区間 ``[l, r)`` に遅延更新を適用して列を更新します。 | 期待計算量 ``O(log n)``。 |
| [`prod`](#implicittreapprod) | モノイド演算を用いて範囲 [l, r) の積を求めます。 | 期待計算量 ``O(log n)``。 |
| [`iter`](#implicittreapiter) | すべての要素を順番に処理します。 | ``O(n)`` |

### `ImplicitTreap.build`

[ImplicitTreap のメソッド](#implicittreap-メソッド) · [ソース](../treap.py#L217)

```python
build(arr: list[ValueT]) -> None
```

配列から Treap を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[ValueT]` | Treap の構築元となる配列。 |

**注意点** — ヒープ条件を保つように最適化して構築します。

**時間計算量** — n = len(arr) として O(n)。

**戻り値** — なし。

### `ImplicitTreap.size`

[ImplicitTreap のメソッド](#implicittreap-メソッド) · [ソース](../treap.py#L281)

```python
size() -> int
```

Treap の要素数を取得します。

**戻り値** — 要素数

**時間計算量** — O(1)

### `ImplicitTreap.insert`

[ImplicitTreap のメソッド](#implicittreap-メソッド) · [ソース](../treap.py#L293)

```python
insert(pos: int, x: ValueT) -> None
```

要素を指定した位置に挿入します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `pos` | `int` | 挿入位置 (0 始まり添字) |
| `x` | `ValueT` | 挿入する要素 |

**時間計算量** — 期待計算量 ``O(log n)``。

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `ImplicitTreap.erase`

[ImplicitTreap のメソッド](#implicittreap-メソッド) · [ソース](../treap.py#L315)

```python
erase(pos: int) -> None
```

指定位置の要素を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `pos` | `int` | 削除位置（0 始まり）。 |

**時間計算量** — 期待計算量 ``O(log n)``。

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `ImplicitTreap.get`

[ImplicitTreap のメソッド](#implicittreap-メソッド) · [ソース](../treap.py#L342)

```python
get(pos: int) -> ValueT
```

指定した位置の要素を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `pos` | `int` | 取得位置（0 始まり）。 |

**戻り値** — 位置にある要素

**時間計算量** — 期待計算量 ``O(log n)``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `ImplicitTreap.reverse`

[ImplicitTreap のメソッド](#implicittreap-メソッド) · [ソース](../treap.py#L373)

```python
reverse(l: int, r: int) -> None
```

区間 [l, r) の要素の順序を逆にします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左境界（含む） |
| `r` | `int` | 右端（含まない）。 |

**時間計算量** — 期待計算量 ``O(log n)``。

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `ImplicitTreap.range_apply`

[ImplicitTreap のメソッド](#implicittreap-メソッド) · [ソース](../treap.py#L400)

```python
range_apply(l: int, r: int, x: ActionT) -> None
```

区間 ``[l, r)`` に遅延更新を適用して列を更新します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端（含む）。``0 <= l <= r <= size()`` が必要です。 |
| `r` | `int` | 右端（含まない）。 |
| `x` | `ActionT` | マッピング操作に渡される更新データ。 |

**戻り値** — なし。

**時間計算量** — 期待計算量 ``O(log n)``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `ImplicitTreap.prod`

[ImplicitTreap のメソッド](#implicittreap-メソッド) · [ソース](../treap.py#L426)

```python
prod(l: int, r: int, *, reverse: bool = False) -> ValueT
```

モノイド演算を用いて範囲 [l, r) の積を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左境界（含む） |
| `r` | `int` | 右端（含まない）。 |
| `reverse` | `bool` | 要素の並びを変えず、右から左へ集約します。 |

**戻り値** — 区間内の要素の積

**時間計算量** — 期待計算量 ``O(log n)``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置または半開区間が列の範囲外にある場合。 |

### `ImplicitTreap.iter`

[ImplicitTreap のメソッド](#implicittreap-メソッド) · [ソース](../treap.py#L453)

```python
iter() -> Iterator[ValueT]
```

すべての要素を順番に処理します。

**時間計算量** — ``O(n)``

**戻り値** — 列の先頭から順に要素をたどるイテレータ。

## `Treap`

[メソッド](#treap-メソッド) · [ソース](../treap.py#L475) · [AOJ · ITP2_8_C](../../../test/aoj/ITP2_8_C.test.py) · [AOJ · ITP2_8_D](../../../test/aoj/ITP2_8_D.test.py) · [Library Checker · majority_voting](../../../test/library_checker/majority_voting.test.py)

Treap を使った順序付き集合です。

Treap（tree + heap）は、キーについては二分探索木の条件を、ランダムに割り当てた優先度についてはヒープの条件を満たす木です。順序付き集合への挿入や削除などの操作を期待 O(log n) 時間で行えます。

```python
Treap()
```

空の Treap を初期化します。

**構築時間** — O(1)

**時間計算量**

- `add`・`discard`・`remove` は期待 `O(log n)`。
- `contains`・`get` は期待 `O(log n)`。
- `bisect_left`・`bisect_right` は期待 `O(log n)`。
- `successor`・`predecessor` は期待 `O(log n)`。
- `build` は期待 `O(n log n)`。

**型パラメータ** — KeyT: 比較演算をサポートする型

**使用例**

```python
from cplib.datastructure import Treap

treap = Treap[int]()
treap.add(5)  # => True
treap.add(3)  # => True
treap.add(7)  # => True
print(treap.size())  # 3
print(treap.contains(5))  # => True
idx = treap.bisect_left(4)
val = treap.successor(4)
print(val)  # 5 (smallest element >= 4)
```

**注意点**

キーは、一方が他方より小さいとはいえない場合に順序同値です。同値判定に __eq__ は不要です。ノード番号 ``0`` は欠損ノードで、そのキーは読みません。キー配列は空で始まり、最初のノード確保時にスロット 0 にも最初のキーを格納するため、格納キーの型は KeyT のままです。

**空間計算量**

前回の build 以降の最大格納キー数を m として O(m)。削除済みノードスロットは後の挿入で再利用します。

### `Treap` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#treapbuild) | ``keys`` に含まれる一意の値でセットを置き換えます。 | O(n log n) または is_sorted=True の場合は O(n) となります。ここで、n = len(keys) です。 |
| [`size`](#treapsize) | Treap の要素数を取得します。 | O(1) |
| [`iter`](#treapiter) | ソート順ですべての要素を走査します。 | ``O(n)`` |
| [`iter_range`](#treapiter_range) | ``left <= x <= right`` を満たすキーを走査します。 | 期待される時間計算量は ``O(log n + k)`` です。ここで ``k`` は返されたキーの数を表します。 |
| [`add`](#treapadd) | Treap にキーを追加します。 | 期待計算量 ``O(log n)``。 |
| [`discard`](#treapdiscard) | 指定した値が存在する場合に削除します。 | 格納キー数を n として期待 O(log n)。 |
| [`remove`](#treapremove) | Treap からキーを削除します。 | 期待計算量 ``O(log n)``。 |
| [`index`](#treapindex) | キーを昇順に並べたとき、``k`` が最初に現れる位置の添字を返します。 | 格納要素数を n として期待 O(log n)。 |
| [`bisect_left`](#treapbisect_left) | ``k`` より小さい要素の個数を返します。 | 格納要素数を n として期待 O(log n)。 |
| [`bisect_right`](#treapbisect_right) | ``k`` 以下の要素の数を返します。 | 格納要素数を n として期待 O(log n)。 |
| [`successor`](#treapsuccessor) | ``k`` 以上の最小の格納キーを返します。 | 格納キー数を n として期待 O(log n)。 |
| [`predecessor`](#treappredecessor) | ``k`` 以下の最大の格納キーを返します。 | 格納キー数を n として期待 O(log n)。 |
| [`contains`](#treapcontains) | Treap に key があるか確認します。 | 期待計算量 ``O(log n)``。 |
| [`get`](#treapget) | 添字位置で要素を取得します（0 始まり）。 | 期待計算量 ``O(log n)``。 |

### `Treap.build`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L572)

```python
build(keys: list[KeyT], is_sorted: bool = False) -> None
```

``keys`` に含まれる一意の値でセットを置き換えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `keys` | `list[KeyT]` | 保存するキー。重複するキーは削除されます。空のリストを指定するとセットがクリアされます。 |
| `is_sorted` | `bool` | True の場合、キーがすでにソート済みであると仮定します。 |

**戻り値** — なし。

**注意点** — ヒープ条件を保つように最適化して構築します。

**時間計算量** — O(n log n) または is_sorted=True の場合は O(n) となります。ここで、n = len(keys) です。

### `Treap.size`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L742)

```python
size() -> int
```

Treap の要素数を取得します。

**戻り値** — 要素数

**時間計算量** — O(1)

### `Treap.iter`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L754)

```python
iter() -> Iterator[KeyT]
```

ソート順ですべての要素を走査します。

**戻り値** — 格納されたキーを昇順に走査するイテレータ。

**時間計算量** — ``O(n)``

### `Treap.iter_range`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L766)

```python
iter_range(left: KeyT, right: KeyT) -> Iterator[KeyT]
```

``left <= x <= right`` を満たすキーを走査します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `KeyT` | 下限（この値を含みます）。 |
| `right` | `KeyT` | 上限（この値を含みます）。 |

**戻り値** — 条件を満たすキーを昇順にたどるイテレータ。

**時間計算量** — 期待される時間計算量は ``O(log n + k)`` です。ここで ``k`` は返されたキーの数を表します。

**空間計算量** — 走査スタックの領域は期待 O(log n)。

### `Treap.add`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L803)

```python
add(k: KeyT, validity_check: bool = True) -> bool
```

Treap にキーを追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 追加するキー |
| `validity_check` | `bool` | False の場合、呼び出し元はキーが存在しないことを保証してください。 |

**戻り値** — 追加した場合 True、そうでなければ False。``validity_check=False`` なら成功を前提とします。

**注意点**

``validity_check=False`` を指定すると、既存のキーを挿入することで集合の不変条件が破られます。このオプションは、キーが確実に存在しない場合にのみ使用してください。

**時間計算量** — 期待計算量 ``O(log n)``。

### `Treap.discard`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L831)

```python
discard(k: KeyT, validity_check: bool = True) -> bool
```

指定した値が存在する場合に削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 削除する値。 |
| `validity_check` | `bool` | `False` を指定する場合は、キーが存在することを呼び出し側で保証してください。 |

**戻り値** — 削除した場合 True、そうでなければ False。``validity_check=False`` なら成功を前提とします。

**注意点**

``validity_check=False`` で存在しないキーを渡すと事前条件違反です。戻り値はその条件を検査しません。どちらのモードも分割・併合を行い、False では欠落キーの確認だけを省略します。

**使用例**

```python
from cplib.datastructure import Treap

tree = Treap[int]()
tree.add(5, validity_check=False)  # => True
tree.discard(5, validity_check=False)  # => True
tree.discard(5)  # => False
```

**時間計算量** — 格納キー数を n として期待 O(log n)。

### `Treap.remove`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L868)

```python
remove(k: KeyT) -> None
```

Treap からキーを削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 削除するキー。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | ``k`` が存在しない場合。 |

**時間計算量** — 期待計算量 ``O(log n)``。

### `Treap.index`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L887)

```python
index(k: KeyT) -> int
```

キーを昇順に並べたとき、``k`` が最初に現れる位置の添字を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 検索値。 |

**戻り値** — 最初に出現する位置の添字（0 始まり）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 値が存在しない場合。 |

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — 格納要素数を n として期待 O(log n)。

### `Treap.bisect_left`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L919)

```python
bisect_left(k: KeyT) -> int
```

``k`` より小さい要素の個数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 検索値。 |

**戻り値** — ソート順での挿入位置（0 からサイズまで）。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — 格納要素数を n として期待 O(log n)。

### `Treap.bisect_right`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L950)

```python
bisect_right(k: KeyT) -> int
```

``k`` 以下の要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 検索値。 |

**戻り値** — ソート順での挿入位置（0 からサイズまで）。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — 格納要素数を n として期待 O(log n)。

### `Treap.successor`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L981)

```python
successor(k: KeyT, inclusive: bool = True) -> KeyT | None
```

``k`` 以上の最小の格納キーを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 検索キー。未登録のキーも指定できます。 |
| `inclusive` | `bool` | False の場合、検索キーよりも厳密に大きいキーを要求します。 |

**戻り値** — 一致する格納キー。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索キーと順序同値なキーをすべて飛ばします。

**時間計算量** — 格納キー数を n として期待 O(log n)。

**空間計算量** — O(1) の補助記憶領域。

### `Treap.predecessor`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L1013)

```python
predecessor(k: KeyT, inclusive: bool = True) -> KeyT | None
```

``k`` 以下の最大の格納キーを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 検索キー。未登録のキーも指定できます。 |
| `inclusive` | `bool` | False の場合、検索キーよりも厳密に小さいキーを要求します。 |

**戻り値** — 一致する格納キー。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索キーと順序同値なキーをすべて飛ばします。

**時間計算量** — 格納キー数を n として期待 O(log n)。

**空間計算量** — O(1) の補助記憶領域。

### `Treap.contains`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L1045)

```python
contains(k: KeyT) -> bool
```

Treap に key があるか確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 検索するキー |

**戻り値** — ``k`` が存在するかどうか。

**時間計算量** — 期待計算量 ``O(log n)``。

### `Treap.get`

[Treap のメソッド](#treap-メソッド) · [ソース](../treap.py#L1069)

```python
get(idx: int) -> KeyT
```

添字位置で要素を取得します（0 始まり）。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `idx` | `int` | ソート順での添字。 |

**戻り値** — 指定した添字にあるキー。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | idx が [0, size()) の範囲外の場合。負の添字には対応しません。 |

**時間計算量** — 期待計算量 ``O(log n)``。

## `TreapMultiset`

[メソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1100)

順序付き多重集合操作用の Treap 実装。

キーの種類ごとに 1 ノードを使い、そのキーの登録数を保持します。順序統計量を求めるときは重複も個別に数えます。

```python
TreapMultiset()
```

<details><summary>問題の解答例 (6)</summary>

- [AOJ · ITP2_7_A](../../../test/aoj/ITP2_7_A.test.py)
- [AOJ · ITP2_7_B](../../../test/aoj/ITP2_7_B.test.py)
- [AOJ · ITP2_7_C](../../../test/aoj/ITP2_7_C.test.py)
- [AOJ · ITP2_7_D](../../../test/aoj/ITP2_7_D.test.py)
- [Library Checker · double_ended_priority_queue.treap](../../../test/library_checker/double_ended_priority_queue.treap.test.py)
- [Library Checker · ordered_set.treap](../../../test/library_checker/ordered_set.treap.test.py)

</details>

空の多重集合 Treap を初期化します。

**構築時間** — O(1)

**注意点**

キーは、一方が他方より小さいとはいえない場合に順序同値です。同値判定に __eq__ は不要です。ノード番号 ``0`` は欠損ノードで、そのキーは読みません。キー配列は空で始まり、最初のノード確保時にスロット 0 にも最初のキーを格納するため、格納キーの型は KeyT のままです。

**空間計算量**

直近の build 以降のキーの種類数の最大値を m として O(m)。削除済みノードのスロットは後の挿入で再利用します。

**使用例**

```python
from cplib.datastructure import TreapMultiset

values = TreapMultiset()
values.build([3, 1, 3])
values.add(1, count=2)  # => 2
list(values.items())  # => [(1, 3), (3, 2)]
values.get(3)  # => 3
```

### `TreapMultiset` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#treapmultisetbuild) | ``keys`` に含まれる値で多重集合を置き換えます。 | O(n log n) または is_sorted=True の場合は O(n) となります。ここで、n = len(keys) です。 |
| [`size`](#treapmultisetsize) | 重複を含む要素数を取得します。 | O(1) |
| [`distinct_size`](#treapmultisetdistinct_size) | 異なる要素の数を取得します。 | O(1) |
| [`iter`](#treapmultisetiter) | 重複要素を含むすべての要素を昇順で反復処理します。 | n を全要素数として ``O(n)``。 |
| [`items`](#treapmultisetitems) | キーの種類ごとに、キーと登録数の組をキーの昇順に走査します。 | d を異なるキー数として ``O(d)``。 |
| [`iter_range`](#treapmultisetiter_range) | ``left <= x <= right`` を満たす要素を走査します。 | 異なるキー数を d、返す要素数を k として期待 ``O(log d + k)``。 |
| [`add`](#treapmultisetadd) | 指定したキーを多重集合に ``count`` 個追加します。 | 異なるキーの数を d として期待 O(log d)。count が 0 の場合は O(1)。 |
| [`discard`](#treapmultisetdiscard) | 指定した値を最大 ``count`` 個削除します。 | d を異なるキー数として期待 O(log d)。 |
| [`remove`](#treapmultisetremove) | 指定した値をちょうど ``count`` 個削除します。 | d を異なるキー数として期待 O(log d)。 |
| [`count`](#treapmultisetcount) | 指定したキーの登録数を取得します。 | 期待計算量 ``O(log d)``。 |
| [`contains`](#treapmultisetcontains) | 多重集合内にキーが存在するかどうかを確認します。 | 期待計算量 ``O(log d)``。 |
| [`index`](#treapmultisetindex) | キーを昇順に並べたとき、``k`` が最初に現れる位置の添字を返します。 | 異なる格納値数を d として期待 O(log d)。 |
| [`bisect_left`](#treapmultisetbisect_left) | ``k`` より小さい要素の個数を返します。 | 異なる格納値数を d として期待 O(log d)。 |
| [`bisect_right`](#treapmultisetbisect_right) | ``k`` 以下の要素の数を返します。 | 異なる格納値数を d として期待 O(log d)。 |
| [`successor`](#treapmultisetsuccessor) | ``k`` 以上の最小の格納キーを返します。 | 異なる格納キー数を d として期待 O(log d)。 |
| [`predecessor`](#treapmultisetpredecessor) | ``k`` 以下の最大の格納キーを返します。 | 異なる格納キー数を d として期待 O(log d)。 |
| [`get`](#treapmultisetget) | 重複も個別に数え、ソート順で要素を取得します。 | 期待計算量 ``O(log d)``。 |

### `TreapMultiset.build`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1277)

```python
build(keys: list[KeyT], is_sorted: bool = False) -> None
```

``keys`` に含まれる値で多重集合を置き換えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `keys` | `list[KeyT]` | 重複を含む格納キー。空リストなら多重集合を空にします。 |
| `is_sorted` | `bool` | True の場合、キーがすでにソート済みであると仮定します。 |

**戻り値** — なし。

**時間計算量** — O(n log n) または is_sorted=True の場合は O(n) となります。ここで、n = len(keys) です。

### `TreapMultiset.size`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1345)

```python
size() -> int
```

重複を含む要素数を取得します。

**戻り値** — 要素の総数。

**時間計算量** — O(1)

### `TreapMultiset.distinct_size`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1356)

```python
distinct_size() -> int
```

異なる要素の数を取得します。

**戻り値** — キーの種類数。

**時間計算量** — O(1)

### `TreapMultiset.iter`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1367)

```python
iter() -> Iterator[KeyT]
```

重複要素を含むすべての要素を昇順で反復処理します。

**戻り値** — すべての要素を走査するイテレータ。

**時間計算量** — n を全要素数として ``O(n)``。

### `TreapMultiset.items`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1378)

```python
items() -> Iterator[tuple[KeyT, int]]
```

キーの種類ごとに、キーと登録数の組をキーの昇順に走査します。

**戻り値** — ``(key, count)`` ペアのイテレータです。

**時間計算量** — d を異なるキー数として ``O(d)``。

### `TreapMultiset.iter_range`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1389)

```python
iter_range(left: KeyT, right: KeyT) -> Iterator[KeyT]
```

``left <= x <= right`` を満たす要素を走査します。

各要素を、その登録数だけ返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `KeyT` | 下限（この値を含みます）。 |
| `right` | `KeyT` | 上限（この値を含みます）。 |

**戻り値** — 条件を満たす要素を昇順にたどるイテレータ。

**時間計算量**

異なるキー数を d、返す要素数を k として期待 ``O(log d + k)``。

**空間計算量** — 走査スタックの領域は期待 ``O(log d)``。

### `TreapMultiset.add`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1431)

```python
add(k: KeyT, count: int = 1) -> int
```

指定したキーを多重集合に ``count`` 個追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 追加するキー。 |
| `count` | `int` | 追加する個数。0 なら何もしません。 |

**戻り値** — 追加した個数（``count`` と同じ）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``count`` が負の場合。内容は変更されません。 |

**時間計算量** — 異なるキーの数を d として期待 O(log d)。count が 0 の場合は O(1)。

### `TreapMultiset.discard`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1461)

```python
discard(k: KeyT, count: int = 1) -> int
```

指定した値を最大 ``count`` 個削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 削除する値。 |
| `count` | `int` | 削除する個数の上限。0 なら何もしません。 |

**戻り値** — 実際に削除した個数。指定した値がなければ 0。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``count`` が負の場合。 |

**時間計算量** — d を異なるキー数として期待 O(log d)。

### `TreapMultiset.remove`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1497)

```python
remove(k: KeyT, count: int = 1, validity_check: bool = True) -> None
```

指定した値をちょうど ``count`` 個削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 削除する値。 |
| `count` | `int` | 削除する個数。0 なら何もしません。 |
| `validity_check` | `bool` | `False` を指定する場合は、対象の値が ``count`` 個以上あることを呼び出し側で保証してください。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | `validity_check=True` で、指定した個数に満たない場合。多重集合の内容は変わりません。 |
| `ValueError` | ``count`` が負の場合。 |

**注意点**

``validity_check=False`` を指定すると個数の確認を省略します。指定した個数を削除できることを呼び出し側で保証してください。どちらの設定でも負の個数は指定できません。

**時間計算量** — d を異なるキー数として期待 O(log d)。

### `TreapMultiset.count`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1529)

```python
count(k: KeyT) -> int
```

指定したキーの登録数を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 登録数を調べるキー。 |

**戻り値** — 多重集合内のキーの個数。

**時間計算量** — 期待計算量 ``O(log d)``。

### `TreapMultiset.contains`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1544)

```python
contains(k: KeyT) -> bool
```

多重集合内にキーが存在するかどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 検索するキー。 |

**戻り値** — ``k`` が存在するかどうか。

**時間計算量** — 期待計算量 ``O(log d)``。

### `TreapMultiset.index`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1559)

```python
index(k: KeyT) -> int
```

キーを昇順に並べたとき、``k`` が最初に現れる位置の添字を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 検索値。 |

**戻り値** — 最初に出現する位置の添字（0 始まり）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 値が存在しない場合。 |

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — 異なる格納値数を d として期待 O(log d)。

### `TreapMultiset.bisect_left`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1591)

```python
bisect_left(k: KeyT) -> int
```

``k`` より小さい要素の個数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 検索値。 |

**戻り値** — 重複を個別に数えたソート順での挿入位置。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**使用例**

```pycon
>>> from cplib.datastructure import TreapMultiset
>>> values = TreapMultiset[int]()
>>> values.build([2, 5, 5, 9])
>>> values.bisect_left(5), values.bisect_right(5), values.index(5)
(1, 3, 1)
>>> values.bisect_left(4)
1
>>> values.index(4)
Traceback (most recent call last):
    ...
ValueError: given value is not contained
```

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — 異なる格納値数を d として期待 O(log d)。

### `TreapMultiset.bisect_right`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1634)

```python
bisect_right(k: KeyT) -> int
```

``k`` 以下の要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 検索値。 |

**戻り値** — 重複を個別に数えたソート順での挿入位置。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — 異なる格納値数を d として期待 O(log d)。

### `TreapMultiset.successor`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1665)

```python
successor(k: KeyT, inclusive: bool = True) -> KeyT | None
```

``k`` 以上の最小の格納キーを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 検索キー。未登録のキーも指定できます。 |
| `inclusive` | `bool` | False の場合、検索キーよりも厳密に大きいキーを要求します。 |

**戻り値** — 一致する格納キー。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索キーと順序同値なキーをすべて飛ばします。

**時間計算量** — 異なる格納キー数を d として期待 O(log d)。

**空間計算量** — O(1) の補助記憶領域。

### `TreapMultiset.predecessor`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1697)

```python
predecessor(k: KeyT, inclusive: bool = True) -> KeyT | None
```

``k`` 以下の最大の格納キーを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `KeyT` | 検索キー。未登録のキーも指定できます。 |
| `inclusive` | `bool` | False の場合、検索キーよりも厳密に小さいキーを要求します。 |

**戻り値** — 一致する格納キー。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索キーと順序同値なキーをすべて飛ばします。

**時間計算量** — 異なる格納キー数を d として期待 O(log d)。

**空間計算量** — O(1) の補助記憶領域。

### `TreapMultiset.get`

[TreapMultiset のメソッド](#treapmultiset-メソッド) · [ソース](../treap.py#L1729)

```python
get(idx: int) -> KeyT
```

重複も個別に数え、ソート順で要素を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `idx` | `int` | ソートされた順序での添字。 |

**戻り値** — 指定した添字にあるキー。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | idx が [0, size()) の範囲外の場合。負の添字には対応しません。 |

**時間計算量** — 期待計算量 ``O(log d)``。

## `SegmentedImplicitTreap`

[メソッド](#segmentedimplicittreap-メソッド) · [ソース](../treap.py#L1759) · [Library Checker · range_affine_range_sum_large_array](../../../test/library_checker/range_affine_range_sum_large_array.test.py)

各ノードが同じ値の連続区間を表す暗黙的 Treap。

列は要素ごとではなく、同じ値が続く連続区間をノードとする Treap で保持します。長い一様区間をコンパクトに保ちながら、分割・併合・区間更新・区間集約に対応します。

```python
SegmentedImplicitTreap(
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
    make_data: Callable[[int, ValueT], ValueT],
    mapping: Callable[[ActionT, ValueT, int, ValueT], tuple[ValueT, ValueT]],
    composition: Callable[[ActionT, ActionT], ActionT],
    identity: ActionT,
)
```

同じ値の連続区間をノードに持つ、空の暗黙的 Treap を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 区間値を集約する結合演算。 |
| `e` | `ValueT` | ``op`` の単位元。 |
| `make_data` | `Callable[[int, ValueT], ValueT]` | ``(length, value)`` の組から、その区間の集約値を作る関数。 |
| `mapping` | `Callable[[ActionT, ValueT, int, ValueT], tuple[ValueT, ValueT]]` | 区間全体の集約値と、その区間の各要素が持つ共通の値に遅延更新を適用する関数。 |
| `composition` | `Callable[[ActionT, ActionT], ActionT]` | 2 つの遅延更新値を合成します。 |
| `identity` | `ActionT` | 遅延更新の単位元。 |

**構築時間** — O(1)

**時間計算量**

- ``merge``: 格納セグメント数を k として期待 O(log k)。
- ``split`` / ``range_apply`` / ``prod``: 併合を繰り返して分割する場合の期待上界は O(log^2(k + 1))。

**空間計算量**

- 確保済みの区間ノードの総数を A として O(A)。呼び出し側が使わなくなった根のノードも回収しません。

**使用例**

```python
from cplib.datastructure import SegmentedImplicitTreap

from operator import add, mul
tree = SegmentedImplicitTreap(
    op=add, e=0, make_data=mul,
    mapping=lambda d, total, n, v: (total + d * n, v + d),
    composition=add, identity=0,
)
root = tree.new_root(5, 2)
root = tree.range_apply(root, 1, 4, 3)  # [2, 5, 5, 5, 2]
total, root = tree.prod(root, 0, 5)
total  # => 19
```

### `SegmentedImplicitTreap` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`new_root`](#segmentedimplicittreapnew_root) | ``value`` を ``length`` 個含むことを表す根を作成します。 | O(1) |
| [`merge`](#segmentedimplicittreapmerge) | 2 つの根が表す列を連結します。 | 格納セグメント数を k として期待 ``O(log k)``。 |
| [`split`](#segmentedimplicittreapsplit) | 先頭の ``length`` 要素と残りの要素に分割します。 | セグメント数を k として期待 O(log^2(k + 1))。 |
| [`range_apply`](#segmentedimplicittreaprange_apply) | 遅延更新値を ``[l, r)`` に適用します。 | セグメント数を k として期待 O(log^2(k + 1))。 |
| [`prod`](#segmentedimplicittreapprod) | ``[l, r)`` の集約値を返します。 | セグメント数を k として期待 O(log^2(k + 1))。 |

### `SegmentedImplicitTreap.new_root`

[SegmentedImplicitTreap のメソッド](#segmentedimplicittreap-メソッド) · [ソース](../treap.py#L1859)

```python
new_root(length: int, value: ValueT) -> int
```

``value`` を ``length`` 個含むことを表す根を作成します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `length` | `int` | 列の長さ。 |
| `value` | `ValueT` | 連続区間の値。 |

**戻り値** — 新しい列の根のハンドル。長さが 0 の場合は 0。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``length`` が負の場合。 |

**時間計算量** — O(1)

### `SegmentedImplicitTreap.merge`

[SegmentedImplicitTreap のメソッド](#segmentedimplicittreap-メソッド) · [ソース](../treap.py#L1927)

```python
merge(left_root: int, right_root: int) -> int
```

2 つの根が表す列を連結します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left_root` | `int` | 左列の根。right_root とノードを共有してはいけません。 |
| `right_root` | `int` | 右側の列の根。 |

**戻り値**

連結した列の根。以降は返された根を使ってください。連結前の両方の根は無効になります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 同じ空でない根が 2 回渡された場合。 |

**時間計算量** — 格納セグメント数を k として期待 ``O(log k)``。

### `SegmentedImplicitTreap.split`

[SegmentedImplicitTreap のメソッド](#segmentedimplicittreap-メソッド) · [ソース](../treap.py#L1974)

```python
split(root: int, length: int) -> tuple[int, int]
```

先頭の ``length`` 要素と残りの要素に分割します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 分割する列の根。 |
| `length` | `int` | 左側の結果に含める要素数。 |

**戻り値**

分割後の根の組 ``(left_root, right_root)``。以降は返された根を使います。入力の根は使えなくなります。値が等しい区間が隣接していても自動では併合しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``length`` が ``[0, subtree_len[root]]`` の範囲外の場合。 |

**時間計算量** — セグメント数を k として期待 O(log^2(k + 1))。

### `SegmentedImplicitTreap.range_apply`

[SegmentedImplicitTreap のメソッド](#segmentedimplicittreap-メソッド) · [ソース](../treap.py#L2045)

```python
range_apply(root: int, l: int, r: int, lazy_value: ActionT) -> int
```

遅延更新値を ``[l, r)`` に適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 列の根。 |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |
| `lazy_value` | `ActionT` | 適用する遅延更新。 |

**戻り値** — 更新後の列の根。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 区間が配列の範囲外の場合。 |

**時間計算量** — セグメント数を k として期待 O(log^2(k + 1))。

### `SegmentedImplicitTreap.prod`

[SegmentedImplicitTreap のメソッド](#segmentedimplicittreap-メソッド) · [ソース](../treap.py#L2073)

```python
prod(root: int, l: int, r: int) -> tuple[ValueT, int]
```

``[l, r)`` の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 列の根。 |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |

**戻り値**

``(aggregate, root)`` の組。返された root は内部の分割・併合後も列を保持します。後続操作には返された root を使ってください。入力 root は保存版ではありません。空区間の aggregate は ``e``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 区間が配列の範囲外の場合。 |

**時間計算量** — セグメント数を k として期待 O(log^2(k + 1))。
