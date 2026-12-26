<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.connectivity

[English](connectivity.md)

[パッケージガイド](../README.ja.md) · [ソース](../connectivity.py)

[`UndoableDSUWithComponentAggregate`](#undoabledsuwithcomponentaggregate) · [`UndoableDSUWithLazyAggregate`](#undoabledsuwithlazyaggregate) · [`OfflineDynamicConnectivity`](#offlinedynamicconnectivity) · [`SimpleOnlineDynamicConnectivity`](#simpleonlinedynamicconnectivity) · [`HDLTOnlineDynamicConnectivity`](#hdltonlinedynamicconnectivity)

## `UndoableDSUWithComponentAggregate`

[メソッド](#undoabledsuwithcomponentaggregate-メソッド) · [ソース](../connectivity.py#L16)

連結成分の集約値に対応したロールバック可能な DSU。

この DSU は各連結成分の集約値を保ち、併合操作の取り消しに対応します。頂点更新後に併合済み成分を分割できるよう、集約値は可換群を成す必要があります。

```python
UndoableDSUWithComponentAggregate(
    n: int,
    op: Callable[[ValueT, ValueT], ValueT],
    inv: Callable[[ValueT], ValueT],
    e: ValueT,
)
```

n 個の要素を持つ DSU を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 要素数（添字は 0 始まり）。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 連結成分の集約値に対する二項演算。 |
| `inv` | `Callable[[ValueT], ValueT]` | 連結成分の集約に使う群の逆演算。 |
| `e` | `ValueT` | 連結成分の集約に使う群の単位元。 |

**構築時間** — ``O(n)``

| 属性 | 説明 |
| --- | --- |
| `n` | 要素数。 |
| `par_size` | 親とサイズを兼ねる配列。根では負の値でサイズを表します。 |
| `his` | 操作を取り消すための履歴スタック。 |
| `comp_agg` | 各連結成分の根に保持する集約値。 |

**使用例**

```python
from cplib.graph import UndoableDSUWithComponentAggregate

dsu = UndoableDSUWithComponentAggregate(5, lambda a, b: a + b, lambda x: -x, 0)
dsu.vertex_apply(0, 10)
dsu.vertex_apply(2, 20)
dsu.merge(0, 2)  # => True
print(dsu.component_aggregate(0))  # 30
dsu.undo()
print(dsu.component_aggregate(0))  # 10
```

**計算量の記号**

n：要素数。h：保存された履歴エントリ数。

**空間計算量** — O(n + h)

### `UndoableDSUWithComponentAggregate` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`leader`](#undoabledsuwithcomponentaggregateleader) | 要素 a の代表元（根）を求めます。 | ``O(log n)`` |
| [`same`](#undoabledsuwithcomponentaggregatesame) | 同じ API。 | ``O(log n)`` |
| [`merge`](#undoabledsuwithcomponentaggregatemerge) | a と b を含む連結成分を併合します。 | ``O(log n)`` |
| [`size`](#undoabledsuwithcomponentaggregatesize) | ``a`` を含む連結成分のサイズを返します。 | ``O(log n)`` |
| [`undo`](#undoabledsuwithcomponentaggregateundo) | 直前の併合操作を取り消します。 | O(1) |
| [`snapshot`](#undoabledsuwithcomponentaggregatesnapshot) | 現在の状態のスナップショットを取得します。 | O(1) |
| [`rollback`](#undoabledsuwithcomponentaggregaterollback) | 以前のスナップショットまでロールバックします。 | ``O(\|history\| - snap)`` |
| [`component_aggregate`](#undoabledsuwithcomponentaggregatecomponent_aggregate) | a を含む連結成分の集約値を返します。 | ``O(log n)`` |
| [`vertex_apply`](#undoabledsuwithcomponentaggregatevertex_apply) | 頂点の寄与を連結成分の集約値に反映します。 | ``O(log n)`` |

### `UndoableDSUWithComponentAggregate.leader`

[UndoableDSUWithComponentAggregate のメソッド](#undoabledsuwithcomponentaggregate-メソッド) · [ソース](../connectivity.py#L75)

```python
leader(a: int) -> int
```

要素 a の代表元（根）を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 代表元を調べる要素。 |

**戻り値** — a を含む連結成分の代表元。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

### `UndoableDSUWithComponentAggregate.same`

[UndoableDSUWithComponentAggregate のメソッド](#undoabledsuwithcomponentaggregate-メソッド) · [ソース](../connectivity.py#L98)

```python
same(a: int, b: int) -> bool
```

同じ API。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | メソッドに応じて、1 番目のオペランド、係数、または端点。 |
| `b` | `int` | メソッドに応じて、2 番目のオペランド、係数、または端点。 |

**戻り値** — ``a`` と ``b`` が同じ連結成分に属している場合に ``True`` を返します。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` または ``0 <= b < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

### `UndoableDSUWithComponentAggregate.merge`

[UndoableDSUWithComponentAggregate のメソッド](#undoabledsuwithcomponentaggregate-メソッド) · [ソース](../connectivity.py#L119)

```python
merge(a: int, b: int) -> bool
```

a と b を含む連結成分を併合します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素。 |
| `b` | `int` | 2 番目の要素。 |

**戻り値** — 連結成分を併合した場合は True、すでに同じ成分なら False。

**注意点** — サイズの小さい方の連結成分を大きい方に併合します。取り消し用に変更履歴を記録します。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` または ``0 <= b < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

### `UndoableDSUWithComponentAggregate.size`

[UndoableDSUWithComponentAggregate のメソッド](#undoabledsuwithcomponentaggregate-メソッド) · [ソース](../connectivity.py#L155)

```python
size(a: int) -> int
```

``a`` を含む連結成分のサイズを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | メソッドに応じて、1 番目のオペランド、係数、または端点。 |

**戻り値** — ``a`` を含む連結成分の要素数。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

### `UndoableDSUWithComponentAggregate.undo`

[UndoableDSUWithComponentAggregate のメソッド](#undoabledsuwithcomponentaggregate-メソッド) · [ソース](../connectivity.py#L174)

```python
undo() -> None
```

直前の併合操作を取り消します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 取り消す履歴がない場合。 |

**戻り値** — ``None``.

**注意点** — 各併合操作で履歴エントリが 2 つ作られます。

**時間計算量** — O(1)

### `UndoableDSUWithComponentAggregate.snapshot`

[UndoableDSUWithComponentAggregate のメソッド](#undoabledsuwithcomponentaggregate-メソッド) · [ソース](../connectivity.py#L200)

```python
snapshot() -> int
```

現在の状態のスナップショットを取得します。

**戻り値** — ロールバック先のスナップショット ID。

**時間計算量** — O(1)

### `UndoableDSUWithComponentAggregate.rollback`

[UndoableDSUWithComponentAggregate のメソッド](#undoabledsuwithcomponentaggregate-メソッド) · [ソース](../connectivity.py#L212)

```python
rollback(snap: int) -> None
```

以前のスナップショットまでロールバックします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `snap` | `int` | snapshot() で取得したスナップショット ID。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `ValueError` | スナップショット番号が奇数の場合、または現在の履歴の範囲外の場合。 |

**時間計算量** — ``O(|history| - snap)``

### `UndoableDSUWithComponentAggregate.component_aggregate`

[UndoableDSUWithComponentAggregate のメソッド](#undoabledsuwithcomponentaggregate-メソッド) · [ソース](../connectivity.py#L234)

```python
component_aggregate(a: int) -> ValueT
```

a を含む連結成分の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | メソッドに応じて、1 番目のオペランド、係数、または端点。 |

**戻り値** — ``a`` を含む連結成分の集約値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

### `UndoableDSUWithComponentAggregate.vertex_apply`

[UndoableDSUWithComponentAggregate のメソッド](#undoabledsuwithcomponentaggregate-メソッド) · [ソース](../connectivity.py#L253)

```python
vertex_apply(a: int, x: ValueT) -> None
```

頂点の寄与を連結成分の集約値に反映します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 更新する頂点。 |
| `x` | `ValueT` | 連結成分の集約群に加える寄与。 |

**戻り値** — ``None``.

**注意点**

この寄与を現在の根までのすべての祖先に反映することで、後から併合を取り消しても各連結成分の集約値が正しく保たれます。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

## `UndoableDSUWithLazyAggregate`

[メソッド](#undoabledsuwithlazyaggregate-メソッド) · [ソース](../connectivity.py#L281)

頂点更新と連結成分単位の遅延更新に対応するロールバック可能な DSU。

このデータ構造は以下に対応します。

- `VertexValueT` 型の値を頂点ごとに更新
- `ActionT` 型の作用を連結成分ごとに遅延適用
- 連結成分ごとの `AggregateT` 型の集約値

`merge()` の後に更新を行った場合でも `undo()` で併合を取り消せるように、指定する演算は以下の代数的条件を満たす必要があります。

```python
UndoableDSUWithLazyAggregate(
    values: list[VertexValueT],
    op: Callable[[AggregateT, AggregateT], AggregateT],
    agg_inv: Callable[[AggregateT], AggregateT],
    agg_e: AggregateT,
    mapping_value: Callable[[ActionT, VertexValueT], VertexValueT],
    mapping_aggregate: Callable[[ActionT, AggregateT, int], AggregateT],
    composition: Callable[[ActionT, ActionT], ActionT],
    difference: Callable[[ActionT, ActionT], ActionT],
    lazy_id: ActionT,
    value_to_aggregate: Callable[[VertexValueT], AggregateT],
)
```

DSU を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `list[VertexValueT]` | 頂点の初期値。 |
| `op` | `Callable[[AggregateT, AggregateT], AggregateT]` | 連結成分の集約値に対する二項演算。成分の順序が結果に影響しないように、可換である必要があります。 |
| `agg_inv` | `Callable[[AggregateT], AggregateT]` | 集約値が属する群の逆元を求める演算。`undo()` で、併合後の親の集約値から子の連結成分の寄与を取り除くために使います。 |
| `agg_e` | `AggregateT` | 集約に使う群の単位元。 |
| `mapping_value` | `Callable[[ActionT, VertexValueT], VertexValueT]` | 頂点の値 1 つに遅延タグを適用します。 |
| `mapping_aggregate` | `Callable[[ActionT, AggregateT, int], AggregateT]` | 連結成分の集約値全体に遅延タグを適用します。多くの集約で必要なため、第 3 引数には連結成分のサイズを渡します。たとえば整数の区間加算・区間和では ``mapping_aggregate(f, s, sz) = s + f * sz`` です。 |
| `composition` | `Callable[[ActionT, ActionT], ActionT]` | 遅延作用を `f after g`（g を適用してから f を適用）の順に合成します。 |
| `difference` | `Callable[[ActionT, ActionT], ActionT]` | ``composition(d, g) == f`` を満たす ``d`` を返します。併合後に追加された遅延タグを復元するために使います。 |
| `lazy_id` | `ActionT` | 遅延作用の単位元。 |
| `value_to_aggregate` | `Callable[[VertexValueT], AggregateT]` | 1 つの頂点値を単一要素の集約値に変換します。 |

代表例：整数の加算・総和：`VertexValueT = AggregateT = ActionT = int`、`op = +`、`agg_inv(x) = -x`、`mapping_value(f, x) = x + f`、`mapping_aggregate(f, s, sz) = s + f * sz`。XOR 更新・XOR 集約：`VertexValueT = AggregateT = ActionT = int`、`op = xor`、`agg_inv(x) = x`、`mapping_value(f, x) = x ^ f`、`mapping_aggregate(f, s, sz) = s ^ (f if sz & 1 else 0)`。

**構築時間** — ``O(n)``

**前提条件**

`AggregateT` は演算 `op` に関して可換群を成す必要があります。`op` は連結成分の集約値をまとめる演算で、`agg_e` はその単位元です。`undo()` では `agg_inv` を使って、併合後の親の集約値から子の寄与を取り除きます。`ActionT` 型の遅延タグは合成に関して群を成す必要があります。`composition(f, g)` は `g` を適用してから `f` を適用することを表します。`difference` は `composition(difference(f, g), g) == f` を満たすように定義します。このとき `difference(lazy_id, g)` は `g` の逆元になります。合成は可換でなくても構いません。`mapping_value` と `mapping_aggregate` は、同じ更新をそれぞれ頂点の値と集約値に適用する関数です。頂点数 `sz` の連結成分の全頂点に `f` を適用してから集約した結果は、`mapping_aggregate(f, agg, sz)` と一致する必要があります。複数の更新を合成しても、互いに素な連結成分をまとめて頂点数の合計を使っても、個別に更新した場合と結果が一致するようにしてください。コールバック内で引数を変更してはいけません。`value_to_aggregate` は頂点の値を、その頂点だけからなる連結成分の集約値に変換します。1 頂点を更新するときに、祖先に伝える集約値の差分を求めるために使います。

**注意点**

undo と rollback が取り消すのは併合だけです。頂点や連結成分への更新は、分割後も更新対象だった各頂点に残ります。

**計算量の記号**

n：頂点数。h：保存された履歴エントリ数。

**空間計算量** — O(n + h)

**使用例**

```python
from cplib.graph import UndoableDSUWithLazyAggregate

from operator import add, neg, sub
dsu = UndoableDSUWithLazyAggregate(
    [1, 2], add, neg, 0, add, lambda d, s, n: s + d*n,
    add, sub, 0, lambda value: value,
)
dsu.merge(0, 1)  # => True
dsu.component_apply(0, 3)
dsu.component_aggregate(1)  # => 9
dsu.undo()
dsu.same(0, 1), dsu.vertex_get(1)  # => (False, 5)
```

### `UndoableDSUWithLazyAggregate` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`leader`](#undoabledsuwithlazyaggregateleader) | 要素 a の代表元（根）を求めます。 | ``O(log n)`` |
| [`same`](#undoabledsuwithlazyaggregatesame) | a と b が同じ連結成分に属するかどうかを返します。 | ``O(log n)`` |
| [`size`](#undoabledsuwithlazyaggregatesize) | a を含む連結成分のサイズを返します。 | ``O(log n)`` |
| [`merge`](#undoabledsuwithlazyaggregatemerge) | a と b を含む連結成分を併合します。 | ``O(log n)`` |
| [`undo`](#undoabledsuwithlazyaggregateundo) | 直前の併合操作を取り消します。 | O(1) |
| [`snapshot`](#undoabledsuwithlazyaggregatesnapshot) | 現在の状態のスナップショットを取得します。 | O(1) |
| [`rollback`](#undoabledsuwithlazyaggregaterollback) | 以前のスナップショットまでロールバックします。 | ``O(\|history\| - snap)`` |
| [`vertex_apply`](#undoabledsuwithlazyaggregatevertex_apply) | 1 つの頂点に遅延作用を適用します。 | ``O(log n)`` |
| [`component_apply`](#undoabledsuwithlazyaggregatecomponent_apply) | a を含む連結成分全体に遅延作用を適用します。 | ``O(log n)`` |
| [`vertex_get`](#undoabledsuwithlazyaggregatevertex_get) | 頂点 a の現在の値を返します。 | ``O(log n)`` |
| [`component_aggregate`](#undoabledsuwithlazyaggregatecomponent_aggregate) | a を含む連結成分の集約値を返します。 | ``O(log n)`` |

### `UndoableDSUWithLazyAggregate.leader`

[UndoableDSUWithLazyAggregate のメソッド](#undoabledsuwithlazyaggregate-メソッド) · [ソース](../connectivity.py#L417)

```python
leader(a: int) -> int
```

要素 a の代表元（根）を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 頂点番号。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**戻り値** — ``a`` を含む連結成分の代表元。

**時間計算量** — ``O(log n)``

### `UndoableDSUWithLazyAggregate.same`

[UndoableDSUWithLazyAggregate のメソッド](#undoabledsuwithlazyaggregate-メソッド) · [ソース](../connectivity.py#L439)

```python
same(a: int, b: int) -> bool
```

a と b が同じ連結成分に属するかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 頂点番号。 |
| `b` | `int` | 2 番目の頂点番号。 |

**戻り値** — ``a`` と ``b`` が同じ連結成分に属している場合に ``True`` を返します。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` または ``0 <= b < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

### `UndoableDSUWithLazyAggregate.size`

[UndoableDSUWithLazyAggregate のメソッド](#undoabledsuwithlazyaggregate-メソッド) · [ソース](../connectivity.py#L460)

```python
size(a: int) -> int
```

a を含む連結成分のサイズを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 頂点番号。 |

**戻り値** — ``a`` を含む連結成分の頂点数。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

### `UndoableDSUWithLazyAggregate.merge`

[UndoableDSUWithLazyAggregate のメソッド](#undoabledsuwithlazyaggregate-メソッド) · [ソース](../connectivity.py#L479)

```python
merge(a: int, b: int) -> bool
```

a と b を含む連結成分を併合します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 頂点番号。 |
| `b` | `int` | 2 番目の頂点番号。 |

**戻り値** — 2 つの連結成分が併合された場合は ``True``、それ以外は ``False``。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` または ``0 <= b < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

### `UndoableDSUWithLazyAggregate.undo`

[UndoableDSUWithLazyAggregate のメソッド](#undoabledsuwithlazyaggregate-メソッド) · [ソース](../connectivity.py#L518)

```python
undo() -> None
```

直前の併合操作を取り消します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 取り消す履歴がない場合。 |

**戻り値** — ``None``.

**時間計算量** — O(1)

### `UndoableDSUWithLazyAggregate.snapshot`

[UndoableDSUWithLazyAggregate のメソッド](#undoabledsuwithlazyaggregate-メソッド) · [ソース](../connectivity.py#L546)

```python
snapshot() -> int
```

現在の状態のスナップショットを取得します。

**戻り値** — ロールバック先のスナップショット ID。

**時間計算量** — O(1)

### `UndoableDSUWithLazyAggregate.rollback`

[UndoableDSUWithLazyAggregate のメソッド](#undoabledsuwithlazyaggregate-メソッド) · [ソース](../connectivity.py#L558)

```python
rollback(snap: int) -> None
```

以前のスナップショットまでロールバックします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `snap` | `int` | ``snapshot()`` で取得したスナップショット ID。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``snap`` が有効な履歴範囲外の場合。 |

**戻り値** — ``None``.

**時間計算量** — ``O(|history| - snap)``

### `UndoableDSUWithLazyAggregate.vertex_apply`

[UndoableDSUWithLazyAggregate のメソッド](#undoabledsuwithlazyaggregate-メソッド) · [ソース](../connectivity.py#L579)

```python
vertex_apply(a: int, f: ActionT) -> None
```

1 つの頂点に遅延作用を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 更新する頂点。 |
| `f` | `ActionT` | ``a`` の現在値に適用する遅延作用。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

### `UndoableDSUWithLazyAggregate.component_apply`

[UndoableDSUWithLazyAggregate のメソッド](#undoabledsuwithlazyaggregate-メソッド) · [ソース](../connectivity.py#L622)

```python
component_apply(a: int, f: ActionT) -> None
```

a を含む連結成分全体に遅延作用を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 対象の連結成分を特定する頂点。 |
| `f` | `ActionT` | 写像関数または遅延タグ。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

### `UndoableDSUWithLazyAggregate.vertex_get`

[UndoableDSUWithLazyAggregate のメソッド](#undoabledsuwithlazyaggregate-メソッド) · [ソース](../connectivity.py#L644)

```python
vertex_get(a: int) -> VertexValueT
```

頂点 a の現在の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | クエリ対象の頂点。 |

**戻り値** — 保留中の連結成分更新をすべて反映した後の ``a`` の値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

### `UndoableDSUWithLazyAggregate.component_aggregate`

[UndoableDSUWithLazyAggregate のメソッド](#undoabledsuwithlazyaggregate-メソッド) · [ソース](../connectivity.py#L668)

```python
component_aggregate(a: int) -> AggregateT
```

a を含む連結成分の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 対象の連結成分を特定する頂点。 |

**戻り値** — ``a`` を含む連結成分の集約値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — ``O(log n)``

## `OfflineDynamicConnectivity`

[メソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L688) · [Library Checker · dynamic_graph_vertex_add_component_sum](../../../test/library_checker/dynamic_graph_vertex_add_component_sum.test.py) · [Library Checker · dynamic_tree_subtree_add_subtree_sum.offline_dc](../../../test/library_checker/dynamic_tree_subtree_add_subtree_sum.offline_dc.test.py) · [Library Checker · dynamic_tree_vertex_add_subtree_sum](../../../test/library_checker/dynamic_tree_vertex_add_subtree_sum.test.py)

連結性クエリをオフラインで処理する動的連結性のデータ構造。

辺の追加・削除と連結性のクエリをオフラインで処理します。頂点と連結成分の更新も扱えます。時間軸のセグメント木には、更新を含むクエリが登録された時刻だけを使います。既定の整数モードでは加算の遅延タグと連結成分の総和を管理します。演算を指定した場合には汎用のロールバック可能な DSU を使用します。

```python
OfflineDynamicConnectivity(
    n: int,
    time_max: int,
    values: list[VertexValueT] | None = None,
    op: Callable[[AggregateT, AggregateT], AggregateT] | None = None,
    agg_inv: Callable[[AggregateT], AggregateT] | None = None,
    agg_e: AggregateT | None = None,
    mapping_value: Callable[[ActionT, VertexValueT], VertexValueT] | None = None,
    mapping_aggregate: Callable[[ActionT, AggregateT, int], AggregateT] | None = None,
    composition: Callable[[ActionT, ActionT], ActionT] | None = None,
    difference: Callable[[ActionT, ActionT], ActionT] | None = None,
    lazy_id: ActionT | None = None,
    value_to_aggregate: Callable[[VertexValueT], AggregateT] | None = None,
    value_difference: Callable[[VertexValueT, VertexValueT], ActionT] | None = None,
)
```

オフライン動的連結性構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数（頂点番号は 0 始まり）。 |
| `time_max` | `int` | 登録できる最後の時刻。時刻は ``0`` 以上 ``time_max`` 以下です。 |
| `values` | `list[VertexValueT] \| None` | 各頂点の初期値。既定の加算・総和モードでは整数を扱い、省略すると各頂点の値は 0 です。 |
| `op` | `Callable[[AggregateT, AggregateT], AggregateT] \| None` | 連結成分の集約値に対する二項演算。 |
| `agg_inv` | `Callable[[AggregateT], AggregateT] \| None` | 集約に使う群の逆演算。 |
| `agg_e` | `AggregateT \| None` | 集約に使う群の単位元。 |
| `mapping_value` | `Callable[[ActionT, VertexValueT], VertexValueT] \| None` | 頂点の値 1 つに遅延作用を適用します。 |
| `mapping_aggregate` | `Callable[[ActionT, AggregateT, int], AggregateT] \| None` | 連結成分の集約値に遅延作用を適用します。``UndoableDSUWithLazyAggregate`` と同様、第 3 引数には連結成分のサイズを渡します。 |
| `composition` | `Callable[[ActionT, ActionT], ActionT] \| None` | 遅延作用を `f after g`（g を適用してから f を適用）の順に合成します。 |
| `difference` | `Callable[[ActionT, ActionT], ActionT] \| None` | `composition(d, g) == f` を満たす `d` を返します。 |
| `lazy_id` | `ActionT \| None` | 遅延作用の単位元。 |
| `value_to_aggregate` | `Callable[[VertexValueT], AggregateT] \| None` | 頂点の値を、その頂点だけからなる連結成分の集約値に変換します。 |
| `value_difference` | `Callable[[VertexValueT, VertexValueT], ActionT] \| None` | `vertex_set` の実装に使う、頂点の値どうしの差を求める演算。省略すると `vertex_set` は使えません。 |

**注意点**

内部で `UndoableDSUWithLazyAggregate` を構築するため、各演算には同じ要件が適用されます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` または ``time_max`` が負の場合、``values`` の長さが違う場合、または汎用初期化で必要なコールバックや値が省略された場合。 |

**構築時間** — ``O(n + time_max)``

| 属性 | 説明 |
| --- | --- |
| `n` | 頂点数。 |
| `time_max` | 許可される時刻数（コンストラクタの上限値 + 1）。 |
| `dsu` | ロールバック可能な DSU。 |
| `seg` | 直近の ``run()`` で構築した、時刻を圧縮したセグメント木。空の節は ``None`` です。 |
| `queries` | 各時刻のクエリ一覧。 |

**使用例**

```python
from cplib.graph import OfflineDynamicConnectivity

dc = OfflineDynamicConnectivity(4, 5)
dc.insert_edge(0, 1, 0)
dc.erase_edge(0, 1, 3)
dc.set_query_is_same(0, 1, 2)
dc.set_query_is_same(0, 1, 3)
dc.run()  # => [1, 0]
```

**空間計算量** — ``q`` 件のクエリが登録された時刻の種類数を ``p``、辺の有効区間数を ``k`` とすると、O(n + time_max + q + k log(p + 2))。

### `OfflineDynamicConnectivity` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`insert_edge`](#offlinedynamicconnectivityinsert_edge) | 時刻 t に辺を追加します。 | O(1) |
| [`erase_edge`](#offlinedynamicconnectivityerase_edge) | 時刻 t に辺を削除します。 | O(1) |
| [`set_query_vertex_apply`](#offlinedynamicconnectivityset_query_vertex_apply) | 時刻 t に頂点 v へ遅延作用を適用します。 | O(1) |
| [`set_query_vertex_add`](#offlinedynamicconnectivityset_query_vertex_add) | 時刻 t に頂点へ値を加算します。 | O(1) |
| [`set_query_vertex_set`](#offlinedynamicconnectivityset_query_vertex_set) | 時刻 t に頂点 v の値を x に設定します。 | O(1) |
| [`set_query_vertex_get`](#offlinedynamicconnectivityset_query_vertex_get) | 時刻 t の頂点 v の値を求めるクエリを登録します。 | O(1) |
| [`set_query_component_apply`](#offlinedynamicconnectivityset_query_component_apply) | 時刻 t に v を含む連結成分全体へ遅延作用を適用します。 | O(1) |
| [`set_query_component_add`](#offlinedynamicconnectivityset_query_component_add) | 時刻 t に v を含む連結成分のすべての頂点へ x を加えます。 | O(1) |
| [`set_query_component_aggregate`](#offlinedynamicconnectivityset_query_component_aggregate) | 時刻 t に v を含む連結成分の集約値を求めるクエリを登録します。 | O(1) |
| [`set_query_component_sum`](#offlinedynamicconnectivityset_query_component_sum) | 加算・総和の場合に使う set_query_component_aggregate の別名。 | O(1) |
| [`set_query_is_same`](#offlinedynamicconnectivityset_query_is_same) | 時刻 t に 2 頂点が連結しているかを調べるクエリを登録します。 | O(1) |
| [`run`](#offlinedynamicconnectivityrun) | すべてのクエリを実行して結果を返します。 | ``q`` 件のクエリが登録された時刻の種類数を ``p``、辺の有効区間数を ``k`` とすると、``O(n + time_max + (k log(p + 2) + q) log(n + 2))``。 |

### `OfflineDynamicConnectivity.insert_edge`

[OfflineDynamicConnectivity のメソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L835)

```python
insert_edge(u: int, v: int, t: int) -> None
```

時刻 t に辺を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の頂点。 |
| `v` | `int` | 2 つ目の頂点。 |
| `t` | `int` | 追加時刻。同じ辺への操作は時刻の昇順に登録します。同時刻でも構いません。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= u < n``、``0 <= v < n``、``0 <= t < self.time_max`` のいずれかが偽である場合。 |
| `ValueError` | 辺がすでに存在する場合、または指定時刻がその辺への前回の操作より前の場合。 |

**時間計算量** — O(1)

### `OfflineDynamicConnectivity.erase_edge`

[OfflineDynamicConnectivity のメソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L868)

```python
erase_edge(u: int, v: int, t: int) -> None
```

時刻 t に辺を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の頂点。 |
| `v` | `int` | 2 つ目の頂点。 |
| `t` | `int` | 削除する時刻。 |

**戻り値** — ``None``.

**注意点** — 辺は削除前に追加されている必要があります。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= u < n``、``0 <= v < n``、``0 <= t < self.time_max`` のいずれかが偽である場合。 |
| `ValueError` | 辺が有効でない場合、または削除時刻が追加時刻より前の場合。 |

**時間計算量** — O(1)

### `OfflineDynamicConnectivity.set_query_vertex_apply`

[OfflineDynamicConnectivity のメソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L903)

```python
set_query_vertex_apply(v: int, f: ActionT, t: int) -> None
```

時刻 t に頂点 v へ遅延作用を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 更新する頂点。 |
| `f` | `ActionT` | 写像関数または遅延タグ。 |
| `t` | `int` | クエリの時刻。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= v < n`` または ``0 <= t < self.time_max`` のいずれかが偽である場合。 |

**時間計算量** — O(1)

### `OfflineDynamicConnectivity.set_query_vertex_add`

[OfflineDynamicConnectivity のメソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L925)

```python
set_query_vertex_add(v: int, x: ActionT, t: int) -> None
```

時刻 t に頂点へ値を加算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 値を加算する頂点。 |
| `x` | `ActionT` | 加算する値。 |
| `t` | `int` | クエリの時刻。 |

**戻り値** — ``None``.

**時間計算量** — O(1)

### `OfflineDynamicConnectivity.set_query_vertex_set`

[OfflineDynamicConnectivity のメソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L942)

```python
set_query_vertex_set(v: int, x: VertexValueT, t: int) -> None
```

時刻 t に頂点 v の値を x に設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 更新する頂点。 |
| `x` | `VertexValueT` | 頂点の目標値。 |
| `t` | `int` | クエリの時刻。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= v < n`` または ``0 <= t < self.time_max`` のいずれかが偽である場合。 |

**時間計算量** — O(1)

### `OfflineDynamicConnectivity.set_query_vertex_get`

[OfflineDynamicConnectivity のメソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L964)

```python
set_query_vertex_get(v: int, t: int) -> None
```

時刻 t の頂点 v の値を求めるクエリを登録します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |
| `t` | `int` | クエリの時刻。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= v < n`` または ``0 <= t < self.time_max`` のいずれかが偽である場合。 |

**時間計算量** — O(1)

### `OfflineDynamicConnectivity.set_query_component_apply`

[OfflineDynamicConnectivity のメソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L985)

```python
set_query_component_apply(v: int, f: ActionT, t: int) -> None
```

時刻 t に v を含む連結成分全体へ遅延作用を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の連結成分を特定する頂点。 |
| `f` | `ActionT` | 写像関数または遅延タグ。 |
| `t` | `int` | クエリの時刻。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= v < n`` または ``0 <= t < self.time_max`` のいずれかが偽である場合。 |

**時間計算量** — O(1)

### `OfflineDynamicConnectivity.set_query_component_add`

[OfflineDynamicConnectivity のメソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1007)

```python
set_query_component_add(v: int, x: ActionT, t: int) -> None
```

時刻 t に v を含む連結成分のすべての頂点へ x を加えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 連結成分を特定する頂点。 |
| `x` | `ActionT` | 加算する値。 |
| `t` | `int` | クエリの時刻。 |

**戻り値** — ``None``.

**時間計算量** — O(1)

### `OfflineDynamicConnectivity.set_query_component_aggregate`

[OfflineDynamicConnectivity のメソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1024)

```python
set_query_component_aggregate(v: int, t: int) -> None
```

時刻 t に v を含む連結成分の集約値を求めるクエリを登録します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 連結成分内の頂点。 |
| `t` | `int` | クエリの時刻。 |

**戻り値** — ``None``.

**注意点** — 結果は ``run()`` が返すリストに格納されます。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= v < n`` または ``0 <= t < self.time_max`` のいずれかが偽である場合。 |

**時間計算量** — O(1)

### `OfflineDynamicConnectivity.set_query_component_sum`

[OfflineDynamicConnectivity のメソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1048)

```python
set_query_component_sum(v: int, t: int) -> None
```

加算・総和の場合に使う set_query_component_aggregate の別名。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 連結成分内の頂点。 |
| `t` | `int` | クエリの時刻。 |

**戻り値** — ``None``.

**時間計算量** — O(1)

### `OfflineDynamicConnectivity.set_query_is_same`

[OfflineDynamicConnectivity のメソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1064)

```python
set_query_is_same(u: int, v: int, t: int) -> None
```

時刻 t に 2 頂点が連結しているかを調べるクエリを登録します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の頂点。 |
| `v` | `int` | 2 つ目の頂点。 |
| `t` | `int` | クエリの時刻。 |

**戻り値** — ``None``.

**注意点** — 結果は ``run()`` が返すリストに格納されます。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= u < n``、``0 <= v < n``、``0 <= t < self.time_max`` のいずれかが偽である場合。 |

**時間計算量** — O(1)

### `OfflineDynamicConnectivity.run`

[OfflineDynamicConnectivity のメソッド](#offlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1090)

```python
run() -> list[VertexValueT | AggregateT | int]
```

すべてのクエリを実行して結果を返します。

**戻り値**

時刻順のクエリ結果一覧。同時刻のクエリは登録順に処理します。頂点クエリは `VertexValueT`、連結成分の集約クエリは `AggregateT`、連結性クエリは ``0`` または ``1`` を返します。

**注意点**

呼び出しごとにコンストラクタで指定した初期値に戻し、登録済みのイベントをすべて処理します。次の呼び出しまでにイベントを追加できます。辺の有効区間は追加時刻を含み、削除時刻は含みません。各時刻のクエリを処理する前に、その時刻の連結性を確定します。

**時間計算量** — ``q`` 件のクエリが登録された時刻の種類数を ``p``、辺の有効区間数を ``k`` とすると、``O(n + time_max + (k log(p + 2) + q) log(n + 2))``。

## `SimpleOnlineDynamicConnectivity`

[メソッド](#simpleonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1289)

連結成分の集約値に対応する簡易なオンライン動的連結性のデータ構造。

`EulerTourTree` で全域森を 1 つ管理し、非木辺は隣接頂点の集合に保存します。木辺の削除後に非木辺が残っていなければ、代替辺の探索を省略します。非木辺がある場合は、切断後の小さい側の連結成分を走査します。

辺の追加やクエリを高速に処理できる簡易なオンライン実装です。Holm–de Lichtenberg–Thorup 法のように各操作を多重対数時間で処理できる保証はありません。全域森の辺を削除すると、森の更新に加え、分割後の小さい方の成分の頂点数と、そこで調べる非木辺の延べ本数に比例する時間がかかります。成分の内部にある非木辺も調べます。

```python
SimpleOnlineDynamicConnectivity(
    n: int,
    e: ValueT,
    op: Callable[[ValueT, ValueT], ValueT],
    values: Sequence[ValueT] | None = None,
)
```

連結性データ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |
| `e` | `ValueT` | ``op`` の単位元。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 連結成分の集約値に対する可換かつ結合的な演算。 |
| `values` | `Sequence[ValueT] \| None` | 各頂点の初期値。省略した場合、すべての頂点の値は ``e`` です。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``values`` の長さが ``n`` と異なる場合。 |

**構築時間** — ``O(n)``

**計算量の記号**

n は頂点数、m は現在保持している辺数。k は全域森の辺を削除した後の小さい方の成分の頂点数、b は置換辺を探す際にその成分の各頂点で調べる非木辺の延べ本数。

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.graph import SimpleOnlineDynamicConnectivity

from operator import add
graph = SimpleOnlineDynamicConnectivity(3, 0, add, [1, 2, 3])
graph.insert_edge(0, 1)  # => True
graph.component_aggregate(0), graph.same(0, 2)  # => (3, False)
```

### `SimpleOnlineDynamicConnectivity` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`insert_edge`](#simpleonlinedynamicconnectivityinsert_edge) | 辺 ``(u, v)`` を追加します。 | 期待計算量は ``O(log n)`` です。 |
| [`erase_edge`](#simpleonlinedynamicconnectivityerase_edge) | 辺 ``(u, v)`` を削除します。 | 非木辺の削除は期待 ``O(1)`` です。木辺の削除は森の場合に期待 ``O(log n)``、一般の場合に期待 ``O(log n + k + b)`` です。 |
| [`same`](#simpleonlinedynamicconnectivitysame) | ``u`` と ``v`` が連結しているかを返します。 | 期待計算量は ``O(log n)`` です。 |
| [`set`](#simpleonlinedynamicconnectivityset) | 頂点 ``v`` の値を上書きします。 | 期待計算量は ``O(log n)`` です。 |
| [`get`](#simpleonlinedynamicconnectivityget) | 頂点 ``v`` の値を返します。 | ``O(1)``. |
| [`component_aggregate`](#simpleonlinedynamicconnectivitycomponent_aggregate) | ``v`` を含む連結成分の集約値を返します。 | 期待計算量は ``O(log n)`` です。 |
| [`component_size`](#simpleonlinedynamicconnectivitycomponent_size) | ``v`` を含む連結成分のサイズを返します。 | 期待計算量は ``O(log n)`` です。 |

### `SimpleOnlineDynamicConnectivity.insert_edge`

[SimpleOnlineDynamicConnectivity のメソッド](#simpleonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1386)

```python
insert_edge(u: int, v: int) -> bool
```

辺 ``(u, v)`` を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の端点。 |
| `v` | `int` | 2 つ目の端点。 |

**戻り値** — 追加した辺が全域森の辺になった場合は ``True``、それ以外は ``False``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 辺がすでに存在するか、自己ループである場合。 |

**時間計算量** — 期待計算量は ``O(log n)`` です。

### `SimpleOnlineDynamicConnectivity.erase_edge`

[SimpleOnlineDynamicConnectivity のメソッド](#simpleonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1416)

```python
erase_edge(u: int, v: int) -> bool
```

辺 ``(u, v)`` を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の端点。 |
| `v` | `int` | 2 つ目の端点。 |

**戻り値** — 削除した辺が全域森の辺だった場合は ``True``、それ以外は ``False``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 辺が存在しないか、自己ループである場合。 |

**時間計算量** — 非木辺の削除は期待 ``O(1)`` です。木辺の削除は森の場合に期待 ``O(log n)``、一般の場合に期待 ``O(log n + k + b)`` です。

### `SimpleOnlineDynamicConnectivity.same`

[SimpleOnlineDynamicConnectivity のメソッド](#simpleonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1446)

```python
same(u: int, v: int) -> bool
```

``u`` と ``v`` が連結しているかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の頂点。 |
| `v` | `int` | 2 つ目の頂点。 |

**戻り値** — 2 つの頂点が同じ連結成分に属している場合は ``True``、それ以外の場合は ``False`` を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの頂点番号が範囲外の場合。 |

**時間計算量** — 期待計算量は ``O(log n)`` です。

### `SimpleOnlineDynamicConnectivity.set`

[SimpleOnlineDynamicConnectivity のメソッド](#simpleonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1470)

```python
set(v: int, value: ValueT) -> None
```

頂点 ``v`` の値を上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の頂点。 |
| `value` | `ValueT` | 新しい値。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``v`` が範囲外の場合。 |

**時間計算量** — 期待計算量は ``O(log n)`` です。

### `SimpleOnlineDynamicConnectivity.get`

[SimpleOnlineDynamicConnectivity のメソッド](#simpleonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1492)

```python
get(v: int) -> ValueT
```

頂点 ``v`` の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の頂点。 |

**戻り値** — ``v`` に現在格納されている値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``v`` が範囲外の場合。 |

**時間計算量** — ``O(1)``.

### `SimpleOnlineDynamicConnectivity.component_aggregate`

[SimpleOnlineDynamicConnectivity のメソッド](#simpleonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1513)

```python
component_aggregate(v: int) -> ValueT
```

``v`` を含む連結成分の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の連結成分に属する任意の頂点。 |

**戻り値** — ``v`` を含む連結成分の集約値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``v`` が範囲外の場合。 |

**時間計算量** — 期待計算量は ``O(log n)`` です。

### `SimpleOnlineDynamicConnectivity.component_size`

[SimpleOnlineDynamicConnectivity のメソッド](#simpleonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1534)

```python
component_size(v: int) -> int
```

``v`` を含む連結成分のサイズを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の連結成分に属する任意の頂点。 |

**戻り値** — ``v`` を含む連結成分の頂点数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``v`` が範囲外の場合。 |

**時間計算量** — 期待計算量は ``O(log n)`` です。

## `HDLTOnlineDynamicConnectivity`

[メソッド](#hdltonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1556) · [Library Checker · dynamic_graph_vertex_add_component_sum.hdlt_online_dc](../../../test/library_checker/dynamic_graph_vertex_add_component_sum.hdlt_online_dc.test.py)

連結成分の集約値に対応する HDLT 方式のオンライン動的連結性のデータ構造。

森 ``F_i`` はレベル ``i`` 以上の木辺からなります。探索用の隣接情報は各辺が属するレベルだけに保存します。木辺を切断した後、小さい側の成分内で辺を昇格させるときは、木辺を先に昇格させてから内部の非木辺を昇格させます。両側を結ぶ辺が見つかれば、それを使って再接続します。

頂点の値はレベル 0 の森だけで管理し、上位の森は必要になった時点で作成します。

```python
HDLTOnlineDynamicConnectivity(
    n: int,
    e: ValueT,
    op: Callable[[ValueT, ValueT], ValueT],
    values: Sequence[ValueT] | None = None,
)
```

HDLT 動的連結性データ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |
| `e` | `ValueT` | ``op`` の単位元。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 連結成分の集約値に対する可換かつ結合的な演算。 |
| `values` | `Sequence[ValueT] \| None` | 各頂点の初期値。省略した場合、すべての頂点の値は ``e`` です。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``values`` の長さが ``n`` と異なる場合。 |

**構築時間** — ``O(n)``

**計算量の記号**

n は頂点数、m は同時に存在する辺数の最大値、L は作成済みのレベル数です。``n`` が正のとき、L は最大 ``1 + floor(log n)`` です。

**空間計算量** — O(n L + m)

**使用例**

```python
from cplib.graph import HDLTOnlineDynamicConnectivity

from operator import add
graph = HDLTOnlineDynamicConnectivity(3, 0, add)
graph.insert_edge(0, 1), graph.insert_edge(1, 2)  # => (True, True)
graph.erase_edge(0, 1)  # => True
graph.same(0, 2)  # => False
```

### `HDLTOnlineDynamicConnectivity` メソッド

[`SimpleOnlineDynamicConnectivity`](#simpleonlinedynamicconnectivity) のメソッドを継承します。

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`insert_edge`](#hdltonlinedynamicconnectivityinsert_edge) | 辺 ``(u, v)`` を追加します。 | 期待計算量は ``O(log n)`` です。 |
| [`erase_edge`](#hdltonlinedynamicconnectivityerase_edge) | 辺 ``(u, v)`` を削除します。 | 償却期待計算量は ``O(log^2 n)`` です。これに加えて、各レベルの森を初めて作るときに 1 回だけ ``O(n)`` かかります。 |
| [`same`](#hdltonlinedynamicconnectivitysame) | ``u`` と ``v`` が連結しているかを返します。 | 期待計算量は ``O(log n)`` です。 |
| [`set`](#hdltonlinedynamicconnectivityset) | 頂点 ``v`` の値を上書きします。 | 期待計算量は ``O(log n)`` です。 |
| [`get`](#hdltonlinedynamicconnectivityget) | 頂点 ``v`` の値を返します。 | ``O(1)``. |
| [`component_aggregate`](#hdltonlinedynamicconnectivitycomponent_aggregate) | ``v`` を含む連結成分の集約値を返します。 | 期待計算量は ``O(log n)`` です。 |
| [`component_size`](#hdltonlinedynamicconnectivitycomponent_size) | ``v`` を含む連結成分のサイズを返します。 | 期待計算量は ``O(log n)`` です。 |

### `HDLTOnlineDynamicConnectivity.insert_edge`

[HDLTOnlineDynamicConnectivity のメソッド](#hdltonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1729)

```python
insert_edge(u: int, v: int) -> bool
```

辺 ``(u, v)`` を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の端点。 |
| `v` | `int` | 2 つ目の端点。 |

**戻り値** — 追加した辺が全域森の辺になった場合は ``True``、それ以外は ``False``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 辺がすでに存在するか、自己ループである場合。 |

**時間計算量** — 期待計算量は ``O(log n)`` です。

### `HDLTOnlineDynamicConnectivity.erase_edge`

[HDLTOnlineDynamicConnectivity のメソッド](#hdltonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1757)

```python
erase_edge(u: int, v: int) -> bool
```

辺 ``(u, v)`` を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の端点。 |
| `v` | `int` | 2 つ目の端点。 |

**戻り値** — 削除した辺が全域森の辺だった場合は ``True``、それ以外は ``False``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 辺が存在しないか、自己ループである場合。 |

**時間計算量** — 償却期待計算量は ``O(log^2 n)`` です。これに加えて、各レベルの森を初めて作るときに 1 回だけ ``O(n)`` かかります。

### `HDLTOnlineDynamicConnectivity.same`

[HDLTOnlineDynamicConnectivity のメソッド](#hdltonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1790)

```python
same(u: int, v: int) -> bool
```

``u`` と ``v`` が連結しているかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の頂点。 |
| `v` | `int` | 2 つ目の頂点。 |

**戻り値** — 2 つの頂点が同じ連結成分に属している場合は ``True``、それ以外の場合は ``False`` を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの頂点番号が範囲外の場合。 |

**時間計算量** — 期待計算量は ``O(log n)`` です。

### `HDLTOnlineDynamicConnectivity.set`

[HDLTOnlineDynamicConnectivity のメソッド](#hdltonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1814)

```python
set(v: int, value: ValueT) -> None
```

頂点 ``v`` の値を上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の頂点。 |
| `value` | `ValueT` | 新しい値。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``v`` が範囲外の場合。 |

**時間計算量** — 期待計算量は ``O(log n)`` です。

### `HDLTOnlineDynamicConnectivity.get`

[HDLTOnlineDynamicConnectivity のメソッド](#hdltonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1836)

```python
get(v: int) -> ValueT
```

頂点 ``v`` の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の頂点。 |

**戻り値** — ``v`` に現在格納されている値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``v`` が範囲外の場合。 |

**時間計算量** — ``O(1)``.

### `HDLTOnlineDynamicConnectivity.component_aggregate`

[HDLTOnlineDynamicConnectivity のメソッド](#hdltonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1857)

```python
component_aggregate(v: int) -> ValueT
```

``v`` を含む連結成分の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の連結成分に属する任意の頂点。 |

**戻り値** — ``v`` を含む連結成分の集約値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``v`` が範囲外の場合。 |

**時間計算量** — 期待計算量は ``O(log n)`` です。

### `HDLTOnlineDynamicConnectivity.component_size`

[HDLTOnlineDynamicConnectivity のメソッド](#hdltonlinedynamicconnectivity-メソッド) · [ソース](../connectivity.py#L1878)

```python
component_size(v: int) -> int
```

``v`` を含む連結成分のサイズを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の連結成分に属する任意の頂点。 |

**戻り値** — ``v`` を含む連結成分の頂点数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``v`` が範囲外の場合。 |

**時間計算量** — 期待計算量は ``O(log n)`` です。
