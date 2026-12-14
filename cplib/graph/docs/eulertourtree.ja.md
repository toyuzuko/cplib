<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.eulertourtree

[English](eulertourtree.md)

[パッケージガイド](../README.ja.md) · [ソース](../eulertourtree.py)

[`EulerTourTree`](#eulertourtree)

## `EulerTourTree`

[メソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L10)

連結成分の集約値に対応する、動的な森向けのオイラーツアー木。

各木を巡回するオイラーツアーとして表し、暗黙 treap に格納します。各頂点に対応するループノードはツアーに 1 回だけ現れ、無向辺には有向辺ノードが 2 つずつ対応します。連結成分の集約には頂点のループノードだけを使います。

辺を追加・削除しながら連結性を判定するアルゴリズムの基礎となるデータ構造です。次の操作に対応しています。

- ``link(child, parent)`` は、ある連結成分を別の連結成分の頂点の下につなぎます。
- ``cut(u, v)`` は木の辺 ``(u, v)`` を削除します。
- ``reroot(v)`` は、頂点 ``v`` が根になるようにオイラーツアーの開始位置を変えます。
- ``same(u, v)`` は、頂点 ``u`` と ``v`` が同じ連結成分に属するかを判定します。
- ``set(v, x)`` は頂点 ``v`` の値を ``x`` に更新し、``get(v)`` はその頂点の現在の値を返します。
- ``component_aggregate(v)`` は、頂点 ``v`` が属する連結成分内の頂点の値を集約します。

オイラーツアーの順序は現在の根と更新順に依存するため、連結成分の集約に使う ``op`` は可換モノイド演算である必要があります。

削除済みの辺ノードは再利用されます。確保領域はリンク・カット回数ではなく、同時に保持する最大の森のサイズで決まります。

```python
EulerTourTree(n: int, e: ValueT, op: Callable[[ValueT, ValueT], ValueT])
```

孤立頂点 n 個からなる森を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |
| `e` | `ValueT` | ``op`` の単位元。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 連結成分の集約に使う結合的な演算。オイラーツアーの順序が固定されないため、可換モノイド演算が望まれます。 |

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `n` | 頂点数。 |
| `e` | ``op`` の単位元。 |
| `op` | 連結成分の集約に使う結合的演算。 |
| `root_node` | 各頂点をそれぞれのループノードに対応付けます。 |
| `edge_node` | 各無向辺を対応する 2 つの有向辺ノードに対応付けます。 |
| `val` | 全ノードの値。 |
| `acc` | 各ノードの連結成分の集約値。 |
| `mark_val` | 全ノードの補助マーカーの値。 |
| `mark_acc` | 各ノードの連結成分におけるマーカーの集約値。 |
| `pri` | 全ノードの treap の優先度。 |
| `ptr` | 全ノードの子へのポインタ。ノード node の左の子を ptr[node << 1]、右の子を ptr[node << 1 \| 1] が指します。 |
| `par` | 全ノードの親へのポインタ。 |
| `size` | 各部分木のサイズ。 |
| `vertex_count` | 各部分木に含まれる頂点のループノード数。 |
| `is_vertex` | 各ノードが頂点ループノードかどうかを示すフラグ。 |
| `vertex_id` | 頂点のループノードに対応する頂点 ID。辺ノードには ``-1`` が対応します。 |

**使用例**

```python
from cplib.graph import EulerTourTree

from operator import add
ett = EulerTourTree(3, 0, add)
ett.build([1, 2, 3])
ett.link(0, 1)
ett.link(1, 2)
ett.component_aggregate(0)  # => 6
ett.cut(1, 2)
ett.same(0, 2)  # => False
```

**空間計算量** — O(n)

### `EulerTourTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#eulertourtreebuild) | 辺をリンクする前に頂点の値を初期化します。 | O(n). |
| [`same`](#eulertourtreesame) | ``u`` と ``v`` が同じ木に属するかどうかを返します。 | 期待計算量は O(log n) です。 |
| [`reroot`](#eulertourtreereroot) | ``v`` が木の根になるよう、オイラーツアーの開始位置を変えます。 | 期待計算量は O(log n) です。 |
| [`link`](#eulertourtreelink) | 子側の木の根をその子に変更し、``parent`` の下につなぎます。 | 期待計算量は O(log n) です。 |
| [`cut`](#eulertourtreecut) | 木の辺 ``(u, v)`` を削除します。 | 期待計算量は O(log n) です。 |
| [`set`](#eulertourtreeset) | 頂点 ``v`` の値を上書きします。 | 期待計算量は O(log n) です。 |
| [`get`](#eulertourtreeget) | 頂点 ``v`` に格納された値を返します。 | O(1). |
| [`set_mark`](#eulertourtreeset_mark) | 頂点 ``v`` の補助マーカー値を設定します。 | 期待計算量は O(log n) です。 |
| [`component_has_marked`](#eulertourtreecomponent_has_marked) | ``v`` を含む連結成分にマーク済みの頂点があるかどうかを返します。 | 期待計算量は O(log n) です。 |
| [`find_marked`](#eulertourtreefind_marked) | ``v`` を含む連結成分のマーク済み頂点を 1 つ返します。 | 期待計算量は O(log n) です。 |
| [`component_aggregate`](#eulertourtreecomponent_aggregate) | ``v`` を含む連結成分の集約値を返します。 | 期待計算量は O(log n) です。 |
| [`component_size`](#eulertourtreecomponent_size) | ``v`` を含む連結成分の頂点数を返します。 | 期待計算量は O(log n) です。 |
| [`component_vertices`](#eulertourtreecomponent_vertices) | ``v`` を含む連結成分の頂点一覧を返します。 | 期待計算量は ``O(k + log n)`` です。ここで ``k`` は連結成分のサイズです。 |

### `EulerTourTree.build`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L223)

```python
build(values: Sequence[ValueT]) -> None
```

辺をリンクする前に頂点の値を初期化します。

初期化時に、最初の ``link`` より前にだけ呼び出します。既存の森の集約値は再構築しません。リンク後に頂点値を更新するには ``set`` を使います。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[ValueT]` | 頂点 ``0`` から ``n - 1`` までの初期値。 |

**戻り値** — なし。

**時間計算量** — O(n).

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``values`` の長さが ``n`` と異なる場合。 |

### `EulerTourTree.same`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L250)

```python
same(u: int, v: int) -> bool
```

``u`` と ``v`` が同じ木に属するかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の頂点。 |
| `v` | `int` | 2 つ目の頂点。 |

**戻り値** — 2 頂点が連結なら ``True``、そうでなければ ``False``。

**時間計算量** — 期待計算量は O(log n) です。

### `EulerTourTree.reroot`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L266)

```python
reroot(v: int) -> None
```

``v`` が木の根になるよう、オイラーツアーの開始位置を変えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 表現木の新しい根。 |

**戻り値** — なし。

**時間計算量** — 期待計算量は O(log n) です。

### `EulerTourTree.link`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L287)

```python
link(child: int, parent: int) -> None
```

子側の木の根をその子に変更し、``parent`` の下につなぎます。

親のオイラーツアーの開始位置は維持されます。拒否された link では森と各オイラーツアーは変化しません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | リンク前にその連結成分の根にする端点。 |
| `parent` | `int` | 接続先となる別の連結成分内の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点がすでに同じ木に属している場合。 |

**時間計算量** — 期待計算量は O(log n) です。

### `EulerTourTree.cut`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L324)

```python
cut(u: int, v: int) -> None
```

木の辺 ``(u, v)`` を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の端点。 |
| `v` | `int` | 2 つ目の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | その辺が木の辺として存在しない場合。 |

**時間計算量** — 期待計算量は O(log n) です。

### `EulerTourTree.set`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L366)

```python
set(v: int, value: ValueT) -> None
```

頂点 ``v`` の値を上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の頂点。 |
| `value` | `ValueT` | 新しい値。 |

**戻り値** — なし。

**時間計算量** — 期待計算量は O(log n) です。

### `EulerTourTree.get`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L386)

```python
get(v: int) -> ValueT
```

頂点 ``v`` に格納された値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の頂点。 |

**戻り値** — ``v`` の現在の値。

**時間計算量** — O(1).

### `EulerTourTree.set_mark`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L401)

```python
set_mark(v: int, mark: int) -> None
```

頂点 ``v`` の補助マーカー値を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の頂点。 |
| `mark` | `int` | 新しい非負のマーカー値。 |

**戻り値** — なし。

**時間計算量** — 期待計算量は O(log n) です。

### `EulerTourTree.component_has_marked`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L421)

```python
component_has_marked(v: int) -> bool
```

``v`` を含む連結成分にマーク済みの頂点があるかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の連結成分に属する任意の頂点。 |

**戻り値** — 連結成分内にマーカーの値が正の頂点が 1 つでもあれば ``True``、なければ ``False``。

**時間計算量** — 期待計算量は O(log n) です。

### `EulerTourTree.find_marked`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L436)

```python
find_marked(v: int) -> int
```

``v`` を含む連結成分のマーク済み頂点を 1 つ返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の連結成分に属する任意の頂点。 |

**戻り値** — マーカー値が正の頂点、またはそのような頂点が存在しない場合は ``-1``。

**時間計算量** — 期待計算量は O(log n) です。

### `EulerTourTree.component_aggregate`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L462)

```python
component_aggregate(v: int) -> ValueT
```

``v`` を含む連結成分の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の連結成分に属する任意の頂点。 |

**戻り値** — 連結成分内の全頂点の値を集約した結果。

**時間計算量** — 期待計算量は O(log n) です。

### `EulerTourTree.component_size`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L477)

```python
component_size(v: int) -> int
```

``v`` を含む連結成分の頂点数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の連結成分に属する任意の頂点。 |

**戻り値** — 連結成分に含まれる頂点数。

**時間計算量** — 期待計算量は O(log n) です。

### `EulerTourTree.component_vertices`

[EulerTourTree のメソッド](#eulertourtree-メソッド) · [ソース](../eulertourtree.py#L492)

```python
component_vertices(v: int) -> list[int]
```

``v`` を含む連結成分の頂点一覧を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 対象の連結成分に属する任意の頂点。 |

**戻り値** — オイラーツアー順の頂点のリスト。各頂点はちょうど 1 回現れます。

**時間計算量** — 期待計算量は ``O(k + log n)`` です。ここで ``k`` は連結成分のサイズです。
