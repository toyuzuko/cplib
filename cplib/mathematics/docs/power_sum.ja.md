<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.power_sum

[English](power_sum.md)

[パッケージガイド](../README.ja.md) · [ソース](../power_sum.py)

[`sum_polynomial_powers`](#sum_polynomial_powers) · [`sum_shifted_binomials`](#sum_shifted_binomials) · [`order_statistic_terms`](#order_statistic_terms) · [`sum_order_statistics`](#sum_order_statistics)

## `sum_polynomial_powers`

[ソース](../power_sum.py#L9)

各組 (c, e) について bases[j] ** e[j] の総積に c を掛けて足し合わせます。

係数は次数の昇順に並べ、現在の FPS の法を使います。指数は非負とします。結果から末尾の 0 を除き、precision を指定するとその次数以上を切り捨てます。零多項式は [] で、空積は 1 です。

隣り合う指数ベクトルの差が小さくなるように項を並べます。各区間では指数の成分ごとの最小値に対応する共通因子をくくり出してから和を展開します。定数項が 0 の底でも多項式の除算は不要です。

```python
sum_polynomial_powers(
    bases: Sequence[Sequence[int]],
    terms: Iterable[tuple[int, Sequence[int]]],
    *,
    precision: int | None = None,
) -> list[int]
```

**使用例**

```python
from cplib.mathematics import sum_polynomial_powers

sum_polynomial_powers([[0, 1], [1, 1]], [(3, [1, 2]), (2, [2, 0])])  # => [0, 3, 8, 3]
```

**時間計算量**

項数 n に対して底の個数、次数、隣接する指数の差が定数で、最初の指数が O(n)、乗算の計算量 M が準線形なら O(M(n) log(n+2)) です。指数が大きく変化すると途中の多項式の次数が増えることがあります。

**空間計算量** — 同じ仮定の下で、保存したべき乗を含めて O(n log(n+2)) です。

## `sum_shifted_binomials`

[ソース](../power_sum.py#L129)

各組 (c, p, q) に対する c x**p (1+x)**q の和から末尾の 0 を除いて返します。

現在の FPS の法を使います。precision を指定するとその次数未満の項だけを残します。項の順序の影響は sum_polynomial_powers を参照してください。

```python
sum_shifted_binomials(
    terms: Iterable[tuple[int, int, int]],
    *,
    precision: int | None = None,
) -> list[int]
```

**使用例**

```python
from cplib.mathematics import sum_shifted_binomials

sum_shifted_binomials([(3, 1, 2), (2, 2, 0)])  # => [0, 3, 8, 3]
```

**時間計算量**

項数 n に対して指数が O(n)、隣接差分が定数で抑えられ、乗算の計算量 M が準線形なら O(M(n) log(n+2)) です。

**空間計算量** — 同じ仮定の下で O(n log(n+2)) です。

## `order_statistic_terms`

[ソース](../power_sum.py#L152)

候補を昇順に走査し、得点と順位分布の因子ごとの出現回数を求めます。

各行に k = choices 個の選択肢があり、1 個ずつ選びます。各候補について、その得点（既定では値そのもの）と k+1 個の個数を返します。添字 j の個数は、その候補に先行する選択肢がちょうど j 個ある他の行数です。行内の並びは任意で、同値の要素も別の選択肢です。各行を昇順に並べた後、同値は列番号、行番号の順に処理します。隣り合う個数ベクトルの L1 距離は最大 2 です。

```python
order_statistic_terms(
    rows: Iterable[Iterable[int]],
    choices: int = 2,
    *,
    score: Callable[[int], int] | None = None,
) -> Iterator[tuple[int, tuple[int, ...]]]
```

**使用例**

```python
from cplib.mathematics import order_statistic_terms

list(order_statistic_terms([(1, 4), (2, 3)]))  # => [(1, (1, 0, 0)), (2, (0, 1, 0)), (3, (0, 1, 0)), (4, (0, 0, 1))]
```

**時間計算量** — n 行で得点の計算が定数時間なら O(n k log(n k + 1) + n k²)。

**空間計算量** — 出力を除き O(n k + k)。

## `sum_order_statistics`

[ソース](../power_sum.py#L193)

各行から独立に 1 要素ずつ選ぶ全通りについて、昇順に並べた各順位の得点和を求めます。

現在の FPS の法を使い、末尾の 0 も含めて行数と同じ長さの答えを返します。得点は関数または多項式の昇べき順の係数列で指定します。k 択での既定の順位分布の因子は 0 <= j <= k に対して (k-j) + j x です。独自の因子は 1 次以下の多項式とし、order_statistic_terms と同じ順序で並べます。各候補の寄与は、得点に他の行の因子の積を掛けたものです。

```python
sum_order_statistics(
    rows: Iterable[Iterable[int]],
    choices: int = 2,
    *,
    score: Callable[[int], int] | Sequence[int] = (0, 1),
    factors: Sequence[Sequence[int]] | None = None,
) -> list[int]
```

**使用例**

```python
from cplib.mathematics import sum_order_statistics

sum_order_statistics([(1, 4), (2, 3)])  # => [7, 13]
sum_order_statistics([(3, 1, 1)], 3, score=lambda x: x*x)  # => [11]
```

**時間計算量**

n 行で選択肢数が定数、得点の計算が定数時間、多項式積の計算量 M が準線形なら O(M(n) log(n+2))。

**空間計算量** — 同じ仮定の下で O(n log(n+2)) です。
