<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.linkcut

[English](linkcut.md)

[パッケージガイド](../README.ja.md) · [ソース](../linkcut.py)

[`LinkCutTree`](#linkcuttree) · [`BidirectionalLinkCutTree`](#bidirectionallinkcuttree) · [`LazyPathLinkCutTree`](#lazypathlinkcuttree) · [`LazySubtreeLinkCutTree`](#lazysubtreelinkcuttree) · [`DynamicTreeAddTreeSum`](#dynamictreeaddtreesum) · [`RerootingLinkCutTree`](#rerootinglinkcuttree) · [`RerootingLinkCutTreeWithEdges`](#rerootinglinkcuttreewithedges)

## `LinkCutTree`

[メソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L10) · [Library Checker · dynamic_tree_vertex_add_path_sum](../../../test/library_checker/dynamic_tree_vertex_add_path_sum.test.py) · [Library Checker · unionfind.linkcut](../../../test/library_checker/unionfind.linkcut.test.py)

パスの向きに依存しない集約に対応する、動的な森向けの Link-Cut Tree。

スプレイ木を使った標準的な Link-Cut Tree です。森に対する ``link``、``cut``、``reroot``、パスクエリに対応します。各優先パスのクラスタには、結合的な演算 ``op`` による片方向の集約値だけを保持します。パスをたどる向きによって答えが変わらないクエリに使えます。

動的な木上で、パス上の総和、XOR、最小値、最大値など、演算が可換またはパスをたどる向きに依存しない集約に使えます。

```python
LinkCutTree(n: int, e: ValueT, op: Callable[[ValueT, ValueT], ValueT])
```

空の動的な森を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |
| `e` | `ValueT` | ``op`` の単位元。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | パスの集約に使う結合的な演算。 |

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `n` | 頂点数。 |
| `val` | 各頂点に格納する値。 |
| `sum` | 各頂点を根とするスプレイ部分木の集約値。 |
| `op` | パスの集約に使う結合的な演算。 |
| `ptr` | スプレイ木のポインタとフラグを 1 つの整数配列に詰めています。各頂点 ``v`` について、ptr[v << 2 \| 0] は左の子、ptr[v << 2 \| 1] は右の子、ptr[v << 2 \| 2] は親を表します（存在しなければ ``-1``）。ptr[v << 2 \| 3] は ``v`` における優先パスの反転フラグ（0 または 1）です。 |

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import LinkCutTree

from operator import add
lct = LinkCutTree(3, 0, add)
lct.build([1, 2, 3])
lct.link(1, 0)
lct.link(2, 1)
lct.path_prod(0, 2)  # => 6
lct.get(1)  # => 2
lct.same(0, 2)  # => True
lct.cut_parent(2)
lct.same(0, 2)  # => False
lct.link(child=1, parent=2)
lct.root(0)  # => 2
lct.cut(0, 1)
lct.same(0, 1)  # => False
```

### `LinkCutTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#linkcuttreebuild) | 辺をリンクする前に頂点の値を初期化します。 | O(n) |
| [`access`](#linkcuttreeaccess) | ``v`` から現在の根までを 1 本の優先パスにまとめます。 | O(log n) の償却時間 |
| [`link`](#linkcuttreelink) | 子側の木の根をその子に変更し、``parent`` の下につなぎます。 | 償却計算量 O(log n)。 |
| [`cut`](#linkcuttreecut) | 2 頂点間の辺を削除します。端点の順序は問いません。 | 償却計算量 O(log n)。 |
| [`cut_parent`](#linkcuttreecut_parent) | ``child`` と現在の親との辺を削除します。 | 償却計算量 O(log n)。 |
| [`reroot`](#linkcuttreereroot) | ``v`` を表現木の根にします。 | O(log n) の償却時間 |
| [`set`](#linkcuttreeset) | 頂点に格納された値を上書きします。 | O(log n) の償却時間 |
| [`get`](#linkcuttreeget) | 根を変えずに頂点の値を返します。 | O(1). |
| [`path_prod`](#linkcuttreepath_prod) | ``u`` から ``v`` への単純パス上の集約値を返します。 | O(log n) の償却時間 |
| [`root`](#linkcuttreeroot) | ``v`` を含む表現木の根を返します。 | O(log n) の償却時間 |
| [`same`](#linkcuttreesame) | 2 頂点が同じ木に属するかどうかを返します。 | 償却計算量 O(log n)。 |
| [`parent`](#linkcuttreeparent) | 現在の表現木における ``v`` の親を返します。 | O(log n) の償却時間 |

### `LinkCutTree.build`

[LinkCutTree のメソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L157)

```python
build(arr: list[ValueT]) -> None
```

辺をリンクする前に頂点の値を初期化します。

初期化時に、最初の ``link`` より前にだけ呼び出します。既存の森の集約値は再構築しません。リンク後に頂点値を更新するには ``set`` を使います。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[ValueT]` | 頂点 ``0`` から ``n - 1`` までの初期値。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `LinkCutTree.access`

[LinkCutTree のメソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L177)

```python
access(v: int) -> None
```

``v`` から現在の根までを 1 本の優先パスにまとめます。

呼び出し後、``v`` を根とするスプレイ木は、表現木の根から ``v`` までのパスだけを表します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 現在の根までのパスを取り出す頂点。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `LinkCutTree.link`

[LinkCutTree のメソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L203)

```python
link(child: int, parent: int) -> None
```

子側の木の根をその子に変更し、``parent`` の下につなぎます。

親連結成分の以前の根は保持されます。拒否されたリンクについては、木の構造、頂点値、および表現されている根が維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | リンク前にその連結成分の根にする端点。 |
| `parent` | `int` | 接続先となる別の連結成分内の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点がすでに同じ木に属している場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `LinkCutTree.cut`

[LinkCutTree のメソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L237)

```python
cut(u: int, v: int) -> None
```

2 頂点間の辺を削除します。端点の順序は問いません。

切断後の成分の根はそれぞれ ``u`` と ``v`` になります。切断できない場合、木の構造、値、表現木の根は変わりません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 辺の一方の端点。 |
| `v` | `int` | 辺のもう一方の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点間に既存の辺がない場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `LinkCutTree.cut_parent`

[LinkCutTree のメソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L284)

```python
cut_parent(child: int) -> None
```

``child`` と現在の親との辺を削除します。

親側の連結成分は根を維持し、切り離された連結成分は ``child`` を根とします。拒否された cut では、木構造、値、根は変化しません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | 親との間の辺を削除する頂点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点番号が範囲外の場合。 |
| `ValueError` | ``child`` がすでに表現木の根の場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `LinkCutTree.reroot`

[LinkCutTree のメソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L313)

```python
reroot(v: int) -> None
```

``v`` を表現木の根にします。

表現される動的木の根を変更します。補助スプレイ木の根は内部で管理します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | ``v`` を含む木の新しい根。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `LinkCutTree.set`

[LinkCutTree のメソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L333)

```python
set(v: int, x: ValueT) -> None
```

頂点に格納された値を上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 更新する頂点。 |
| `x` | `ValueT` | 新しい値。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `LinkCutTree.get`

[LinkCutTree のメソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L351)

```python
get(v: int) -> ValueT
```

根を変えずに頂点の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 頂点番号。 |

**戻り値** — ``v`` に格納されている現在の値。

**時間計算量** — O(1).

### `LinkCutTree.path_prod`

[LinkCutTree のメソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L365)

```python
path_prod(u: int, v: int) -> ValueT
```

``u`` から ``v`` への単純パス上の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | クエリ対象の経路の一方の端点。 |
| `v` | `int` | クエリ対象の経路のもう一方の端点。 |

**戻り値** — 経路上の集約値。

**時間計算量** — O(log n) の償却時間

### `LinkCutTree.root`

[LinkCutTree のメソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L383)

```python
root(v: int) -> int
```

``v`` を含む表現木の根を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 根を調べる対象の頂点。 |

**戻り値** — 表現木の根。

**時間計算量** — O(log n) の償却時間

### `LinkCutTree.same`

[LinkCutTree のメソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L404)

```python
same(u: int, v: int) -> bool
```

2 頂点が同じ木に属するかどうかを返します。

表現木の根は維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 最初の頂点番号。 |
| `v` | `int` | 2 番目の頂点番号。 |

**戻り値** — ``u`` と ``v`` が連結している場合は ``True``、そうでなければ ``False``。

**時間計算量** — 償却計算量 O(log n)。

### `LinkCutTree.parent`

[LinkCutTree のメソッド](#linkcuttree-メソッド) · [ソース](../linkcut.py#L425)

```python
parent(v: int) -> int
```

現在の表現木における ``v`` の親を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 親を調べる頂点。 |

**戻り値** — 親頂点、または ``v`` が表現木の根ノードの場合は ``-1``。

**時間計算量** — O(log n) の償却時間

## `BidirectionalLinkCutTree`

[メソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L450) · [Library Checker · dynamic_tree_vertex_set_path_composite](../../../test/library_checker/dynamic_tree_vertex_set_path_composite.test.py)

パスの向きに応じた集約に対応する、動的な森向けの Link-Cut Tree。

各スプレイノードについて順方向と逆方向の集約値を保持するため、経路方向に依存する集約に適しています。優先パスの反転時には両方向のキャッシュを入れ替えるので、呼び出し側は反転用コールバックを用意する必要がありません。

アフィン合成、行列積など、``u -> v`` と ``v -> u`` で答えが異なる非可換なパスクエリに使えます。

```python
BidirectionalLinkCutTree(n: int, e: ValueT, op: Callable[[ValueT, ValueT], ValueT])
```

パスの向きに応じた集約に対応する空の動的な森を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |
| `e` | `ValueT` | ``op`` の単位元。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 順方向の経路合成に使う結合演算。 |

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `n` | 頂点数。 |
| `val` | 各頂点に格納する値。 |
| `sum` | 各頂点を根とするスプレイ部分木の順方向集約値。 |
| `rev` | 各頂点を根とするスプレイ部分木の逆方向集約値。 |
| `op` | パスの集約に使う結合的な演算。 |
| `ptr` | スプレイ木のポインタとフラグを 1 つの整数配列に詰めています。各頂点 ``v`` について、ptr[v << 2 \| 0] は左の子、ptr[v << 2 \| 1] は右の子、ptr[v << 2 \| 2] は親を表します（存在しなければ ``-1``）。ptr[v << 2 \| 3] は ``v`` における優先パスの反転フラグ（0 または 1）です。 |

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import BidirectionalLinkCutTree

def op(left: str, right: str) -> str:
    return left + right
lct = BidirectionalLinkCutTree(3, '', op)
lct.build(['a', 'b', 'c'])
lct.link(1, 0)
lct.link(2, 1)
lct.path_prod(0, 2)  # => ('abc', 'cba')
```

### `BidirectionalLinkCutTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#bidirectionallinkcuttreebuild) | 辺をリンクする前に頂点の値を初期化します。 | O(n) |
| [`access`](#bidirectionallinkcuttreeaccess) | ``v`` から現在の根までを 1 本の優先パスにまとめます。 | O(log n) の償却時間 |
| [`link`](#bidirectionallinkcuttreelink) | 子側の木の根をその子に変更し、``parent`` の下につなぎます。 | 償却計算量 O(log n)。 |
| [`cut`](#bidirectionallinkcuttreecut) | 2 頂点間の辺を削除します。端点の順序は問いません。 | 償却計算量 O(log n)。 |
| [`cut_parent`](#bidirectionallinkcuttreecut_parent) | ``child`` と現在の親との辺を削除します。 | 償却計算量 O(log n)。 |
| [`reroot`](#bidirectionallinkcuttreereroot) | ``v`` を表現木の根にします。 | O(log n) の償却時間 |
| [`set`](#bidirectionallinkcuttreeset) | 頂点に格納された値を上書きします。 | O(log n) の償却時間 |
| [`get`](#bidirectionallinkcuttreeget) | 根を変えずに頂点の値を返します。 | O(1). |
| [`path_prod`](#bidirectionallinkcuttreepath_prod) | ``u`` と ``v`` の間の経路上の両方向の集約値を返します。 | O(log n) の償却時間 |
| [`root`](#bidirectionallinkcuttreeroot) | ``v`` を含む表現木の根を返します。 | O(log n) の償却時間 |
| [`same`](#bidirectionallinkcuttreesame) | 2 頂点が同じ木に属するかどうかを返します。 | 償却計算量 O(log n)。 |
| [`parent`](#bidirectionallinkcuttreeparent) | 現在の表現木における ``v`` の親を返します。 | O(log n) の償却時間 |

### `BidirectionalLinkCutTree.build`

[BidirectionalLinkCutTree のメソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L602)

```python
build(arr: list[ValueT]) -> None
```

辺をリンクする前に頂点の値を初期化します。

初期化時に、最初の ``link`` より前にだけ呼び出します。既存の森の集約値は再構築しません。リンク後に頂点値を更新するには ``set`` を使います。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[ValueT]` | 頂点 ``0`` から ``n - 1`` までの初期値。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `BidirectionalLinkCutTree.access`

[BidirectionalLinkCutTree のメソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L624)

```python
access(v: int) -> None
```

``v`` から現在の根までを 1 本の優先パスにまとめます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 現在の根までのパスを取り出す頂点。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `BidirectionalLinkCutTree.link`

[BidirectionalLinkCutTree のメソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L649)

```python
link(child: int, parent: int) -> None
```

子側の木の根をその子に変更し、``parent`` の下につなぎます。

親連結成分の以前の根は保持されます。拒否されたリンクについては、木の構造、頂点値、および表現されている根が維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | リンク前にその連結成分の根にする端点。 |
| `parent` | `int` | 接続先となる別の連結成分内の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点がすでに同じ木に属している場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `BidirectionalLinkCutTree.cut`

[BidirectionalLinkCutTree のメソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L683)

```python
cut(u: int, v: int) -> None
```

2 頂点間の辺を削除します。端点の順序は問いません。

切断後の成分の根はそれぞれ ``u`` と ``v`` になります。切断できない場合、木の構造、値、表現木の根は変わりません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 辺の一方の端点。 |
| `v` | `int` | 辺のもう一方の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点間に既存の辺がない場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `BidirectionalLinkCutTree.cut_parent`

[BidirectionalLinkCutTree のメソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L730)

```python
cut_parent(child: int) -> None
```

``child`` と現在の親との辺を削除します。

親側の連結成分は根を維持し、切り離された連結成分は ``child`` を根とします。拒否された cut では、木構造、値、根は変化しません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | 親との間の辺を削除する頂点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点番号が範囲外の場合。 |
| `ValueError` | ``child`` がすでに表現木の根の場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `BidirectionalLinkCutTree.reroot`

[BidirectionalLinkCutTree のメソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L759)

```python
reroot(v: int) -> None
```

``v`` を表現木の根にします。

表現される動的木の根を変更します。補助スプレイ木の根は内部で管理します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | ``v`` を含む木の新しい根。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `BidirectionalLinkCutTree.set`

[BidirectionalLinkCutTree のメソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L779)

```python
set(v: int, x: ValueT) -> None
```

頂点に格納された値を上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 更新する頂点。 |
| `x` | `ValueT` | 新しい値。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `BidirectionalLinkCutTree.get`

[BidirectionalLinkCutTree のメソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L797)

```python
get(v: int) -> ValueT
```

根を変えずに頂点の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 頂点番号。 |

**戻り値** — ``v`` に格納されている現在の値。

**時間計算量** — O(1).

### `BidirectionalLinkCutTree.path_prod`

[BidirectionalLinkCutTree のメソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L811)

```python
path_prod(u: int, v: int) -> tuple[ValueT, ValueT]
```

``u`` と ``v`` の間の経路上の両方向の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | クエリ対象の経路の一方の端点。 |
| `v` | `int` | クエリ対象の経路のもう一方の端点。 |

**戻り値**

``(forward, backward)`` の組。``forward`` は ``u -> v``、``backward`` は ``v -> u`` の順の集約値です。

**時間計算量** — O(log n) の償却時間

### `BidirectionalLinkCutTree.root`

[BidirectionalLinkCutTree のメソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L830)

```python
root(v: int) -> int
```

``v`` を含む表現木の根を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 根を調べる対象の頂点。 |

**戻り値** — 表現木の根。

**時間計算量** — O(log n) の償却時間

### `BidirectionalLinkCutTree.same`

[BidirectionalLinkCutTree のメソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L852)

```python
same(u: int, v: int) -> bool
```

2 頂点が同じ木に属するかどうかを返します。

表現木の根は維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 最初の頂点番号。 |
| `v` | `int` | 2 番目の頂点番号。 |

**戻り値** — ``u`` と ``v`` が連結している場合は ``True``、そうでなければ ``False``。

**時間計算量** — 償却計算量 O(log n)。

### `BidirectionalLinkCutTree.parent`

[BidirectionalLinkCutTree のメソッド](#bidirectionallinkcuttree-メソッド) · [ソース](../linkcut.py#L873)

```python
parent(v: int) -> int
```

現在の表現木における ``v`` の親を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 親を調べる頂点。 |

**戻り値** — 親頂点、または ``v`` が表現木の根ノードの場合は ``-1``。

**時間計算量** — O(log n) の償却時間

## `LazyPathLinkCutTree`

[メソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L898)

遅延パス更新とパスクエリに対応する Link-Cut Tree。

``link``、``cut``、``reroot``、一点代入、一点取得、パスの遅延更新と集約クエリを扱います。各優先パスに向きに依存しない集約値を 1 つ保持するため、和、xor、最小値、最大値のような可換演算や、順序を反転しても結果が変わらない集約に使います。

アフィン合成や行列積など方向依存の演算には、このクラスではなく別の双方向対応版を使います。

```python
LazyPathLinkCutTree(
    n: int,
    e: ValueT,
    op: Callable[[ValueT, ValueT], ValueT],
    mapping: Callable[[ActionT, ValueT, int], ValueT],
    composition: Callable[[ActionT, ActionT], ActionT],
    lazy_identity: ActionT,
)
```

空の動的な森を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |
| `e` | `ValueT` | ``op`` の単位元。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | パスの集約に使う結合的な演算。 |
| `mapping` | `Callable[[ActionT, ValueT, int], ValueT]` | パスの集約値に対する遅延作用。引数は順に、遅延タグ、集約値、パスの長さです。頂点 1 つは長さ ``1`` のパスとして扱います。 |
| `composition` | `Callable[[ActionT, ActionT], ActionT]` | 遅延作用の合成演算。``composition(f, g)`` は ``g`` を適用してから ``f`` を適用することを表します。 |
| `lazy_identity` | `ActionT` | 遅延タグの単位元。 |

**構築時間** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import LazyPathLinkCutTree

from operator import add
tree = LazyPathLinkCutTree(2, 0, add, lambda d, s, n: s + d*n, add, 0)
tree.build([3, 4])
tree.link(1, 0)
tree.path_apply(0, 1, 2)
tree.path_prod(0, 1)  # => 11
```

### `LazyPathLinkCutTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#lazypathlinkcuttreebuild) | 辺をリンクする前に頂点の値を初期化します。 | O(n) |
| [`access`](#lazypathlinkcuttreeaccess) | ``v`` から現在の根までを 1 本の優先パスにまとめます。 | O(log n) の償却時間 |
| [`link`](#lazypathlinkcuttreelink) | 子側の木の根をその子に変更し、``parent`` の下につなぎます。 | 償却計算量 O(log n)。 |
| [`cut`](#lazypathlinkcuttreecut) | 2 頂点間の辺を削除します。端点の順序は問いません。 | 償却計算量 O(log n)。 |
| [`cut_parent`](#lazypathlinkcuttreecut_parent) | ``child`` と現在の親との辺を削除します。 | 償却計算量 O(log n)。 |
| [`reroot`](#lazypathlinkcuttreereroot) | ``v`` を表現木の根にします。 | O(log n) の償却時間 |
| [`set`](#lazypathlinkcuttreeset) | 頂点に格納された値を上書きします。 | O(log n) の償却時間 |
| [`get`](#lazypathlinkcuttreeget) | 頂点に格納された値を返します。 | O(log n) の償却時間 |
| [`path_apply`](#lazypathlinkcuttreepath_apply) | ``u`` から ``v`` へのパス上の全頂点に ``tag`` を適用します。 | O(log n) の償却時間 |
| [`path_prod`](#lazypathlinkcuttreepath_prod) | ``u`` から ``v`` への単純パス上の集約値を返します。 | O(log n) の償却時間 |
| [`root`](#lazypathlinkcuttreeroot) | ``v`` を含む表現木の根を返します。 | O(log n) の償却時間 |
| [`same`](#lazypathlinkcuttreesame) | 2 頂点が同じ木に属するかどうかを返します。 | 償却計算量 O(log n)。 |
| [`parent`](#lazypathlinkcuttreeparent) | 現在の表現木における ``v`` の親を返します。 | O(log n) の償却時間 |

### `LazyPathLinkCutTree.build`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1052)

```python
build(arr: list[ValueT]) -> None
```

辺をリンクする前に頂点の値を初期化します。

初期化時に、最初の ``link`` より前にだけ呼び出します。既存の森の集約値は再構築しません。リンク後に頂点値を更新するには ``set`` を使います。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[ValueT]` | 頂点 ``0`` から ``n - 1`` までの初期値。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `LazyPathLinkCutTree.access`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1074)

```python
access(v: int) -> None
```

``v`` から現在の根までを 1 本の優先パスにまとめます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 現在の根までのパスを取り出す頂点。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `LazyPathLinkCutTree.link`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1097)

```python
link(child: int, parent: int) -> None
```

子側の木の根をその子に変更し、``parent`` の下につなぎます。

親連結成分の以前の根は保持されます。拒否されたリンクについては、木の構造、頂点値、および表現されている根が維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | リンク前にその連結成分の根にする端点。 |
| `parent` | `int` | 接続先となる別の連結成分内の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点がすでに同じ木に属している場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `LazyPathLinkCutTree.cut`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1131)

```python
cut(u: int, v: int) -> None
```

2 頂点間の辺を削除します。端点の順序は問いません。

切断後の成分の根はそれぞれ ``u`` と ``v`` になります。切断できない場合、木の構造、値、表現木の根は変わりません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 辺の一方の端点。 |
| `v` | `int` | 辺のもう一方の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点間に既存の辺がない場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `LazyPathLinkCutTree.cut_parent`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1178)

```python
cut_parent(child: int) -> None
```

``child`` と現在の親との辺を削除します。

親側の連結成分は根を維持し、切り離された連結成分は ``child`` を根とします。拒否された cut では、木構造、値、根は変化しません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | 親との間の辺を削除する頂点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点番号が範囲外の場合。 |
| `ValueError` | ``child`` がすでに表現木の根の場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `LazyPathLinkCutTree.reroot`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1207)

```python
reroot(v: int) -> None
```

``v`` を表現木の根にします。

表現される動的木の根を変更します。補助スプレイ木の根は内部で管理します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | ``v`` を含む木の新しい根。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `LazyPathLinkCutTree.set`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1227)

```python
set(v: int, x: ValueT) -> None
```

頂点に格納された値を上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 更新する頂点。 |
| `x` | `ValueT` | 新しい値。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `LazyPathLinkCutTree.get`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1245)

```python
get(v: int) -> ValueT
```

頂点に格納された値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | クエリ対象の頂点。 |

**戻り値** — 現在の頂点値。

**時間計算量** — O(log n) の償却時間

### `LazyPathLinkCutTree.path_apply`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1261)

```python
path_apply(u: int, v: int, tag: ActionT) -> None
```

``u`` から ``v`` へのパス上の全頂点に ``tag`` を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 更新対象の経路の一方の端点。 |
| `v` | `int` | 更新対象の経路のもう一方の端点。 |
| `tag` | `ActionT` | 適用する遅延タグ。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `LazyPathLinkCutTree.path_prod`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1280)

```python
path_prod(u: int, v: int) -> ValueT
```

``u`` から ``v`` への単純パス上の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | クエリ対象の経路の一方の端点。 |
| `v` | `int` | クエリ対象の経路のもう一方の端点。 |

**戻り値** — 経路上の集約値。

**時間計算量** — O(log n) の償却時間

### `LazyPathLinkCutTree.root`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1298)

```python
root(v: int) -> int
```

``v`` を含む表現木の根を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 根を調べる対象の頂点。 |

**戻り値** — 表現木の根。

**時間計算量** — O(log n) の償却時間

### `LazyPathLinkCutTree.same`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1319)

```python
same(u: int, v: int) -> bool
```

2 頂点が同じ木に属するかどうかを返します。

表現木の根は維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 最初の頂点番号。 |
| `v` | `int` | 2 番目の頂点番号。 |

**戻り値** — ``u`` と ``v`` が連結している場合は ``True``、そうでなければ ``False``。

**時間計算量** — 償却計算量 O(log n)。

### `LazyPathLinkCutTree.parent`

[LazyPathLinkCutTree のメソッド](#lazypathlinkcuttree-メソッド) · [ソース](../linkcut.py#L1340)

```python
parent(v: int) -> int
```

現在の表現木における ``v`` の親を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 親を調べる頂点。 |

**戻り値** — 親頂点、または ``v`` が表現木の根ノードの場合は ``-1``。

**時間計算量** — O(log n) の償却時間

## `LazySubtreeLinkCutTree`

[メソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1365)

部分木への遅延更新と可換集約に対応する Link-Cut Tree。

各スプレイノードで優先パスの情報と仮想子の情報を保つ、従来の ``subtree_add/subtree_sum`` Link-Cut Tree 実装を直接抽象化したものです。

集約値は可換群を成す必要があります。``access`` が子クラスタを優先パスと仮想の子の集合の間で移すとき、集約値への寄与を加えたり取り除いたりするためです。遅延作用の合成では、親の累積タグからすでに各ノードに反映した分を取り除き、未適用分のタグを求められる必要があります。

```python
LazySubtreeLinkCutTree(
    n: int,
    e: ValueT,
    op: Callable[[ValueT, ValueT], ValueT],
    inv: Callable[[ValueT], ValueT],
    mapping: Callable[[ActionT, ValueT, int], ValueT],
    composition: Callable[[ActionT, ActionT], ActionT],
    lazy_difference: Callable[[ActionT, ActionT], ActionT],
    lazy_identity: ActionT,
)
```

部分木に対する遅延更新に対応する空の動的な森を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |
| `e` | `ValueT` | 集約に使う群の単位元。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 集約演算。 |
| `inv` | `Callable[[ValueT], ValueT]` | 集約値に対する逆演算。 |
| `mapping` | `Callable[[ActionT, ValueT, int], ValueT]` | 集約値への遅延作用。頂点 1 つはサイズ ``1`` の集約として扱います。 |
| `composition` | `Callable[[ActionT, ActionT], ActionT]` | 遅延作用の合成演算。 |
| `lazy_difference` | `Callable[[ActionT, ActionT], ActionT]` | 遅延タグの差分演算。 |
| `lazy_identity` | `ActionT` | 遅延タグの単位元。 |

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `n` | 頂点数。 |
| `val` | 各頂点に格納する値。 |
| `size_total` | 各頂点を根とするスプレイ部分木全体のサイズ。 |
| `size_light` | 各頂点の軽い（仮想子）部分木のサイズ。 |
| `sum_total` | 各頂点を根とするスプレイ部分木全体の集約値。 |
| `sum_light` | 各頂点の軽い（仮想子）部分木の集約値。 |
| `lazy_total` | 各ノードで累積したタグ。子への更新の伝播に使います。 |
| `lazy_snapshot` | このノードが親から受け取る更新のうち、どこまで処理を終えたかを示す親の累積タグ。 |
| `op` | パスの集約に使う結合的な演算。集約値はこの演算について可換群を成し、``inv`` はその逆演算です。 |
| `inv` | 優先パスと仮想子の間でクラスタを移す際に使う集約値の逆演算。 |
| `mapping` | 集約値への遅延作用。第 1 引数は遅延タグ、第 2 引数は集約値、第 3 引数はその集約が表す頂点数です。 |
| `composition` | 遅延作用の合成演算。 |
| `lazy_difference` | 親の累積タグと子のスナップショットから未適用のタグを求めます。作用が可換でない場合も、``composition(lazy_difference(f, g), g)`` が ``f`` と等しくなるようにします。 |
| `lazy_identity` | 遅延タグの単位元。 |

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import LazySubtreeLinkCutTree

def op(x: int, y: int) -> int:
    return x + y
def inv(x: int) -> int:
    return -x
def mapping(f: int, x: int, size: int) -> int:
    return x + f * size
def composition(f: int, g: int) -> int:
    return f + g
def lazy_difference(f: int, g: int) -> int:
    return f - g
lct = LazySubtreeLinkCutTree(3, 0, op, inv, mapping, composition, lazy_difference, 0)
lct.build([1, 2, 3])
lct.link(1, 0)
lct.link(2, 1)
lct.subtree_aggregate(0)  # => 6
lct.subtree_apply(1, 10)
lct.subtree_aggregate(0)  # => 26
```

### `LazySubtreeLinkCutTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#lazysubtreelinkcuttreebuild) | 辺をリンクする前に頂点の値を初期化します。 | O(n) |
| [`access`](#lazysubtreelinkcuttreeaccess) | ``vertex`` から現在の根までを 1 本の優先パスにまとめます。 | O(log n) の償却時間 |
| [`reroot`](#lazysubtreelinkcuttreereroot) | ``vertex`` を表現木の根にします。 | O(log n) の償却時間 |
| [`link`](#lazysubtreelinkcuttreelink) | 子側の木の根をその子に変更し、``parent`` の下につなぎます。 | 償却計算量 O(log n)。 |
| [`cut`](#lazysubtreelinkcuttreecut) | 2 頂点間の辺を削除します。端点の順序は問いません。 | 償却計算量 O(log n)。 |
| [`cut_parent`](#lazysubtreelinkcuttreecut_parent) | ``child`` と現在の親との辺を削除します。 | 償却計算量 O(log n)。 |
| [`set`](#lazysubtreelinkcuttreeset) | 頂点の値を上書きします。 | O(log n) の償却時間 |
| [`get`](#lazysubtreelinkcuttreeget) | 頂点の現在値を返します。 | O(log n) の償却時間 |
| [`root`](#lazysubtreelinkcuttreeroot) | ``vertex`` を含む木の根を返します。 | O(log n) の償却時間 |
| [`same`](#lazysubtreelinkcuttreesame) | 2 頂点が同じ木に属するかどうかを返します。 | 償却計算量 O(log n)。 |
| [`parent`](#lazysubtreelinkcuttreeparent) | ``vertex`` の親を返します。根の場合は ``-1`` を返します。 | O(log n) の償却時間 |
| [`tree_apply`](#lazysubtreelinkcuttreetree_apply) | ``vertex`` を含む木構造のすべての頂点に ``tag`` を適用します。 | O(log n) の償却時間 |
| [`tree_aggregate`](#lazysubtreelinkcuttreetree_aggregate) | ``vertex`` を含む木の集約値を返します。 | O(log n) の償却時間 |
| [`subtree_apply`](#lazysubtreelinkcuttreesubtree_apply) | ``vertex`` を根とする部分木に ``tag`` を適用します。 | O(log n) の償却時間 |
| [`subtree_aggregate`](#lazysubtreelinkcuttreesubtree_aggregate) | ``vertex`` を根とする部分木の集約値を返します。 | O(log n) の償却時間 |

### `LazySubtreeLinkCutTree.build`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1570)

```python
build(arr: list[ValueT]) -> None
```

辺をリンクする前に頂点の値を初期化します。

初期化時に、最初の ``link`` より前にだけ呼び出します。既存の森の集約値は再構築しません。リンク後に頂点値を更新するには ``set`` を使います。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[ValueT]` | データ構造の構築に使う列。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `LazySubtreeLinkCutTree.access`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1593)

```python
access(vertex: int) -> None
```

``vertex`` から現在の根までを 1 本の優先パスにまとめます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `LazySubtreeLinkCutTree.reroot`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1625)

```python
reroot(vertex: int) -> None
```

``vertex`` を表現木の根にします。

表現される動的木の根を変更します。補助スプレイ木の根は内部で管理します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `LazySubtreeLinkCutTree.link`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1645)

```python
link(child: int, parent: int) -> None
```

子側の木の根をその子に変更し、``parent`` の下につなぎます。

親連結成分の以前の根は保持されます。拒否されたリンクについては、木の構造、頂点値、および表現されている根が維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | リンク前にその連結成分の根にする端点。 |
| `parent` | `int` | 接続先となる別の連結成分内の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点がすでに同じ木に属している場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `LazySubtreeLinkCutTree.cut`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1680)

```python
cut(u: int, v: int) -> None
```

2 頂点間の辺を削除します。端点の順序は問いません。

切断後の成分の根はそれぞれ ``u`` と ``v`` になります。切断できない場合、木の構造、値、表現木の根は変わりません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 辺の一方の端点。 |
| `v` | `int` | 辺のもう一方の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点間に既存の辺がない場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `LazySubtreeLinkCutTree.cut_parent`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1729)

```python
cut_parent(child: int) -> None
```

``child`` と現在の親との辺を削除します。

親側の連結成分は根を維持し、切り離された連結成分は ``child`` を根とします。拒否された cut では、木構造、値、根は変化しません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | 親との間の辺を削除する頂点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点番号が範囲外の場合。 |
| `ValueError` | ``child`` がすでに表現木の根の場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `LazySubtreeLinkCutTree.set`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1758)

```python
set(vertex: int, value: ValueT) -> None
```

頂点の値を上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |
| `value` | `ValueT` | 保存された値または更新する値。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `LazySubtreeLinkCutTree.get`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1776)

```python
get(vertex: int) -> ValueT
```

頂点の現在値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値** — ``vertex`` に格納されている現在の値。

**時間計算量** — O(log n) の償却時間

### `LazySubtreeLinkCutTree.root`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1792)

```python
root(vertex: int) -> int
```

``vertex`` を含む木の根を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値** — ``vertex`` を含む木の根。

**時間計算量** — O(log n) の償却時間

### `LazySubtreeLinkCutTree.same`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1813)

```python
same(u: int, v: int) -> bool
```

2 頂点が同じ木に属するかどうかを返します。

表現木の根は維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 最初の頂点番号。 |
| `v` | `int` | 2 番目の頂点番号。 |

**戻り値** — ``u`` と ``v`` が連結している場合は ``True``、そうでなければ ``False``。

**時間計算量** — 償却計算量 O(log n)。

### `LazySubtreeLinkCutTree.parent`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1834)

```python
parent(vertex: int) -> int
```

``vertex`` の親を返します。根の場合は ``-1`` を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値** — 親頂点、または ``vertex`` が根の場合は ``-1``。

**時間計算量** — O(log n) の償却時間

### `LazySubtreeLinkCutTree.tree_apply`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1864)

```python
tree_apply(vertex: int, tag: ActionT) -> None
```

``vertex`` を含む木構造のすべての頂点に ``tag`` を適用します。

表現木の根は変わりません。``access`` や ``reroot`` を事前に呼び出す必要はありません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 対象の木に属する任意の頂点。 |
| `tag` | `ActionT` | その木のすべての頂点値に適用する遅延作用。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `LazySubtreeLinkCutTree.tree_aggregate`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1884)

```python
tree_aggregate(vertex: int) -> ValueT
```

``vertex`` を含む木の集約値を返します。

表現木の根は変わりません。``access`` や ``reroot`` を事前に呼び出す必要はありません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 対象の木に属する任意の頂点。 |

**戻り値** — その木のすべての頂点値の集約。

**時間計算量** — O(log n) の償却時間

### `LazySubtreeLinkCutTree.subtree_apply`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1903)

```python
subtree_apply(vertex: int, tag: ActionT, root: int | None = None) -> None
```

``vertex`` を根とする部分木に ``tag`` を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |
| `tag` | `ActionT` | 部分木内の各頂点に適用する遅延作用。 |
| `root` | `int \| None` | 更新前に表現木の根とする、同じ木に属する任意の頂点。変更は保持されます。省略時は現在の根を使います。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `LazySubtreeLinkCutTree.subtree_aggregate`

[LazySubtreeLinkCutTree のメソッド](#lazysubtreelinkcuttree-メソッド) · [ソース](../linkcut.py#L1935)

```python
subtree_aggregate(vertex: int, root: int | None = None) -> ValueT
```

``vertex`` を根とする部分木の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |
| `root` | `int \| None` | クエリ前に表現木の根とする、同じ木に属する任意の頂点。変更は保持されます。省略時は現在の根を使います。 |

**戻り値** — 指定した部分木の集約値。

**時間計算量** — O(log n) の償却時間

## `DynamicTreeAddTreeSum`

[メソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L1957) · [Library Checker · dynamic_tree_subtree_add_subtree_sum](../../../test/library_checker/dynamic_tree_subtree_add_subtree_sum.test.py)

部分木への加算と、部分木の総和クエリに対応する動的木。

`LazySubtreeLinkCutTree` のうち、整数の加算と総和に特化した実装です。

```python
DynamicTreeAddTreeSum(n: int)
```

整数の加算・総和に特化した構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |

**構築時間** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import DynamicTreeAddTreeSum

tree = DynamicTreeAddTreeSum(3)
tree.build([1, 2, 3])
tree.link(1, 0)
tree.link(2, 1)
tree.subtree_add(1, 5, root=0)
tree.subtree_sum(1, root=0), tree.tree_sum(0)  # => (15, 16)
```

### `DynamicTreeAddTreeSum` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#dynamictreeaddtreesumbuild) | 辺をリンクする前に頂点の値を初期化します。 | O(n) |
| [`access`](#dynamictreeaddtreesumaccess) | ``v`` から現在の根までを 1 本の優先パスにまとめます。 | O(log n) の償却時間 |
| [`link`](#dynamictreeaddtreesumlink) | 子側の木の根をその子に変更し、``parent`` の下につなぎます。 | 償却計算量 O(log n)。 |
| [`cut`](#dynamictreeaddtreesumcut) | 2 頂点間の辺を削除します。端点の順序は問いません。 | 償却計算量 O(log n)。 |
| [`cut_parent`](#dynamictreeaddtreesumcut_parent) | ``child`` と現在の親との辺を削除します。 | 償却計算量 O(log n)。 |
| [`reroot`](#dynamictreeaddtreesumreroot) | ``vertex`` を表現木の根にします。 | O(log n) の償却時間 |
| [`root`](#dynamictreeaddtreesumroot) | ``vertex`` を含む木の根を返します。 | O(log n) の償却時間 |
| [`same`](#dynamictreeaddtreesumsame) | 2 頂点が同じ木に属するかどうかを返します。 | 償却計算量 O(log n)。 |
| [`parent`](#dynamictreeaddtreesumparent) | ``vertex`` の親を返します。根の場合は ``-1`` を返します。 | O(log n) の償却時間 |
| [`set`](#dynamictreeaddtreesumset) | 頂点の値を上書きします。 | O(log n) の償却時間 |
| [`get`](#dynamictreeaddtreesumget) | 頂点の現在値を返します。 | O(log n) の償却時間 |
| [`subtree_add`](#dynamictreeaddtreesumsubtree_add) | ``vertex`` を根とする部分木内のすべての頂点に ``value`` を加算します。 | O(log n) の償却時間 |
| [`subtree_sum`](#dynamictreeaddtreesumsubtree_sum) | ``vertex`` を根とする部分木の和を返します。 | O(log n) の償却時間 |
| [`tree_add`](#dynamictreeaddtreesumtree_add) | ``vertex`` を含む木のすべての頂点に ``value`` を加算します。 | O(log n) の償却時間 |
| [`tree_sum`](#dynamictreeaddtreesumtree_sum) | ``vertex`` を含む木の全頂点値の合計を返します。 | O(log n) の償却時間 |

### `DynamicTreeAddTreeSum.build`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2001)

```python
build(arr: list[int]) -> None
```

辺をリンクする前に頂点の値を初期化します。

初期化時に、最初の ``link`` より前にだけ呼び出します。既存の森の集約値は再構築しません。リンク後に頂点値を更新するには ``set`` を使います。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[int]` | データ構造の構築に使う列。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `DynamicTreeAddTreeSum.access`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2020)

```python
access(v: int) -> None
```

``v`` から現在の根までを 1 本の優先パスにまとめます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 2 番目の頂点または端点の番号。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `DynamicTreeAddTreeSum.link`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2035)

```python
link(child: int, parent: int) -> None
```

子側の木の根をその子に変更し、``parent`` の下につなぎます。

親連結成分の以前の根は保持されます。拒否されたリンクについては、木の構造、頂点値、および表現されている根が維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | リンク前にその連結成分の根にする端点。 |
| `parent` | `int` | 接続先となる別の連結成分内の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点がすでに同じ木に属している場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `DynamicTreeAddTreeSum.cut`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2057)

```python
cut(u: int, v: int) -> None
```

2 頂点間の辺を削除します。端点の順序は問いません。

切断後の成分の根はそれぞれ ``u`` と ``v`` になります。切断できない場合、木の構造、値、表現木の根は変わりません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 辺の一方の端点。 |
| `v` | `int` | 辺のもう一方の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点間に既存の辺がない場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `DynamicTreeAddTreeSum.cut_parent`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2079)

```python
cut_parent(child: int) -> None
```

``child`` と現在の親との辺を削除します。

親側の連結成分は根を維持し、切り離された連結成分は ``child`` を根とします。拒否された cut では、木構造、値、根は変化しません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | 親との間の辺を削除する頂点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点番号が範囲外の場合。 |
| `ValueError` | ``child`` がすでに表現木の根の場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `DynamicTreeAddTreeSum.reroot`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2100)

```python
reroot(vertex: int) -> None
```

``vertex`` を表現木の根にします。

表現される動的木の根を変更します。補助スプレイ木の根は内部で管理します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `DynamicTreeAddTreeSum.root`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2118)

```python
root(vertex: int) -> int
```

``vertex`` を含む木の根を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値** — ``vertex`` を含む木の根。

**時間計算量** — O(log n) の償却時間

### `DynamicTreeAddTreeSum.same`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2133)

```python
same(u: int, v: int) -> bool
```

2 頂点が同じ木に属するかどうかを返します。

表現木の根は維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 最初の頂点番号。 |
| `v` | `int` | 2 番目の頂点番号。 |

**戻り値** — ``u`` と ``v`` が連結している場合は ``True``、そうでなければ ``False``。

**時間計算量** — 償却計算量 O(log n)。

### `DynamicTreeAddTreeSum.parent`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2150)

```python
parent(vertex: int) -> int
```

``vertex`` の親を返します。根の場合は ``-1`` を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値** — 親頂点、または ``vertex`` が根の場合は ``-1``。

**時間計算量** — O(log n) の償却時間

### `DynamicTreeAddTreeSum.set`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2165)

```python
set(vertex: int, value: int) -> None
```

頂点の値を上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |
| `value` | `int` | 保存された値または更新する値。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `DynamicTreeAddTreeSum.get`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2181)

```python
get(vertex: int) -> int
```

頂点の現在値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値** — ``vertex`` に格納されている現在の値。

**時間計算量** — O(log n) の償却時間

### `DynamicTreeAddTreeSum.subtree_add`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2196)

```python
subtree_add(vertex: int, value: int, root: int | None = None) -> None
```

``vertex`` を根とする部分木内のすべての頂点に ``value`` を加算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |
| `value` | `int` | 部分木内の各頂点に加える値。 |
| `root` | `int \| None` | 更新前に表現木の根とする、同じ木に属する任意の頂点。変更は保持されます。省略時は現在の根を使います。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `DynamicTreeAddTreeSum.subtree_sum`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2215)

```python
subtree_sum(vertex: int, root: int | None = None) -> int
```

``vertex`` を根とする部分木の和を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |
| `root` | `int \| None` | クエリ前に表現木の根とする、同じ木に属する任意の頂点。変更は保持されます。省略時は現在の根を使います。 |

**戻り値** — 指定された部分木の和を求めます。

**時間計算量** — O(log n) の償却時間

### `DynamicTreeAddTreeSum.tree_add`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2233)

```python
tree_add(vertex: int, value: int) -> None
```

``vertex`` を含む木のすべての頂点に ``value`` を加算します。

表現木の根は変わりません。事前の呼び出しは不要です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 対象の木に属する任意の頂点。 |
| `value` | `int` | その木の各頂点に加える値。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `DynamicTreeAddTreeSum.tree_sum`

[DynamicTreeAddTreeSum のメソッド](#dynamictreeaddtreesum-メソッド) · [ソース](../linkcut.py#L2251)

```python
tree_sum(vertex: int) -> int
```

``vertex`` を含む木の全頂点値の合計を返します。

表現木の根は変わりません。事前の呼び出しは不要です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 対象の木に属する任意の頂点。 |

**戻り値** — その木のすべての頂点値の合計。

**時間計算量** — O(log n) の償却時間

## `RerootingLinkCutTree`

[メソッド](#rerootinglinkcuttree-メソッド) · [ソース](../linkcut.py#L2269)

動的な木に対する全方位木 DP の集約を扱う Link-Cut Tree。

ここでいう全方位木 DP は、表現木の根を変えながら木 DP を評価する処理を指します。通常の Link-Cut Tree が備える根の変更に加えて、パスから分岐する枝の寄与を保持し、木全体と部分木の DP クエリに対応します。

辺が増減する森を管理します。根付き木と根なし木のどちらにも対応します。2 本の木の連結、既存の辺の切断、表現木の根の変更が可能です。根を変更した木全体、分岐する枝も含めて取り出したパスクラスタ、根付き部分木について集約値を求められます。

全方位木 DP 向けの実装です。集約値は和、最大値、部分木のサイズなど、目的に応じて選べます。必要な演算をコールバックとして渡し、木 DP を以下の形で表します。

- 仮想子または軽い部分木の `Point` 集約値。
- 優先パスクラスタ用の `Path` 集約値。
- 点の集約値に頂点の値を付け加える `add_vertex`
- パスの集約値を親側の点の集約値に対する寄与へ変換する `add_edge`
- 点の集約値どうしを結合する `rake`
- 点の集約値から点の寄与を取り除く `point_inv`
- パスの集約値どうしを連結する `compress`

`Point` の集約値は `rake` で可換群を成し、`point_identity` を単位元、`point_inv` を逆演算とする必要があります。これにより `access` 中に任意の順で寄与を加えたり取り除いたりできます。スプレイ木の回転ではパス上の頂点の順序を保ったまままとめ方が変わるため、`Path` の `compress` は結合的である必要があります。

頂点番号は ``0`` から ``n - 1`` です。各頂点の値は ``info`` に保存され、``set`` で更新できます。

```python
RerootingLinkCutTree(
    values: Sequence[ValueT],
    point_identity: PointT,
    add_vertex: Callable[[PointT, ValueT], PathT],
    add_edge: Callable[[PathT], PointT],
    rake: Callable[[PointT, PointT], PointT],
    point_inv: Callable[[PointT], PointT],
    compress: Callable[[PathT, PathT], PathT],
)
```

全方位木 DP に対応する Link-Cut Tree を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[ValueT]` | 各頂点の初期値。 |
| `point_identity` | `PointT` | 点の集約値に対する単位元。 |
| `add_vertex` | `Callable[[PointT, ValueT], PathT]` | 集約値に頂点の値を付け加えます。 |
| `add_edge` | `Callable[[PathT], PointT]` | パスの集約値を辺を通した寄与に変換します。 |
| `rake` | `Callable[[PointT, PointT], PointT]` | 軽い部分木の集約値に対する可換群演算。 |
| `point_inv` | `Callable[[PointT], PointT]` | ``rake`` に関する逆演算。 |
| `compress` | `Callable[[PathT, PathT], PathT]` | 経路上の集約値を結合します。 |

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `n` | 頂点数。 |
| `info` | 各頂点に格納する値。 |
| `point_identity` | 点の集約値に対する単位元。 |
| `add_vertex` | 点の集約値に頂点の値を付け加えます。 |
| `add_edge` | 経路集約値を点への寄与に変換します。 |
| `rake` | 点の集約値を結合します。 |
| `point_inv` | `access` 中に寄与を削除するための点集約値の逆演算。 |
| `compress` | 優先パスの情報を保つために経路集約値を結合します。 |

**使用例**

次の例では動的な木の頂点の重みの総和を保持します。`Point` と `Path` はどちらも整数で表します。

```python
from cplib.graph import RerootingLinkCutTree

weights = [1, 2, 3]
lct = RerootingLinkCutTree(
    weights,
    point_identity=0,
    add_vertex=lambda point, info: point + info,
    add_edge=lambda path: path,
    rake=lambda a, b: a + b,
    point_inv=lambda x: -x,
    compress=lambda a, b: a + b,
)
lct.link(1, 0)
lct.link(2, 1)
lct.tree_value(0)  # => 6
lct.path_cluster_value(0, 2)  # => 6
lct.path_cluster_value(0, 1)  # => 6
lct.set(1, 10)
lct.tree_value(2)  # => 14
```

``path_cluster_value(0, 1)`` にも、パスから分岐する枝の寄与として頂点 ``2`` が含まれます。パス上の値の総和を求めるには、パス専用の Link-Cut Tree を使います。

**空間計算量** — O(n)

### `RerootingLinkCutTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`access`](#rerootinglinkcuttreeaccess) | ``vertex`` から現在の根までを 1 本の優先パスにまとめます。 | O(log n) の償却時間 |
| [`reroot`](#rerootinglinkcuttreereroot) | ``vertex`` を表現木の根にします。 | O(log n) の償却時間 |
| [`link`](#rerootinglinkcuttreelink) | 子側の木の根をその子に変更し、``parent`` の下につなぎます。 | 償却計算量 O(log n)。 |
| [`cut`](#rerootinglinkcuttreecut) | 2 頂点間の辺を削除します。端点の順序は問いません。 | 償却計算量 O(log n)。 |
| [`cut_parent`](#rerootinglinkcuttreecut_parent) | ``child`` と現在の親との辺を削除します。 | 償却計算量 O(log n)。 |
| [`same`](#rerootinglinkcuttreesame) | ``u`` と ``v`` が同じ木に属するかどうかを返します。 | O(log n) の償却時間 |
| [`set`](#rerootinglinkcuttreeset) | ``vertex`` に格納された情報を上書きします。 | O(log n) の償却時間 |
| [`get`](#rerootinglinkcuttreeget) | ``vertex`` に保存された情報を返します。 | O(1) |
| [`tree_value`](#rerootinglinkcuttreetree_value) | ``vertex`` を根にした木全体の集約値を返します。 | O(log n) の償却時間 |
| [`path_cluster_value`](#rerootinglinkcuttreepath_cluster_value) | ``u -> v`` のパスを取り出し、そのクラスタの集約値を返します。 | O(log n) の償却時間 |
| [`subtree_value`](#rerootinglinkcuttreesubtree_value) | ``vertex`` を根とする部分木の集約値を返します。 | O(log n) の償却時間 |

### `RerootingLinkCutTree.access`

[RerootingLinkCutTree のメソッド](#rerootinglinkcuttree-メソッド) · [ソース](../linkcut.py#L2475)

```python
access(vertex: int) -> int
```

``vertex`` から現在の根までを 1 本の優先パスにまとめます。

表現木の根は変わりません。``vertex`` は、取り出したパスを表す補助スプレイ木の根になります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値**

優先パスをつなぐ際、最後に処理した頂点。それまでの優先パスの構成に依存するため、表現木の根とは限りません。

**時間計算量** — O(log n) の償却時間

### `RerootingLinkCutTree.reroot`

[RerootingLinkCutTree のメソッド](#rerootinglinkcuttree-メソッド) · [ソース](../linkcut.py#L2513)

```python
reroot(vertex: int) -> None
```

``vertex`` を表現木の根にします。

表現される動的木の根を変更します。補助スプレイ木の根は内部で管理します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `RerootingLinkCutTree.link`

[RerootingLinkCutTree のメソッド](#rerootinglinkcuttree-メソッド) · [ソース](../linkcut.py#L2533)

```python
link(child: int, parent: int) -> None
```

子側の木の根をその子に変更し、``parent`` の下につなぎます。

親連結成分の以前の根は保持されます。拒否されたリンクについては、木の構造、頂点値、および表現されている根が維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | リンク前にその連結成分の根にする端点。 |
| `parent` | `int` | 接続先となる別の連結成分内の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点がすでに同じ木に属している場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `RerootingLinkCutTree.cut`

[RerootingLinkCutTree のメソッド](#rerootinglinkcuttree-メソッド) · [ソース](../linkcut.py#L2567)

```python
cut(u: int, v: int) -> None
```

2 頂点間の辺を削除します。端点の順序は問いません。

切断後の成分の根はそれぞれ ``u`` と ``v`` になります。切断できない場合、木の構造、値、表現木の根は変わりません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 辺の一方の端点。 |
| `v` | `int` | 辺のもう一方の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 端点間に既存の辺がない場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `RerootingLinkCutTree.cut_parent`

[RerootingLinkCutTree のメソッド](#rerootinglinkcuttree-メソッド) · [ソース](../linkcut.py#L2615)

```python
cut_parent(child: int) -> None
```

``child`` と現在の親との辺を削除します。

親側の連結成分は根を維持し、切り離された連結成分は ``child`` を根とします。拒否された cut では、木構造、値、根は変化しません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | 親との間の辺を削除する頂点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点番号が範囲外の場合。 |
| `ValueError` | ``child`` がすでに表現木の根の場合。 |

**時間計算量** — 償却計算量 O(log n)。

### `RerootingLinkCutTree.same`

[RerootingLinkCutTree のメソッド](#rerootinglinkcuttree-メソッド) · [ソース](../linkcut.py#L2644)

```python
same(u: int, v: int) -> bool
```

``u`` と ``v`` が同じ木に属するかどうかを返します。

表現木の根は維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 最初の頂点または端点の番号。 |
| `v` | `int` | 2 番目の頂点または端点の番号。 |

**戻り値** — ``u`` と ``v`` が連結している場合は ``True``、そうでなければ ``False``。

**時間計算量** — O(log n) の償却時間

### `RerootingLinkCutTree.set`

[RerootingLinkCutTree のメソッド](#rerootinglinkcuttree-メソッド) · [ソース](../linkcut.py#L2666)

```python
set(vertex: int, value: ValueT) -> None
```

``vertex`` に格納された情報を上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |
| `value` | `ValueT` | 頂点または辺の値。 |

**戻り値** — なし。

**時間計算量** — O(log n) の償却時間

### `RerootingLinkCutTree.get`

[RerootingLinkCutTree のメソッド](#rerootinglinkcuttree-メソッド) · [ソース](../linkcut.py#L2684)

```python
get(vertex: int) -> ValueT
```

``vertex`` に保存された情報を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値** — ``vertex`` の現在の値。

**時間計算量** — O(1)

### `RerootingLinkCutTree.tree_value`

[RerootingLinkCutTree のメソッド](#rerootinglinkcuttree-メソッド) · [ソース](../linkcut.py#L2699)

```python
tree_value(vertex: int) -> PathT
```

``vertex`` を根にした木全体の集約値を返します。

表現木の根は ``vertex`` となり、クエリ後も維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値** — ``vertex`` を根とする木全体の集約値。

**時間計算量** — O(log n) の償却時間

### `RerootingLinkCutTree.path_cluster_value`

[RerootingLinkCutTree のメソッド](#rerootinglinkcuttree-メソッド) · [ソース](../linkcut.py#L2717)

```python
path_cluster_value(u: int, v: int) -> PathT
```

``u -> v`` のパスを取り出し、そのクラスタの集約値を返します。

パス上の各頂点について、パス外の枝を ``rake`` で集約し、その値を ``add_vertex`` に渡します。こうして得た値をパス順に ``compress`` で結合するため、結果にはパス外の枝の DP の寄与も含まれます。

表現木の根は ``u`` となり、クエリ後も維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 始点と、新たに表現木の根とする頂点。 |
| `v` | `int` | ``u`` と同じ木に属する必要がある終点。 |

**戻り値** — 経路外に接続するすべての枝の寄与を含むパスクラスタ DP 値。

**時間計算量** — O(log n) の償却時間

### `RerootingLinkCutTree.subtree_value`

[RerootingLinkCutTree のメソッド](#rerootinglinkcuttree-メソッド) · [ソース](../linkcut.py#L2742)

```python
subtree_value(vertex: int, root: int | None = None) -> PathT
```

``vertex`` を根とする部分木の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |
| `root` | `int \| None` | クエリ前に表現木の根とする、同じ木に属する任意の頂点。変更は保持されます。省略時は現在の根を使います。 |

**戻り値** — 指定された部分木の集約値。

**時間計算量** — O(log n) の償却時間

## `RerootingLinkCutTreeWithEdges`

[メソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L2770) · [Library Checker · dynamic_tree_vertex_add_subtree_sum.rerooting_lct](../../../test/library_checker/dynamic_tree_vertex_add_subtree_sum.rerooting_lct.test.py) · [Library Checker · point_set_tree_path_composite_sum](../../../test/library_checker/point_set_tree_path_composite_sum.test.py)

頂点と辺の値を使った全方位木 DP に対応する、動的な森の Link-Cut Tree。

`RerootingLinkCutTree` は頂点に値を持たせます。この補助クラスでは辺の値も扱えるように、登録した辺 1 本につき頂点を 1 つ追加します。無向辺 `u - v` は次のように 2 本の辺で表します。

``u - edge_node - v``

元の頂点の添字は `0 .. n - 1` です。辺ノードの添字は、登録した辺の ID 順に `n` から割り当てます。`build()` の呼び出し後、`vs` には元の頂点 ID が、`es` には対応する辺ノードの ID が入ります。

頂点と辺の両方を同じ集約に含める動的木問題や、基盤の Link-Cut Tree が頂点に対応する値しか扱えない場合に便利です。

``set_vertex()`` で元の各頂点を初期化し、``add_edge()`` で森の初期辺を登録してから ``build()`` を 1 回呼び出します。``set_vertex`` と ``set_edge`` は構築後の更新にも使えます。``get_vertex`` と ``get_edge`` は構築前後のどちらでも使えます。

構築後に頂点数と登録済みの辺スロットを変更することはできません。``cut_edge`` で辺を切り離し、``link_edge`` で同じスロットを異なる連結成分間に再接続します。切断後も辺 ID と値は保持されます。切り離された辺ノードは、元の頂点を対象とする木クエリから除外されます。

部分木やパスに対するクエリには元の頂点 ID を使います。``subtree_value`` は親側から入る辺を除き、``path_cluster_value`` は経路から分岐する部分木の DP 値も含みます。コールバックと代数的要件は ``RerootingLinkCutTree`` と共通です。頂点と辺の値は同じ ``ValueT`` 型です。意味が異なる場合はタグ付きの値を使ってください。

低レベルの ``set`` / ``get`` は ``vs`` / ``es`` の展開済みノード ID を受け取ります。辺スロットの対応を保つため、``lct`` のリンクを直接変更せず、このラッパーの木の構造操作を使ってください。

```python
RerootingLinkCutTreeWithEdges(
    n: int,
    point_identity: PointT,
    add_vertex: Callable[[PointT, ValueT], PathT],
    add_edge: Callable[[PathT], PointT],
    rake: Callable[[PointT, PointT], PointT],
    point_inv: Callable[[PointT], PointT],
    compress: Callable[[PathT, PathT], PathT],
)
```

頂点と辺の登録状態を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 元の頂点数（正の整数）。 |
| `point_identity` | `PointT` | 点の集約値に対する単位元。 |
| `add_vertex` | `Callable[[PointT, ValueT], PathT]` | 集約値に頂点の値を付け加えます。 |
| `add_edge` | `Callable[[PathT], PointT]` | パスの集約値を辺を通した寄与に変換します。 |
| `rake` | `Callable[[PointT, PointT], PointT]` | 軽い部分木の集約値に対する可換群演算。 |
| `point_inv` | `Callable[[PointT], PointT]` | ``rake`` に関する逆演算。 |
| `compress` | `Callable[[PathT, PathT], PathT]` | 経路上の集約値を結合します。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が正でない場合。 |

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `n` | 元の頂点数。 |
| `vs` | 元の頂点番号の一覧。 |
| `es` | 登録済みの辺に対応する辺ノードの番号一覧。 |
| `lct` | ``build()`` 呼び出し後に構築される Link-Cut Tree。 |
| `point_identity` | 点の集約値に対する単位元。 |
| `vertex_info` | 元の各頂点の値のリスト。 |
| `edge_info` | 各辺の値のリスト。 |
| `graph` | 構築時だけ使う、初期状態の森の隣接リスト。 |
| `_add_vertex` | 頂点値を点集約値に結び付けるコールバック。 |
| `_add_edge` | 経路集約値を辺への寄与に変換するコールバック。 |
| `_rake` | 点の集約値を結合するコールバック。 |
| `_point_inv` | 点集約値の逆演算を行うコールバック。 |
| `_compress` | 経路の集約値を結合するコールバック。 |

**使用例**

次の例では、元の頂点の値がすべて `0` で、辺の重みが `5` と `7` のパス `0 - 1 - 2` を構築します。集約値は表現木の全頂点と全辺の値の和です。

```python
from cplib.graph import RerootingLinkCutTreeWithEdges

tree = RerootingLinkCutTreeWithEdges(
    3,
    point_identity=0,
    add_vertex=lambda point, info: point + info,
    add_edge=lambda path: path,
    rake=lambda a, b: a + b,
    point_inv=lambda x: -x,
    compress=lambda a, b: a + b,
)
tree.set_vertex(0, 0)
tree.set_vertex(1, 0)
tree.set_vertex(2, 0)
e0 = tree.add_edge(0, 1, 5)
e1 = tree.add_edge(1, 2, 7)
tree.build()
tree.tree_value(0)  # => 12
tree.set_edge(e0, 10)
tree.tree_value(2)  # => 17
tree.subtree_value(1, root=0)  # => 7
tree.cut_edge(e0)
tree.same(0, 2)  # => False
tree.get_edge(e0)  # => 10
tree.link_edge(e0, 0, 2)
tree.tree_value(1)  # => 17
```

**空間計算量** — 元の頂点数を n、登録済みの辺スロットの数を m として O(n + m)。

### `RerootingLinkCutTreeWithEdges` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_vertex`](#rerootinglinkcuttreewithedgesset_vertex) | 元の頂点の値を初期化するか上書きします。 | 構築前は O(1)、構築後は償却 O(log(n + m))。 |
| [`get_vertex`](#rerootinglinkcuttreewithedgesget_vertex) | 元の頂点の現在の値を返します。 | O(1). |
| [`set_edge`](#rerootinglinkcuttreewithedgesset_edge) | 指定した辺の値を上書きします。切り離した辺も指定できます。 | 構築前は O(1)、構築後は償却 O(log(n + m))。 |
| [`get_edge`](#rerootinglinkcuttreewithedgesget_edge) | 指定した辺の現在の値を返します。切り離した辺も指定できます。 | O(1). |
| [`add_edge`](#rerootinglinkcuttreewithedgesadd_edge) | 構築前に、初期状態の無向辺を 1 本登録します。 | 償却 O(1) 時間。 |
| [`build`](#rerootinglinkcuttreewithedgesbuild) | 登録した森を構築します。呼び出せるのは 1 回だけで、登録時の辺 ID は維持します。 | O((n + m) log(n + m)) の償却時間。O(1) のコールバック関数を想定した場合。 |
| [`set`](#rerootinglinkcuttreewithedgesset) | 構築済み頂点ノードまたは辺ノードの値を上書きします。 | 償却計算量 O(log(n + m))。 |
| [`get`](#rerootinglinkcuttreewithedgesget) | 構築済みの頂点ノードまたは辺ノードの値を返します。 | O(1). |
| [`cut_edge`](#rerootinglinkcuttreewithedgescut_edge) | 有効な辺の両端を切り離し、ID と値を保持します。 | 償却計算量 O(log(n + m))。 |
| [`link_edge`](#rerootinglinkcuttreewithedgeslink_edge) | 切り離した辺スロットを、異なる連結成分間に再リンクします。 | 償却計算量 O(log(n + m))。 |
| [`same`](#rerootinglinkcuttreewithedgessame) | 元の 2 頂点が同じ木に属するかどうかを返します。 | 償却計算量 O(log(n + m))。 |
| [`reroot`](#rerootinglinkcuttreewithedgesreroot) | 元の頂点を表現木の根にします。 | 償却計算量 O(log(n + m))。 |
| [`subtree_value`](#rerootinglinkcuttreewithedgessubtree_value) | 根付き部分木の DP 値を返します。親側から入る辺は含みません。 | 償却計算量 O(log(n + m))。 |
| [`path_cluster_value`](#rerootinglinkcuttreewithedgespath_cluster_value) | 取り出したパスクラスタの DP 値を返します。パスから分岐する枝も含みます。 | 償却計算量 O(log(n + m))。 |
| [`tree_value`](#rerootinglinkcuttreewithedgestree_value) | ``vertex`` を根とした連結成分全体の DP 値を返します。 | 償却計算量 O(log(n + m))。 |

### `RerootingLinkCutTreeWithEdges.set_vertex`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L2915)

```python
set_vertex(vertex: int, value: ValueT) -> None
```

元の頂点の値を初期化するか上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |
| `value` | `ValueT` | 頂点の値。``None`` は未初期化値として予約されています。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 元の頂点番号が範囲外の場合。 |
| `ValueError` | ``value`` が ``None`` の場合。 |

**時間計算量** — 構築前は O(1)、構築後は償却 O(log(n + m))。

### `RerootingLinkCutTreeWithEdges.get_vertex`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L2941)

```python
get_vertex(vertex: int) -> ValueT
```

元の頂点の現在の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 元の頂点番号。 |

**戻り値** — 指定した頂点の現在の値。構築前でも構築後でも取得できます。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点番号が範囲外の場合。 |
| `ValueError` | 頂点が未初期化の場合。 |

**時間計算量** — O(1).

### `RerootingLinkCutTreeWithEdges.set_edge`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L2965)

```python
set_edge(edge_id: int, value: ValueT) -> None
```

指定した辺の値を上書きします。切り離した辺も指定できます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge_id` | `int` | 登録済みの辺 ID。 |
| `value` | `ValueT` | 新しい辺の値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 辺 ID が範囲外の場合。 |

**時間計算量** — 構築前は O(1)、構築後は償却 O(log(n + m))。

### `RerootingLinkCutTreeWithEdges.get_edge`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L2987)

```python
get_edge(edge_id: int) -> ValueT
```

指定した辺の現在の値を返します。切り離した辺も指定できます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge_id` | `int` | 登録済みの辺 ID。 |

**戻り値** — 指定した辺の現在の値。構築前でも構築後でも取得できます。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 辺 ID が範囲外の場合。 |

**時間計算量** — O(1).

### `RerootingLinkCutTreeWithEdges.add_edge`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L3007)

```python
add_edge(u: int, v: int, value: ValueT, edge_id: int = -1) -> int
```

構築前に、初期状態の無向辺を 1 本登録します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 最初の頂点または端点の番号。 |
| `v` | `int` | 2 番目の頂点または端点の番号。 |
| `value` | `ValueT` | 頂点または辺の値。 |
| `edge_id` | `int` | 連番の次の辺 ID。自動で割り当てる場合は ``-1``。 |

**戻り値** — 割り当てられた辺 ID。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの元の頂点番号が範囲外の場合。 |
| `ValueError` | 構築済みの場合、両端点が同じ場合、または ``edge_id`` が連番の次の未使用 ID でない場合。 |

**時間計算量** — 償却 O(1) 時間。

### `RerootingLinkCutTreeWithEdges.build`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L3045)

```python
build(root: int = 0) -> None
```

登録した森を構築します。呼び出せるのは 1 回だけで、登録時の辺 ID は維持します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | その連結成分の根。他の連結成分では元の頂点番号が最小の頂点を根にします。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``root`` が範囲外の場合。 |
| `ValueError` | 構築済みの場合、頂点の値が未設定の場合、または登録グラフに閉路や平行辺がある場合。 |

**時間計算量** — O((n + m) log(n + m)) の償却時間。O(1) のコールバック関数を想定した場合。

### `RerootingLinkCutTreeWithEdges.set`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L3107)

```python
set(vertex: int, value: ValueT) -> None
```

構築済み頂点ノードまたは辺ノードの値を上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 元の頂点または ``es`` に含まれるノードの ID。 |
| `value` | `ValueT` | 頂点または辺の値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``build`` がまだ呼び出されていない場合。 |
| `ValueError` | 元の頂点に ``None`` が設定されている場合。 |
| `IndexError` | 展開後のノード ID が範囲外の場合。 |

**時間計算量** — 償却計算量 O(log(n + m))。

### `RerootingLinkCutTreeWithEdges.get`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L3137)

```python
get(vertex: int) -> ValueT
```

構築済みの頂点ノードまたは辺ノードの値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 元の頂点または ``es`` に含まれるノードの ID。 |

**戻り値** — ノードの現在の値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``build`` がまだ呼び出されていない場合。 |
| `IndexError` | 展開後のノード ID が範囲外の場合。 |

**時間計算量** — O(1).

### `RerootingLinkCutTreeWithEdges.cut_edge`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L3158)

```python
cut_edge(edge_id: int) -> None
```

有効な辺の両端を切り離し、ID と値を保持します。

保存された端点 ``u`` と ``v`` を含む連結成分は、それぞれ ``u`` と ``v`` を根とします。辺ノードは孤立します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge_id` | `int` | 切り離す辺の ID。現在つながっている辺を指定します。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 辺 ID が範囲外の場合。 |
| `ValueError` | 未構築の場合、または辺がすでに切り離されている場合。 |

**時間計算量** — 償却計算量 O(log(n + m))。

### `RerootingLinkCutTreeWithEdges.link_edge`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L3187)

```python
link_edge(edge_id: int, child: int, parent: int) -> None
```

切り離した辺スロットを、異なる連結成分間に再リンクします。

``child`` をその連結成分の根に変更し、辺ノードを介して ``parent`` の下につなぎます。``parent`` 側の連結成分の根は変わりません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge_id` | `int` | 切り離された辺 ID。値は保持されます。 |
| `child` | `int` | 子側にある元の頂点。 |
| `parent` | `int` | 親側にある元の頂点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 辺または頂点の番号が範囲外の場合。 |
| `ValueError` | 未構築の場合、辺がすでに有効な場合、または端点が連結している場合。拒否されたリンクでは森は変わりません。 |

**時間計算量** — 償却計算量 O(log(n + m))。

### `RerootingLinkCutTreeWithEdges.same`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L3223)

```python
same(u: int, v: int) -> bool
```

元の 2 頂点が同じ木に属するかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の元の頂点。 |
| `v` | `int` | 2 つ目の元の頂点。 |

**戻り値** — ``u`` と ``v`` が連結かどうか。表現木の根は変わりません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 構築されていない場合。 |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |

**時間計算量** — 償却計算量 O(log(n + m))。

### `RerootingLinkCutTreeWithEdges.reroot`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L3245)

```python
reroot(vertex: int) -> None
```

元の頂点を表現木の根にします。

表現される動的木の根を変更します。補助スプレイ木の根は内部で管理します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 元の頂点番号で指定する新しい根。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 構築されていない場合。 |
| `IndexError` | 頂点番号が範囲外の場合。 |

**時間計算量** — 償却計算量 O(log(n + m))。

### `RerootingLinkCutTreeWithEdges.subtree_value`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L3268)

```python
subtree_value(vertex: int, root: int | None = None) -> PathT
```

根付き部分木の DP 値を返します。親側から入る辺は含みません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | クエリ対象の部分木の根である元の頂点。 |
| `root` | `int \| None` | 同じ連結成分内の任意の元頂点。表現木の根をそこに変更し、その状態を保持します。省略時は現在の根を使います。 |

**戻り値** — 部分木の頂点と内部辺を含む DP 値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点番号が範囲外の場合。 |
| `ValueError` | 未構築の場合、または ``root`` が別の連結成分に属する場合。 |

**時間計算量** — 償却計算量 O(log(n + m))。

### `RerootingLinkCutTreeWithEdges.path_cluster_value`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L3295)

```python
path_cluster_value(u: int, v: int) -> PathT
```

取り出したパスクラスタの DP 値を返します。パスから分岐する枝も含みます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 元のグラフでの始点。この頂点が表現木の新しい根になります。 |
| `v` | `int` | 同じ連結成分に属する元の終点。 |

**戻り値**

経路上と経路外の枝にある頂点・辺の値を含むパスクラスタ DP 値です。表現木の根は ``u`` のままです。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点番号が範囲外の場合。 |
| `ValueError` | 未構築の場合、または端点が非連結の場合。 |

**時間計算量** — 償却計算量 O(log(n + m))。

### `RerootingLinkCutTreeWithEdges.tree_value`

[RerootingLinkCutTreeWithEdges のメソッド](#rerootinglinkcuttreewithedges-メソッド) · [ソース](../linkcut.py#L3320)

```python
tree_value(vertex: int) -> PathT
```

``vertex`` を根とした連結成分全体の DP 値を返します。

表現木の根は ``vertex`` となり、クエリ後も維持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 展開後のノード ID。通常は元の頂点を指定します。辺を根として扱うには、``es`` に含まれる対応する辺ノードを指定します。 |

**戻り値** — 頂点と辺の値を含む連結成分の DP 値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``build`` がまだ呼び出されていない場合。 |
| `IndexError` | 展開後のノード ID が範囲外の場合。 |

**時間計算量** — 償却計算量 O(log(n + m))。
