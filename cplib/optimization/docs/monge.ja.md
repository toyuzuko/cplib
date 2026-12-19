<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization.monge

[English](monge.md)

[パッケージガイド](../README.ja.md) · [ソース](../monge.py)

[`smawk`](#smawk) · [`min_plus_convolution_convex`](#min_plus_convolution_convex) · [`min_plus_convolution_convex_convex`](#min_plus_convolution_convex_convex) · [`aliens_minimize`](#aliens_minimize) · [`monotone_minima`](#monotone_minima)

## `smawk`

[ソース](../monge.py#L9)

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

[ソース](../monge.py#L61)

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

## `min_plus_convolution_convex_convex`

[ソース](../monge.py#L108) · [Library Checker · min_plus_convolution_convex_convex](../../../test/library_checker/min_plus_convolution_convex_convex.test.py)

離散凸な 2 列の min-plus 畳み込みを計算します。

```python
min_plus_convolution_convex_convex(
    a: Sequence[ConvexValueT],
    b: Sequence[ConvexValueT],
) -> list[ConvexValueT]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `Sequence[ConvexValueT]` | 隣接差分が非減少の列。 |
| `b` | `Sequence[ConvexValueT]` | 隣接差分が非減少の列。 |

**戻り値**

有効な添字に対する ``c[k] = min(a[i] + b[j] for i + j == k)``。一方が空なら空リストを返します。負数や同じ傾きに対応し、両方の列に凸性が必要です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの列が凸でない場合。もう一方が空でも検査します。 |

**注意点**

昇順の隣接差分をマージします。小さい順に ``k`` 個取ると、各列の先頭から差分を取る制約を満たし、添字 ``k`` の最小費用が得られます。加減算と平行移動で変わらない順序が必要です。差分の比較で丸め誤差を避けるには整数や分数を使います。

**使用例**

```python
from cplib.optimization import min_plus_convolution_convex_convex

min_plus_convolution_convex_convex([3, 1, 2], [0, 0, 4])  # => [3, 1, 1, 2, 6]
min_plus_convolution_convex_convex([], [5])  # => []
from fractions import Fraction
min_plus_convolution_convex_convex([Fraction(0), Fraction(1, 2)], [Fraction(1, 3)])  # => [Fraction(1, 3), Fraction(5, 6)]
```

**時間計算量** — O(n + m) 回の算術演算と比較。

**空間計算量** — 結果に O(n + m)、補助変数に O(1)。

## `aliens_minimize`

[ソース](../monge.py#L172)

ペナルティ付きの最適化から選択数を指定した最小値を求めます（Alien Trick）。

ちょうど k 個選ぶときの最小費用を ``f(k)`` とします。実現可能な個数が連続した区間をなし、``f`` が整数値で隣接差分が非減少となる離散凸関数であることが必要です。コールバックだけからは検査できないため、呼び出し側で確認してください。

```python
aliens_minimize(
    target_count: int,
    penalty_low: int,
    penalty_high: int,
    solve: Callable[[int], tuple[int, int]],
) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `target_count` | `int` | 実現可能な目標個数（非負）。 |
| `penalty_low` | `int` | 整数ペナルティの下限（下限を含む）。 |
| `penalty_high` | `int` | 整数ペナルティの上限（上限を含む）。 |
| `solve` | `Callable[[int], tuple[int, int]]` | ペナルティ p に対して ``(min_k(f(k) + p*k), k)`` を返す関数。最小値を達成する k はどれでも構いません。penalty_low での個数は target_count 以上、penalty_high での個数は target_count 以下である必要があります。 |

**戻り値** — 最小費用 ``f(target_count)``。選択内容は復元しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 目標個数が負、区間が逆順、または両端の個数が目標を挟まない場合。 |

**注意点**

同点時の規則は任意です。どの問い合わせでも目標個数が返らない場合は、個数が目標をまたぐ隣接ペナルティでの下界 ``h(p) - p*target_count`` の大きい方が正解です。

**時間計算量**

整数のビット長の影響を除き、O(1 + log(penalty_high - penalty_low + 1)) 回のコールバック評価と算術演算。

**空間計算量** — コールバックを除いて O(1)。

**使用例**

```python
from cplib.optimization import aliens_minimize

def penalized(p):
    return min((4 - 2*k + p*k, k) for k in range(5))
aliens_minimize(2, -10, 10, penalized)  # => 0
```

## `monotone_minima`

[ソース](../monge.py#L249) · [Library Checker · min_plus_convolution_convex_arbitrary.monotone](../../../test/library_checker/min_plus_convolution_convex_arbitrary.monotone.test.py)

単調行列の各行で最小値をとる最も左の列を求めます。

各行で最小値をとる最も左の列番号が行番号について非減少であることが必要です。この条件は検査しません。長方形の Monge 行列は条件を満たします。全単調性は不要です。値は ``<`` で一貫して比較できればよく、同値なら小さい列番号を優先します。

長方形の全要素を定義し、``value`` は評価順によらず同じ値を返してください。分割統治の順に行を評価するため、先行する行の答えに依存するオンライン Monge DP には使えません。三角形や階段状の領域を扱うには、無効な要素を埋めた後の行列全体が条件を満たす必要があります。

```python
monotone_minima(n_rows: int, n_cols: int, value: Callable[[int, int], Comparable]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n_rows` | `int` | 行数。添字は 0 始まりです。 |
| `n_cols` | `int` | 列数。添字は 0 始まりです。 |
| `value` | `Callable[[int, int], Comparable]` | 行と列を受け取り、その要素を返す関数。 |

**戻り値**

各行で最小値をとる最も左の列番号のリスト。行数が 0 なら ``value`` を呼ばずに空リストを返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの次元が負、または行数が正で列数が 0 の場合。 |

**時間計算量**

コールバックと比較が各 O(1) のとき、評価と比較は O(n_rows + n_cols * log(n_rows + 1)) 回。

**空間計算量** — 結果に O(n_rows)、補助領域に O(log(n_rows + 1))。

**使用例**

```python
from cplib.optimization import monotone_minima

monotone_minima(4, 5, lambda i, j: (i - j) ** 2)  # => [0, 1, 2, 3]
monotone_minima(3, 4, lambda i, j: 0)  # => [0, 0, 0]
monotone_minima(0, 0, lambda i, j: 0)  # => []
```
