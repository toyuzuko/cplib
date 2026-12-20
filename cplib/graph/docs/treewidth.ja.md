<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.treewidth

[English](treewidth.md)

[パッケージガイド](../README.ja.md) · [ソース](../treewidth.py)

[`TreeDecomposition`](#treedecomposition) · [`tree_decomposition`](#tree_decomposition)

## `TreeDecomposition`

[メソッド](#treedecomposition-メソッド) · [ソース](../treewidth.py#L11)

消去順に頂点ごとに 1 個のバッグを持つ木分解です。

バッグ i の先頭は手順 i で消去する頂点です。残りは親との共通部分で、消去順に並んでいます。親の番号は子より大きく、最後のバッグが根で親は -1 です。別の連結成分は共通部分を空にして根につなぎます。

```python
TreeDecomposition(bags: tuple[tuple[int, ...], ...], parent: tuple[int, ...])
```

**空間計算量** — 頂点数 n、幅 w に対して O(n (w+1))。

### `TreeDecomposition` メソッド

| メンバー | 概要 |
| --- | --- |
| [`order`](#treedecompositionorder) | 消去順に頂点を返します。 |
| [`width`](#treedecompositionwidth) | 最大のバッグの大きさから 1 を引いた値を返します。空グラフでは -1 です。 |

### `TreeDecomposition.order`

[TreeDecomposition のメソッド](#treedecomposition-メソッド) · [ソース](../treewidth.py#L45)

```python
order: tuple[int, ...]
```

消去順に頂点を返します。

### `TreeDecomposition.width`

[TreeDecomposition のメソッド](#treedecomposition-メソッド) · [ソース](../treewidth.py#L50)

```python
width: int
```

最大のバッグの大きさから 1 を引いた値を返します。空グラフでは -1 です。

## `tree_decomposition`

[ソース](../treewidth.py#L66)

残る隣接頂点間に辺を補いながら木分解を構築します。

頂点数と無向辺列を graph.n と graph.edges のように渡します。多重辺と自己ループは結果に影響しません。消去順を順列で指定できます。省略時は現在の次数が最小の頂点を選び、同じ次数なら頂点番号が小さい方を優先します。幅が max_width を超えた場合は頂点番号順も試します。None は試した消去順で上限を超えたことを表します。幅の最小性は保証しません。

```python
tree_decomposition(
    n: int,
    edges: Iterable[tuple[int, int]],
    *,
    order: Iterable[int] | None = None,
    max_width: int | None = None,
) -> TreeDecomposition | None
```

**時間計算量**

辺数 m、試した消去順での消去時の最大次数 w に対して期待 O(n+m+n (w+1) (w+log(n+1)))。

**空間計算量** — O(n+m+n w).

**使用例**

```python
from cplib.graph import tree_decomposition

t = tree_decomposition(4, [(0, 1), (1, 2), (2, 3), (3, 0)])
t.width, t.bags[0], t.parent  # => (2, (0, 1, 3), (1, 2, 3, -1))
```
