<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.combinatorics

[English](combinatorics.md)

[パッケージガイド](../README.ja.md) · [ソース](../combinatorics.py)

[`enumerate_partition_number`](#enumerate_partition_number) · [`enumerate_stirling_number_first`](#enumerate_stirling_number_first) · [`enumerate_stirling_number_second`](#enumerate_stirling_number_second) · [`enumerate_bell_number`](#enumerate_bell_number) · [`enumerate_bernoulli_number`](#enumerate_bernoulli_number) · [`count_four_sum`](#count_four_sum) · [`count_subset_sums_with_size_in_range`](#count_subset_sums_with_size_in_range) · [`TwelvefoldWay`](#twelvefoldway) · [`enumerate_montmort_number`](#enumerate_montmort_number) · [`count_all_subset_sums`](#count_all_subset_sums) · [`necklace_count`](#necklace_count) · [`bracelet_count`](#bracelet_count) · [`enumerate_cycle_types`](#enumerate_cycle_types) · [`cycle_index`](#cycle_index) · [`restricted_partition`](#restricted_partition)

## `enumerate_partition_number`

[ソース](../combinatorics.py#L38) · [Library Checker · partition_function](../../../test/library_checker/partition_function.test.py)

五角数定理を使って 0 から n までの分割数を計算します。

```python
enumerate_partition_number(n: int) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 分割数を計算する最大の添字。 |

**戻り値** — [p(0), ..., p(n)] の各項を FormalPowerSeriesMod.get_mod() を法として求めた値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**注意点**

FormalPowerSeriesMod に設定された素数法上で、オイラーの五角数定理と形式的冪級数を使います。法が十分な長さの NTT をサポートしない場合は五角数の漸化式を使います。

**使用例**

```python
from cplib.mathematics import enumerate_partition_number

enumerate_partition_number(5)  # => [1, 1, 2, 3, 5, 7]
```

p(0) = 1 p(1) = 1 (1) p(2) = 2 (1+1, 2) p(3) = 3 (1+1+1, 1+2, 3) p(4) = 5 (1+1+1+1, 1+1+2, 1+3, 2+2, 4) p(5) = 7 (1+1+1+1+1, 1+1+1+2, 1+1+3, 1+2+2, 1+4, 2+3, 5)

**時間計算量** — 十分な NTT の対応長があれば O(n log n)、それ以外は O(n sqrt(n))。

**空間計算量** — ``O(n)``

**計算量の記号** — ``n`` は列挙する最大の添字です。

## `enumerate_stirling_number_first`

[ソース](../combinatorics.py#L101) · [Library Checker · stirling_number_of_the_first_kind](../../../test/library_checker/stirling_number_of_the_first_kind.test.py) · [Library Checker · stirling_number_of_the_first_kind_fixed_k](../../../test/library_checker/stirling_number_of_the_first_kind_fixed_k.test.py)

第一種スターリング数を列挙します。

符号付き第一種スターリング数 s(n,k) を計算します。これは、n 個の要素からなる置換のうち巡回がちょうど k 個のものの個数に (-1)^(n-k) を掛けた値です。

```python
enumerate_stirling_number_first(n: int, fixed_k: int | None) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 非負の最大添字。 |
| `fixed_k` | `int \| None` | None の場合は 0 から n までのすべての k について s(n,k) を計算します。指定時は 0 から n までのすべての i について s(i,fixed_k) を計算します。 |

**戻り値**

list[int] 型のリスト。各要素は FormalPowerSeriesMod._mod を法とする第一種スターリング数です。
- fixed_k が None の場合：[s(n,0), s(n,1), ..., s(n,n)]。
- fixed_k が指定された場合：[s(0,fixed_k), s(1,fixed_k), ..., s(n,fixed_k)]。

**時間計算量**

- fixed_k が None の場合：多項式シフトを用いて O(n log^2 n)。
- fixed_k が指定された場合：形式的冪級数を使い O(n log n)。

NTT の対応長が不足する場合は、行方向で O(n**2)、固定列方向で O(n * fixed_k)。出力の初期化に O(n) を要します。

**空間計算量** — O(n)

**計算量の記号** — ``n`` は列挙する最大の添字です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**注意点**

FormalPowerSeriesMod に設定された素数法を使います。NTT の対応長が不足する場合（n >= mod の場合を含む）は階乗による除算を使わない漸化式を使います。fixed_k が範囲外ならゼロ列を返します。
- k > n または k < 0 なら s(n,k) = 0。
- n = 0 なら s(n,0) = 1、それ以外は 0。
- すべての n >= 0 について s(n,n) = 1。
- 漸化式：s(n+1,k) = s(n,k-1) - n*s(n,k)。
- fixed_k が None の場合、下降階乗 x(x-1)...(x-n+1) の展開を使います。
- fixed_k が指定された場合、(-log(1-x))^k/k! に (-1)^(n-k) の符号を適用します。

**使用例**

```python
from cplib.mathematics import enumerate_stirling_number_first

# Get s(4,k) for k = 0,1,2,3,4
enumerate_stirling_number_first(4, None)  # => [0, 998244347, 11, 998244347, 1]

# Get s(i,2) for i = 0,1,2,3,4
enumerate_stirling_number_first(4, 2)  # => [0, 0, 1, 998244350, 11]
```

## `enumerate_stirling_number_second`

[ソース](../combinatorics.py#L194) · [Library Checker · stirling_number_of_the_second_kind](../../../test/library_checker/stirling_number_of_the_second_kind.test.py) · [Library Checker · stirling_number_of_the_second_kind_fixed_k](../../../test/library_checker/stirling_number_of_the_second_kind_fixed_k.test.py)

第二種スターリング数を列挙します。

第二種スターリング数 S(n,k) を計算します。n 個の要素からなる集合を、空でない k 個の部分集合に分割する方法の数です。

```python
enumerate_stirling_number_second(n: int, fixed_k: int | None) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 非負の最大添字。 |
| `fixed_k` | `int \| None` | None の場合は 0 から n までのすべての k について S(n,k) を計算します。指定時は 0 から n までのすべての i について S(i,fixed_k) を計算します。 |

**戻り値**

list[int] 型のリスト。各要素は FormalPowerSeriesMod._mod を法とする第一種スターリング数です。
- fixed_k が None の場合：[S(n,0), S(n,1), ..., S(n,n)]。
- fixed_k が指定された場合：[S(0,fixed_k), S(1,fixed_k), ..., S(n,fixed_k)]。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**注意点**

FormalPowerSeriesMod に設定された素数法を使います。NTT の対応長が不足する場合（n >= mod の場合を含む）は階乗による除算を使わない漸化式を使います。fixed_k が範囲外ならゼロ列を返します。
- k > n または k < 0 なら S(n,k) = 0。
- n = 0 なら S(n,0) = 1、それ以外は 0。
- すべての n >= 0 について S(n,n) = 1。
- すべての n >= 1 について S(n,1) = 1。
- 漸化式：S(n+1,k) = k*S(n,k) + S(n,k-1)。
- fixed_k が None の場合は包除原理を使います。
- fixed_k が指定されている場合、母関数 (e^x - 1)^k/k! を使います。

**使用例**

```python
from cplib.mathematics import enumerate_stirling_number_second

# Get S(4,k) for k = 0,1,2,3,4
enumerate_stirling_number_second(4, None)  # => [0, 1, 7, 6, 1]

# Get S(i,2) for i = 0,1,2,3,4
enumerate_stirling_number_second(4, 2)  # => [0, 0, 1, 3, 7]
```

**時間計算量**

どちらの場合も ``O(n log n)``。

NTT の対応長が不足する場合は、行方向で O(n**2)、固定列方向で O(n * fixed_k)。出力の初期化に O(n) を要します。

**空間計算量** — ``O(n)``

**計算量の記号** — ``n`` は列挙する最大の添字です。

## `enumerate_bell_number`

[ソース](../combinatorics.py#L278) · [Library Checker · bell_number](../../../test/library_checker/bell_number.test.py)

B(0) から B(n) までのベル数を列挙します。

ベル数 B(n) を計算します。B(n) は n 要素の集合を空でない部分集合に分割する方法の総数です。

```python
enumerate_bell_number(n: int) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 計算するベル数の最大添字。 |

**戻り値** — list[int]: FormalPowerSeriesMod._mod を法とするベル数 [B(0), B(1), ..., B(n)]。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**注意点**

FormalPowerSeriesMod に設定された素数法を使います。NTT の対応長が不足する場合は漸化式を直接評価します。
- B(n) = Σ_k S(n,k)。ここで S(n,k) は第二種スターリング数です。
- B(0) = 1（空集合にも分割が 1 通りあります）。
- B(1) = 1, B(2) = 2, B(3) = 5, B(4) = 15, B(5) = 52, ...
- 指数型母関数：exp(exp(x) - 1)
- ドビンスキーの公式：B(n) = (1/e) * sum_{k=0}^∞ k^n/k!。
- ベルの三角形の漸化式：B(n+1) = sum_{k=0}^n C(n,k) * B(k)。

**使用例**

```python
from cplib.mathematics import enumerate_bell_number

enumerate_bell_number(5)  # => [1, 1, 2, 5, 15, 52]

# B(4) = 15 partitions of {1,2,3,4}:
# {{1,2,3,4}}, {{1},{2,3,4}}, {{2},{1,3,4}}, ..., {{1},{2},{3},{4}}
```

**時間計算量** — 十分な NTT の対応長があれば O(n log n)、それ以外は O(n**2)。

**空間計算量** — ``O(n)``

**計算量の記号** — ``n`` は列挙する最大の添字です。

## `enumerate_bernoulli_number`

[ソース](../combinatorics.py#L347) · [Library Checker · bernoulli_number](../../../test/library_checker/bernoulli_number.test.py)

B₀ から Bₙ までのベルヌーイ数を列挙します。

ベルヌーイ数 Bₙ を計算します。多くの関数のテイラー展開やオイラー・マクローリン公式に現れる有理数です。

```python
enumerate_bernoulli_number(n: int) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 計算するベルヌーイ数の最大添字。 |

**戻り値** — list[int]: FormalPowerSeriesMod._mod を法とするベルヌーイ数 [B₀, B₁, ..., Bₙ]。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。n + 1 >= mod の場合、求める範囲に、分母が法に対して逆元を持たない有理数が含まれます。 |

**注意点**

FormalPowerSeriesMod に設定された素数法を使います。NTT の対応長が不足する場合は漸化式を直接評価します。
- B₀ = 1, B₁ = -1/2 ≡ (mod-1)/2 (mod), B₂ = 1/6, B₃ = 0, B₄ = -1/30, ...
- 奇数 n > 1 では Bₙ = 0 です。
- 指数型母関数：x/(e^x - 1) = Σ Bₙ x^n/n!。
- 級数 Σ x^n/(n+1)! = (e^x - 1)/x の逆元を計算します。
- 分子に分母の逆元を乗じ、mod を法として返します。分子だけを返すわけではありません。
- 漸化式：n ≥ 1 に対して Σ_{k=0}^n C(n+1,k) Bₖ = 0。

**使用例**

```python
from cplib.mathematics import enumerate_bernoulli_number

# First few Bernoulli numbers (as fractions):
# B₀ = 1, B₁ = -1/2, B₂ = 1/6, B₄ = -1/30, B₆ = 1/42
# Note: 499122176 ≡ -1/2 (mod 998244353)
#       166374059 ≡ 1/6 (mod 998244353), etc.
enumerate_bernoulli_number(6)  # => [1, 499122176, 166374059, 0, 565671800, 0, 308980395]
```

**時間計算量** — 十分な NTT の対応長があれば O(n log n)、それ以外は O(n**2 + n log mod)。

**空間計算量** — ``O(n)``

**計算量の記号** — ``n`` は列挙する最大の添字です。

## `count_four_sum`

[ソース](../combinatorics.py#L420) · [AOJ · DPL_4_A](../../../test/aoj/DPL_4_A.test.py)

各リストから 1 要素ずつ選び、合計が ``target`` となる 4 つ組の個数を数えます。

```python
count_four_sum(a: list[int], b: list[int], c: list[int], d: list[int], target: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 最初のリスト。 |
| `b` | `list[int]` | 第二のリスト。 |
| `c` | `list[int]` | 3 つ目のリスト。 |
| `d` | `list[int]` | 第四のリスト。 |
| `target` | `int` | 目標合計値。 |

**戻り値**

int 型の個数。``a[i] + b[j] + c[k] + d[l] == target`` を満たす 4 つ組 ``(i, j, k, l)`` を数えます。

**時間計算量** — 期待計算量は ``O(len(a) len(b) + len(c) len(d))``。

**空間計算量** — ``O(len(a) len(b))``

**使用例**

```python
from cplib.mathematics import count_four_sum

count_four_sum([1], [2], [3], [4], 10)  # => 1
```

## `count_subset_sums_with_size_in_range`

[ソース](../combinatorics.py#L450) · [AOJ · DPL_4_B](../../../test/aoj/DPL_4_B.test.py)

和が閉区間内にある、固定サイズの部分集合の個数を数えます。

```python
count_subset_sums_with_size_in_range(
    values: list[int],
    size: int,
    lower: int,
    upper: int,
) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `list[int]` | 入力値。 |
| `size` | `int` | 選択された要素の数。 |
| `lower` | `int` | 和の下限（下限を含む）。 |
| `upper` | `int` | 和の上限（含む）。 |

**戻り値**

int: サイズ ``size`` の部分集合の数で、和が ``[lower, upper]`` の範囲内にあるもの。

**時間計算量** — ``n = len(values)`` として、``O(2^(n/2) log 2^(n/2))``。

**空間計算量** — ``O(2^(n/2))``

**使用例**

```python
from cplib.mathematics import count_subset_sums_with_size_in_range

count_subset_sums_with_size_in_range([1, 2, 3], 2, 3, 4)  # => 2
```

## `TwelvefoldWay`

[メソッド](#twelvefoldway-メソッド) · [ソース](../combinatorics.py#L505)

十二相のいずれかの条件で、ボールを箱に分配する方法の数を求めます。

```python
TwelvefoldWay(
    distinguishable_balls: bool,
    distinguishable_boxes: bool,
    restriction: str = ANY,
    mod: int = 1000000007,
)
```

<details><summary>問題の解答例 (12)</summary>

- [AOJ · DPL_5_A](../../../test/aoj/DPL_5_A.test.py)
- [AOJ · DPL_5_B](../../../test/aoj/DPL_5_B.test.py)
- [AOJ · DPL_5_C](../../../test/aoj/DPL_5_C.test.py)
- [AOJ · DPL_5_D](../../../test/aoj/DPL_5_D.test.py)
- [AOJ · DPL_5_E](../../../test/aoj/DPL_5_E.test.py)
- [AOJ · DPL_5_F](../../../test/aoj/DPL_5_F.test.py)
- [AOJ · DPL_5_G](../../../test/aoj/DPL_5_G.test.py)
- [AOJ · DPL_5_H](../../../test/aoj/DPL_5_H.test.py)
- [AOJ · DPL_5_I](../../../test/aoj/DPL_5_I.test.py)
- [AOJ · DPL_5_J](../../../test/aoj/DPL_5_J.test.py)
- [AOJ · DPL_5_K](../../../test/aoj/DPL_5_K.test.py)
- [AOJ · DPL_5_L](../../../test/aoj/DPL_5_L.test.py)

</details>

ボールの区別、箱の区別、箱ごとの個数制約を指定して、十二相の条件を 1 つ選びます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `distinguishable_balls` | `bool` | ボールを区別するかどうか。 |
| `distinguishable_boxes` | `bool` | 箱を区別するかどうか。 |
| `restriction` | `str` | 箱ごとの制約。ANY、AT_MOST_ONE、AT_LEAST_ONE のいずれか。 |
| `mod` | `int` | 正の法（素数とは限りません）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 制約が無効、または mod が正でない場合。 |

**構築時間** — O(1).

**注意点**

公開属性 mod を変更すると、次の count 呼び出し時に階乗キャッシュを消去します。その他の設定は変わりません。

**空間計算量** — 階乗キャッシュと DP バッファに O(n + k) の空間を使います。

**使用例**

```python
from cplib.mathematics import TwelvefoldWay

TwelvefoldWay(True, True).count(2, 2)  # => 4
TwelvefoldWay(True, True, restriction='at_most_one').count(2, 2)  # => 2
```

### `TwelvefoldWay` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`count`](#twelvefoldwaycount) | ``n`` 個のボールを ``k`` 個の箱に分配する有効な方法の数を数えます。 | 分割数・スターリング数は O(n min(n, k))。ラベル付きの制約なしの割り当ては O(log n)、ラベル付き全射は階乗の前計算に加えて O(k log n) です。その他は O(n + k) の前計算後に階乗表を参照します。階乗が逆元を持たない場合、組合せは math.comb と剰余を使います（大きな整数演算のコストを含む）。順列は O(n) 回の法乗算です。 |

### `TwelvefoldWay.count`

[TwelvefoldWay のメソッド](#twelvefoldway-メソッド) · [ソース](../combinatorics.py#L625)

```python
count(n: int, k: int) -> int
```

``n`` 個のボールを ``k`` 個の箱に分配する有効な方法の数を数えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | ボールの数。 |
| `k` | `int` | 箱の数。 |

**戻り値**

法 mod での有効な分配数。n または k が負なら 0。空の分配は mod で剰余を取る前に 1 通りと数えます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が非正の値に変更されている場合。 |

**時間計算量**

分割数・スターリング数は O(n min(n, k))。ラベル付きの制約なしの割り当ては O(log n)、ラベル付き全射は階乗の前計算に加えて O(k log n) です。その他は O(n + k) の前計算後に階乗表を参照します。階乗が逆元を持たない場合、組合せは math.comb と剰余を使います（大きな整数演算のコストを含む）。順列は O(n) 回の法乗算です。

## `enumerate_montmort_number`

[ソース](../combinatorics.py#L695) · [Library Checker · montmort_number_mod](../../../test/library_checker/montmort_number_mod.test.py)

``mod`` を法とするモンモール数を列挙します。

``0 <= i <= n`` に対する乱順列数 ``!i`` を返します。

```python
enumerate_montmort_number(n: int, mod: int) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 列挙する最大サイズ。 |
| `mod` | `int` | 漸化式で使う法。 |

**戻り値** — list[int]: ``mod`` を法とする ``[!0, !1, ..., !n]``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負、または mod が正でない場合。 |

**時間計算量**

- ``O(n)``

**空間計算量**

- ``O(n)``

**計算量の記号** — ``n`` は列挙する最大の添字です。

**使用例**

```python
from cplib.mathematics import enumerate_montmort_number

enumerate_montmort_number(5, 10 ** 9 + 7)  # => [1, 0, 1, 2, 9, 44]
```

## `count_all_subset_sums`

[ソース](../combinatorics.py#L735) · [AOJ · ALDS1_5_A](../../../test/aoj/ALDS1_5_A.test.py) · [Library Checker · sharp_p_subset_sum](../../../test/library_checker/sharp_p_subset_sum.test.py)

合計が 0 から target までの各値となる部分集合の個数を数えます。

0 から target までの各和 s について、arr の部分集合のうち和がちょうど s となる個数を数えます。重複要素を含む多重集合も正しく扱います。

```python
count_all_subset_sums(arr: list[int], target: int) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[int]` | 非負整数のリスト（重複を含む場合があります）。 |
| `target` | `int` | 考慮する合計の上限 |

**戻り値**

list[int]: result[i] は、和が i となる部分集合数を FormalPowerSeriesMod._mod で法剰余にした値です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 目標値または入力要素のいずれかが負の場合。 |

**注意点**

- 同じ値や 0 を含め、入力の各位置を区別して数えます。
- 値が 0 の要素 1 個につき、すべての個数を 2 倍します。target より大きい値は和に寄与しないため無視します。個数を法で割った余りは 0 になることがあります。
- FormalPowerSeriesMod に設定された素数法を使います。NTT の対応長が不足する場合は通常の部分和 DP を使います。
- 形式的冪級数を使う母関数による方法。
- 多重集合 {a₁, a₂, ..., aₙ} の母関数は ∏(1 + x^{a_i}) = exp(∑ log(1 + x^{a_i})) です。
- 同じ値をまとめることで重複を効率的に処理します。

**使用例**

```python
from cplib.mathematics import count_all_subset_sums

# Subsets: sum 0: {}, sum 1: {1}, sum 2: {2}, sum 3: {3}, {1,2},
#          sum 4: {1,3}, sum 5: {2,3}, sum 6: {1,2,3}
count_all_subset_sums([1, 2, 3], 6)  # => [1, 1, 1, 2, 1, 1, 1]

# Subsets: sum 0: {}, sum 1: {1}, {1'}, sum 2: {2}, {1,1'},
#          sum 3: {1,2}, {1',2}, sum 4: {1,1',2}
count_all_subset_sums([1, 1, 2], 4)  # => [1, 2, 2, 2, 1]
```

**時間計算量**

NTT の対応長が十分なら O(target log target + len(arr))、それ以外は O(len(arr) * target + len(arr))。

**空間計算量** — ``O(target)``

**計算量の記号** — ``target`` は出力に保持される最大の部分集合和です。

## `necklace_count`

[ソース](../combinatorics.py#L812)

長さ n の彩色を回転で同一視して数えます。任意の正の法を指定できます。

```python
necklace_count(n: int, colors: int, *, mod: int | None = None) -> int
```

**時間計算量** — 約数列挙に加え、各約数でトーシェント関数と累乗を 1 回ずつ計算します。

**使用例**

```python
from cplib.mathematics import necklace_count

necklace_count(6, 2)  # => 14
```

## `bracelet_count`

[ソース](../combinatorics.py#L831)

長さ n の彩色を回転と反転で同一視して数えます。

```python
bracelet_count(n: int, colors: int, *, mod: int | None = None) -> int
```

**時間計算量** — necklace_count の呼び出し 1 回と最大 2 回の累乗。

**使用例**

```python
from cplib.mathematics import bracelet_count

bracelet_count(6, 2)  # => 13
```

## `enumerate_cycle_types`

[ソース](../combinatorics.py#L852)

n 要素の置換の巡回型を、長さの昇順の組と正確な個数のペアで列挙します。

動かない要素も長さ 1 の巡回として数えます。個数の総和は n! です。列挙するのは n の整数分割だけです。

```python
enumerate_cycle_types(n: int) -> Iterator[tuple[tuple[int, ...], int]]
```

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**時間計算量** — n の分割数を p(n) として O((n + 1) p(n)) 回の算術演算。

**空間計算量** — 整数 O(n + 1) 個。

**使用例**

```python
from cplib.mathematics import enumerate_cycle_types

list(enumerate_cycle_types(3))  # => [((1, 1, 1), 1), ((1, 2), 3), ((3,), 2)]
```

## `cycle_index`

[ソース](../combinatorics.py#L900)

指定された置換群の巡回型ごとの比率を求めます。群の閉性は検査しません。

キーは不動点も含めた巡回の長さを昇順に並べた組です。群の各元を 0 始まりの置換で 1 回ずつ指定します。係数の総和は 1 です。

```python
cycle_index(permutations: Iterable[Sequence[int]]) -> dict[tuple[int, ...], Rational]
```

**時間計算量** — 長さ n の置換 g 個に対して O(g n log(n + 2))。

**使用例**

```python
from cplib.mathematics import cycle_index

cycle_index([[0, 1], [1, 0]])  # => {(1, 1): Rational(1, 2), (2,): Rational(1, 2)}
```

## `restricted_partition`

[ソース](../combinatorics.py#L937)

指定した正整数を何回でも使って n を作る順序なしの分割数を求めます。

```python
restricted_partition(n: int, parts: Iterable[int], *, mod: int | None = None) -> int
```

**時間計算量** — O(n × 相異なる部品の数 + 入力長)。

**使用例**

```python
from cplib.mathematics import restricted_partition

restricted_partition(10, [2, 3, 5])  # => 4
```
