<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.sequence.grid

[English](grid.md)

[パッケージガイド](../README.ja.md) · [ソース](../grid.py)

[`grid_square_area`](#grid_square_area) · [`count_squares_in_grid`](#count_squares_in_grid) · [`grid_rectangle_area`](#grid_rectangle_area) · [`count_rectangles_in_grid`](#count_rectangles_in_grid)

## `grid_square_area`

[ソース](../grid.py#L8) · [AOJ · DPL_3_A](../../../test/aoj/DPL_3_A.test.py)

すべてのマスが指定した値である最大の正方形領域の面積を返します。

```python
grid_square_area(grid: Sequence[Sequence[int]], available_value: int = 0) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `grid` | `Sequence[Sequence[int]]` | 長方形のグリッド。 |
| `available_value` | `int` | 使用可能とみなすマスの値。 |

**戻り値** — 最大の正方形の面積。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``grid`` が長方形でない場合。 |

**時間計算量** — グリッドの高さを ``h``、幅を ``w`` として O(hw)。

**空間計算量** — O(w)

**使用例**

```python
from cplib.sequence import grid_square_area

grid_square_area([[0, 0, 1], [0, 0, 0]])  # => 4
```

## `count_squares_in_grid`

[ソース](../grid.py#L51)

すべてのマスが指定した値である正方形領域の個数を求めます。

```python
count_squares_in_grid(grid: Sequence[Sequence[int]], available_value: int = 0) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `grid` | `Sequence[Sequence[int]]` | 長方形のグリッド。 |
| `available_value` | `int` | 使用可能とみなすマスの値。 |

**戻り値** — 正方形領域の個数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``grid`` が長方形でない場合。 |

**時間計算量** — グリッドの高さを ``h``、幅を ``w`` として O(hw)。

**空間計算量** — O(w)

**使用例**

```python
from cplib.sequence import count_squares_in_grid

count_squares_in_grid([[0, 0], [0, 0]])  # Four unit squares and one 2x2 square  => 5
```

## `grid_rectangle_area`

[ソース](../grid.py#L93) · [AOJ · DPL_3_B](../../../test/aoj/DPL_3_B.test.py)

すべてのマスが指定した値である最大の長方形領域の面積を返します。

```python
grid_rectangle_area(grid: Sequence[Sequence[int]], available_value: int = 0) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `grid` | `Sequence[Sequence[int]]` | 長方形のグリッド。 |
| `available_value` | `int` | 使用可能とみなすマスの値。 |

**戻り値** — 最大の長方形の面積。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``grid`` が長方形でない場合。 |

**時間計算量** — グリッドの高さを ``h``、幅を ``w`` として O(hw)。

**空間計算量** — O(w)

**使用例**

```python
from cplib.sequence import grid_rectangle_area

grid_rectangle_area([[1, 1, 1], [1, 1, 0]], available_value=1)  # => 4
```

## `count_rectangles_in_grid`

[ソース](../grid.py#L136)

すべてのマスが指定した値である長方形領域の個数を求めます。

```python
count_rectangles_in_grid(grid: Sequence[Sequence[int]], available_value: int = 0) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `grid` | `Sequence[Sequence[int]]` | 長方形のグリッド。 |
| `available_value` | `int` | 使用可能とみなすマスの値。 |

**戻り値** — 長方形領域の個数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``grid`` が長方形でない場合。 |

**時間計算量** — グリッドの高さを ``h``、幅を ``w`` として O(hw)。

**空間計算量** — O(w)

**使用例**

```python
from cplib.sequence import count_rectangles_in_grid

count_rectangles_in_grid([[0, 0], [0, 1]])  # => 5
```
