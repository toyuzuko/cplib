<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization.monge

[English](monge.md)

[パッケージガイド](../README.ja.md) · [ソース](../monge.py)

[`smawk`](#smawk) · [`min_plus_convolution_convex`](#min_plus_convolution_convex)

## `smawk`

[ソース](../monge.py#L8)

関数で与えられる行列の各行について、最小値を取る最も左の列を返します。

どの部分行列でも、各行の最小値を取る最も左の列の添字が、上の行から順に非減少である必要があります（全単調性）。モンジュ行列はこの条件を満たします。value に渡す 2 つの添字はどちらも 0 始まりです。

```python
smawk(rows: int, columns: int, value: Callable[[int, int], Comparable]) -> list[int]
```

**時間計算量** — 評価と比較は O(rows + columns) 回。

**空間計算量** — O(rows + columns).

**使用例**

```python
from cplib.optimization import smawk

smawk(4, 3, lambda i, j: (i - j)**2)  # => [0, 1, 2, 2]
```

## `min_plus_convolution_convex`

[ソース](../monge.py#L60)

有効な添字 j について c[k] = min(a[j] + b[k-j]) を計算します。b は凸な数列とします。

1 番目の列は任意です。2 番目の列は隣り合う項の差が非減少である必要があります。どちらかが空なら、結果も空になります。

```python
min_plus_convolution_convex(a: Sequence[int], b: Sequence[int]) -> list[int]
```

**時間計算量** — O(len(a) + len(b)) の整数演算。

**空間計算量** — O(len(a) + len(b)).

**使用例**

```python
from cplib.optimization import min_plus_convolution_convex

min_plus_convolution_convex([3, 0, 4], [1, 0, 1])  # => [4, 1, 0, 1, 5]
```
