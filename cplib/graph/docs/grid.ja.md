<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.grid

[English](grid.md)

[パッケージガイド](../README.ja.md) · [ソース](../grid.py)

[`GridComponentsResult`](#gridcomponentsresult) · [`grid_index`](#grid_index) · [`grid_position`](#grid_position) · [`grid_neighbors4`](#grid_neighbors4) · [`grid_neighbors8`](#grid_neighbors8) · [`grid_bfs`](#grid_bfs) · [`grid_connected_components`](#grid_connected_components)

## `GridComponentsResult`

[ソース](../grid.py#L25)

グリッド内の通行可能セルの連結成分。

```python
GridComponentsResult(n: int, group: list[list[int]], size: list[int])
```

| 属性 | 説明 |
| --- | --- |
| `n` | 連結成分数。 |
| `group` | ``group[r][c]`` はセル ``(r, c)`` の連結成分 ID です。通行不能なセルでは ``-1`` です。 |
| `size` | ``size[i]`` は連結成分 ``i`` に含まれるセルの数を示します。 |

**空間計算量** — グリッドの高さを ``h``、幅を ``w`` として O(hw)。

**使用例**

```python
from cplib.graph import grid_connected_components

result = grid_connected_components([[1, 0], [0, 1]], lambda value: value == 1, diagonal=True)
(result.n, result.size)  # => (1, [2])
```

## `grid_index`

[ソース](../grid.py#L49)

グリッドの座標を一次元の添字に変換します。

```python
grid_index(row: int, col: int, width: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `row` | `int` | 行の添字。 |
| `col` | `int` | 列の添字。 |
| `width` | `int` | 列数。 |

**戻り値** — 一次元の添字 ``row * width + col``。

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import grid_index

grid_index(2, 1, 4)  # => 9
```

## `grid_position`

[ソース](../grid.py#L71)

一次元の添字をグリッドの座標に変換します。

```python
grid_position(index: int, width: int) -> tuple[int, int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `index` | `int` | 一次元の添字。 |
| `width` | `int` | 列数。 |

**戻り値** — ``(row, col)`` の組。

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import grid_position

grid_position(9, 4)  # => (2, 1)
```

## `grid_neighbors4`

[ソース](../grid.py#L92)

グリッド内の 4 近傍セルを列挙します。

```python
grid_neighbors4(row: int, col: int, height: int, width: int) -> Iterator[tuple[int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `row` | `int` | 中心セルの行番号。 |
| `col` | `int` | 中心セルの列番号。 |
| `height` | `int` | 行数。 |
| `width` | `int` | 列数。 |

**戻り値** — 隣接する座標を列挙するイテレータ。

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import grid_neighbors4

list(grid_neighbors4(0, 0, 2, 2))  # => [(0, 1), (1, 0)]
```

## `grid_neighbors8`

[ソース](../grid.py#L119)

グリッド内の 8 近傍セルを列挙します。

```python
grid_neighbors8(row: int, col: int, height: int, width: int) -> Iterator[tuple[int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `row` | `int` | 中心セルの行番号。 |
| `col` | `int` | 中心セルの列番号。 |
| `height` | `int` | 行数。 |
| `width` | `int` | 列数。 |

**戻り値** — 隣接する座標を列挙するイテレータ。

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import grid_neighbors8

list(grid_neighbors8(0, 0, 2, 2))  # => [(0, 1), (1, 0), (1, 1)]
```

## `grid_bfs`

[ソース](../grid.py#L146)

暗黙に表現したグリッドグラフで、辺に重みがない場合の最短距離を返します。

```python
grid_bfs(
    grid: Sequence[Sequence[CellT]],
    starts: Iterable[tuple[int, int]],
    passable: Callable[[CellT], bool] | None = None,
    *,
    diagonal: bool = False,
) -> list[list[int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `grid` | `Sequence[Sequence[CellT]]` | 長方形のグリッド。 |
| `starts` | `Iterable[tuple[int, int]]` | 多始点 BFS の始点となるセル。 |
| `passable` | `Callable[[CellT], bool] \| None` | セルへの移動が可能かどうかを判定する述語。省略した場合、すべてのセルは通行可能とみなされます。 |
| `diagonal` | `bool` | ``True`` なら 8 近傍、そうでなければ 4 近傍を使います。 |

**戻り値** — 各セルへの最短距離を並べたグリッド。到達できないセルと通行できないセルの値は ``-1``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``grid`` が長方形でない場合、開始点がグリッドの外にある場合、または開始点が通行不可能な場合。 |

**時間計算量** — グリッドの高さを ``h``、幅を ``w`` として O(hw)。

**空間計算量** — O(hw)

**使用例**

```python
from cplib.graph import grid_bfs

grid_bfs([[".", "."], ["#", "."]], [(0, 0)], lambda cell: cell == ".")  # => [[0, 1], [-1, 2]]
```

## `grid_connected_components`

[ソース](../grid.py#L200)

暗黙のグリッドグラフにおける通行可能セルの連結成分を求めます。

```python
grid_connected_components(
    grid: Sequence[Sequence[CellT]],
    passable: Callable[[CellT], bool] | None = None,
    *,
    diagonal: bool = False,
) -> GridComponentsResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `grid` | `Sequence[Sequence[CellT]]` | 長方形のグリッド。 |
| `passable` | `Callable[[CellT], bool] \| None` | セルへの移動が可能かどうかを判定する述語。省略した場合、すべてのセルは通行可能とみなされます。 |
| `diagonal` | `bool` | ``True`` なら 8 近傍、そうでなければ 4 近傍を使います。 |

**戻り値** — 連結成分 ID と各成分のサイズ。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``grid`` が長方形でない場合。 |

**時間計算量** — グリッドの高さを ``h``、幅を ``w`` として O(hw)。

**空間計算量** — O(hw)

**使用例**

```python
from cplib.graph import grid_connected_components

result = grid_connected_components([[".", "#"], [".", "."]], lambda cell: cell == ".")
(result.n, result.size, result.group)  # => (1, [3], [[0, -1], [0, 0]])
```
