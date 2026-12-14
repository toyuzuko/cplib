<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.algorithm.search

[English](search.md)

[パッケージガイド](../README.ja.md) · [ソース](../search.py)

[`solve_n_queens`](#solve_n_queens) · [`sliding_puzzle_distance`](#sliding_puzzle_distance)

## `solve_n_queens`

[ソース](../search.py#L6) · [AOJ · ALDS1_13_A](../../../test/aoj/ALDS1_13_A.test.py)

固定されたクイーンの位置を保ったまま、N クイーン問題の解を 1 つ返します。

```python
solve_n_queens(n: int, fixed: Sequence[tuple[int, int]] = ()) -> tuple[int, ...] | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 盤面のサイズ。 |
| `fixed` | `Sequence[tuple[int, int]]` | 事前に配置されたクイーンを ``(row, column)`` の形式で指定します。 |

**戻り値**

各行 row にクイーンを置く列を ``cols[row]`` で表すタプル ``cols``。配置できない場合は ``None``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が負の値か、固定されたクイーンが盤面の外にある場合。 |

**時間計算量** — 最悪時は ``n`` に対して指数時間です。

**空間計算量** — O(n)

**使用例**

```python
from cplib.algorithm import solve_n_queens

solve_n_queens(4, fixed=[(0, 1)])  # => (1, 3, 0, 2)
solve_n_queens(3) is None  # => True
```

## `sliding_puzzle_distance`

[ソース](../search.py#L90) · [AOJ · ALDS1_13_B](../../../test/aoj/ALDS1_13_B.test.py) · [AOJ · ALDS1_13_C](../../../test/aoj/ALDS1_13_C.test.py)

長方形のスライドパズルを解くのに必要な最小手数を返します。

空白タイルは ``0`` で表現する必要があります。実装ではマンハッタン距離を探索ヒューリスティックとして採用した IDA* アルゴリズムを使用しているため、8 パズルや 15 パズルといった小規模なスライドパズルに適しています。

```python
sliding_puzzle_distance(
    board: Sequence[int],
    height: int,
    width: int,
    target: Sequence[int] | None = None,
    max_distance: int | None = None,
) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `board` | `Sequence[int]` | 行優先順での初期盤面配置。 |
| `height` | `int` | 正の行数。 |
| `width` | `int` | 列数（正の整数）。 |
| `target` | `Sequence[int] \| None` | 行優先の順序でターゲット盤面を指定します。省略した場合、ターゲットは ``1, 2, ..., height * width - 1, 0`` となります。 |
| `max_distance` | `int \| None` | 解として認める手数の上限（0 以上、省略可）。 |

**戻り値**

最小手数。``max_distance`` 手以内に解けない場合は ``-1``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 盤面の寸法やタイルセットが無効な場合、または ``max_distance`` が負の場合。 |

**時間計算量** — 最悪時は解の手数に対して指数時間です。

**空間計算量**

O((height * width)^2 + answer)、距離表と再帰スタックを含む。

**使用例**

```python
from cplib.algorithm import sliding_puzzle_distance

sliding_puzzle_distance([1, 2, 3, 0, 4, 5], height=2, width=3)  # => 2
```
