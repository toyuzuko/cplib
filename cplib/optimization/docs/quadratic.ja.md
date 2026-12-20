<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization.quadratic

[English](quadratic.md)

[パッケージガイド](../README.ja.md) · [ソース](../quadratic.py)

[`BinaryQuadraticReduction`](#binaryquadraticreduction) · [`reduce_binary_quadratic`](#reduce_binary_quadratic)

## `BinaryQuadraticReduction`

[メソッド](#binaryquadraticreduction-メソッド) · [ソース](../quadratic.py#L9)

変数消去後の目的関数と、元の変数の値を復元するための情報。

元の最小値は constant と残った変数での最小値の和です。一次項と二次項では variables の添字を使います。

```python
BinaryQuadraticReduction(
    constant: int,
    variables: list[int],
    linear: list[int],
    quadratic: list[tuple[int, int, int]],
    _steps: list[tuple[int, int, int, int, int, int]],
)
```

**空間計算量** — 変数数 n、二次項数 m に対して O(n+m)。

### `BinaryQuadraticReduction` メソッド

| メンバー | 概要 |
| --- | --- |
| [`restore`](#binaryquadraticreductionrestore) | 残った変数の値を固定して、全体の最適な割り当てを O(n) 時間で復元します。 |

### `BinaryQuadraticReduction.restore`

[BinaryQuadraticReduction のメソッド](#binaryquadraticreduction-メソッド) · [ソース](../quadratic.py#L25)

```python
restore(assignment: Sequence[int]) -> list[int]
```

残った変数の値を固定して、全体の最適な割り当てを O(n) 時間で復元します。

## `reduce_binary_quadratic`

[ソース](../quadratic.py#L40)

二値変数の二次費用で、隣接する変数が 2 個以下の変数を最小化して消去します。

各組 (i,j,w) は w*x[i]*x[j] を加えます。重複する組をまとめ、対角項を一次項として扱います。森や閉路では消去だけで解けます。変数が残る場合は、縮小された問題を解いてから restore を呼びます。

```python
reduce_binary_quadratic(
    linear: Sequence[int],
    quadratic: Iterable[tuple[int, int, int]],
) -> BinaryQuadraticReduction
```

**時間計算量** — 変数数 n、二次項数 m に対して期待 O(n+m)。

**空間計算量** — O(n+m).

**使用例**

```python
from cplib.optimization import reduce_binary_quadratic

r = reduce_binary_quadratic([-2, -2, -2], [(0, 1, 2), (1, 2, 2), (2, 0, 2)])
r.constant, r.variables  # => (-2, [])
sum(r.restore([])) in (1, 2)  # => True
```
