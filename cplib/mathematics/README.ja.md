<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics

[English](README.md)

`cplib.mathematics` には、整数論と代数のアルゴリズムが含まれています。

シグネチャ、使用例、計算量については[API リファレンス](#api-リファレンス)を参照してください。

## モジュールの選び方

| 用途 | モジュール |
| --- | --- |
| 整数の素因数分解、上限を指定した素数列挙 | [`factorization`](docs/factorization.ja.md)、[`sieve`](docs/sieve.ja.md) |
| 二次方程式の整数解や、二次曲線のパラメータ表示 | [PellEquation](docs/arithmetic.ja.md#pellequation)、[PlaneConic](docs/arithmetic.ja.md#planeconic) |
| 実二次無理数の分数近似 | [QuadraticSurd](docs/rational.ja.md#quadraticsurd) |
| 数論的関数の畳み込みや広い区間での総和 | [DirichletSeries](docs/summatory.ja.md#dirichletseries)、[Summatory](docs/summatory.ja.md#summatory) |
| 連立合同式の解や、法を指定した平方根・k 乗根の計算 | [`modular`](docs/modular.ja.md) |
| GF(2ᵐ) 上での計算、欠損や誤りのあるデータの復元 | [`finite_field`](docs/finite_field.ja.md)、[`coding`](docs/coding.ja.md) |
| 楕円曲線の点の数え上げ、整数係数の級数の計算 | [有限体](docs/finite_field.ja.md)と[楕円曲線](docs/elliptic.ja.md) |
| 整数点の列挙、有理点の加算、L 関数の係数計算 | [IntegralEllipticCurve](docs/elliptic.ja.md#integralellipticcurve) |
| 2 つの立方数の和・差に関する方程式を解く | [FermatCubic](docs/elliptic.ja.md#fermatcubic) |
| 有理点の探索や合同式による不存在の証明 | [PlaneCubic](docs/elliptic.ja.md#planecubic) と [BinaryQuartic](docs/elliptic.ja.md#binaryquartic) |
| 平面三次曲線や四次式の平方根で表される曲線の変換 | [WeierstrassTransform](docs/elliptic.ja.md#weierstrasstransform) |
| 実数の楕円積分の評価 | [JacobiElliptic](docs/floating.ja.md#jacobielliptic) |
| 場合の数や階乗の計算 | [`combinatorics`](docs/combinatorics.ja.md)、[`factorial`](docs/factorial.ja.md) |
| 畳み込み、多項式や形式的冪級数の演算 | [`convolution`](docs/convolution.ja.md)、[`polynomial`](docs/polynomial.ja.md) |
| 線形な状態遷移の計算（行列・漸化式） | [`matrix`](docs/matrix.ja.md)、[`recurrence`](docs/recurrence.ja.md) |
| 多項式で表した状態更新の反復 | [多項式写像](docs/polynomial_map.ja.md) |
| 数列の先頭部分を使った漸化式・母関数の推定 | [`guessing`](docs/guessing.ja.md)、[`holonomic`](docs/holonomic.ja.md) |
| 短い文字列や桁列から遷移を推測する | [重み付きオートマトン](docs/weighted_automaton.ja.md) |
| 木DP、最適値、係数列の遷移を推測する | [structured_automaton](docs/structured_automaton.ja.md) |
| 漸化式の導出と検証 | [代数的母関数](docs/algebraic.ja.md)と[既知数列](docs/known_sequences.ja.md) |

## 累乗と整除性、剰余数列

`integer_nth_root(n, k)` は k 乗根を負の無限大方向に丸めます。k が奇数なら負の n も扱えます。`count_perfect_powers` は異なる累乗数を数えるので、平方数、立方数、6 乗数でもある 64 は 1 回だけ数えます。[ABC193 C](../../test/atcoder/abc193c/perfect_powers.py) では 1 を除き、[ABC361 F](../../test/atcoder/abc361f/perfect_powers.py) では `include_one=True` とします。

正の整数 a, b の積が平方数になる必要十分条件は、両者の平方因子を取り除いた部分が一致することです。[ABC254 D](../../test/atcoder/abc254d/squarefree_part.py) では順序付きの組を数えます。[ABC342 D](../../test/atcoder/abc342d/squarefree_part.py) では異なる添字の組を数え、0 を含む組を別に処理します。

[ABC280 D](../../test/atcoder/abc280d/factorial_multiple.py) では `min_factorial_multiple` で階乗が指定した整数の倍数になる最小の正整数を求めます。[ABC227 G](../../test/atcoder/abc227g/binomial_factorization.py) では分子の短い区間をふるい、分母の素因数の指数を引きます。

`floor_sum_moments(n, m, a, b, degree)` は三角形の表を返します。[p][q] は 0 ≤ i < n にわたる iᵖ と floor((ai+b)/m)ᑫ の積の総和です。同じ等差数列の剰余には `min_mod_linear`、`argmin_mod_linear`、`count_mod_less`、または 0 始まりの `kth_mod_linear` を使います。[ABC156 F](../../test/atcoder/abc156f/modular_increases.py) では周期的な増分を 1 周分走査して、剰余が前項より大きくなる回数を求めます。

## 連分数と二次方程式

`Rational.limit_denominator` と `QuadraticSurd.limit_denominator` は分母だけに上限を設け、誤差が等しければ値の小さい方を選びます。[ABC333 G](../../test/atcoder/abc333g/nearest_fraction.py) では入力の小数を厳密に読み取ります。[0, 1] の既約分数の列挙には `farey_sequence`、列挙せずに位置を求めるには `farey_rank` を使います。

```python
from cplib.mathematics import PellEquation, QuadraticSurd, sqrt_continued_fraction

assert sqrt_continued_fraction(2) == (1, [2])
x = QuadraticSurd(0, 1, 2)
assert x.limit_denominator(10).as_integer_ratio() == (7, 5)
pell = PellEquation(2)
assert pell.nth_solution(3) == (99, 70)
assert list(pell.solutions_below(100)) == [(3, 2), (17, 12), (99, 70)]
```

`PellEquation(D)` の D には平方数でない正の整数を指定します。ノルム ±1 の正の解を基本単数から生成します。それ以外のノルムでは x の上限を指定します。`QuadraticInteger` は a + b√D を整数係数で表し、環の演算を厳密に行います。`EisensteinInteger` は ω² + ω + 1 = 0 を満たす ω を使い、商と余りも求められます。

`BinaryQuadraticForm` は符号と順序を区別して表現を列挙します。定値形式はすべての表現を列挙できます。解が無限にある場合は `bound` で両座標の絶対値を制限します。`PlaneConic` では一次項と定数項を含めることができ、既知の有理点を通る直線で有理点をパラメータ表示できます。`pythagorean_triples` は既定で原始ピタゴラス数を列挙します。

```python
from cplib.mathematics import BinaryQuadraticForm, PlaneConic

assert BinaryQuadraticForm(1, 1, 1).representation_count(19) == 12
circle = PlaneConic(1, 0, 1, f=-1)
assert circle.parametrize((-1, 0), 2, 1) == (3, 4, 5)
```

## 約数上の変換と数論的関数の累積和

`DivisorLattice(m)` は m の約数だけに昇順で添字を付けます。[ABC349 F](../../test/atcoder/abc349f/divisor_lattice.py) では部分列を最小公倍数ごとに数え、[ABC304 F](../../test/atcoder/abc304f/divisor_lattice.py) では同じ反転を使って最小周期ごとの個数を求めます。

`DirichletSeries` は係数表全体の畳み込み、逆元、整数乗を扱います。累積和を繰り返し求めるときは `Summatory` が商ごとの計算結果を再利用します。[ABC162 E](../../test/atcoder/abc162e/totient_sum.py) では商が等しい区間をまとめてオイラーの φ 関数の和を求めます。素数 p での値が p の多項式になる乗法的関数には、素数冪での値の計算方法も指定できる `sum_multiplicative` を使えます。

```python
from cplib.mathematics import DirichletSeries, Summatory, sum_multiplicative

phi = DirichletSeries.identity(100) * DirichletSeries.mobius(100)
assert phi.prefix_sums()[100] == Summatory(100).totient(100) == 3044
assert sum_multiplicative(100, [-1, 1], lambda p, e: (p-1)*p**(e-1)) == 3044
```

## 整除関係の集計と区間篩

`DivisibilityTable(a)` は既定で入力の最大値までの出現頻度を記録します。より大きな最小公倍数も扱う場合は limit を引き上げます。部分集合の個数は同じ値でも添字を区別して数えます。[ABC170 D](../../test/atcoder/abc170d/divisor_sum.py) では約数にわたって出現頻度を合計します。[ABC393 E](../../test/atcoder/abc393e/divisibility_table.py) では倍数の個数と約数にわたる最大値を組み合わせます。

[ABC215 D](../../test/atcoder/abc215d/coprime_candidates.py) ではすべての入力値と互いに素な候補を列挙します。[ABC206 E](../../test/atcoder/abc206e/coprime_interval.py) では `count_coprime_pairs` で両座標に下限を指定します。下限の値も範囲に含みます。

`LinearSieve(n)` は n 以下の整数をそのまま添字に使い、`SegmentedSieve(L, R)` は [L, R) の各整数 x に対して x - L を添字に使います。どちらも必要な表だけを構築します。[ABC412 E](../../test/atcoder/abc412e/prime_powers.py) では短い区間の素数冪を列挙して、1 からの最小公倍数が変化する回数を数えます。

```python
from cplib.mathematics import DivisibilityTable, LinearSieve, SegmentedSieve

table = DivisibilityTable([6, 10, 12, 15, 30], limit=60)
assert table.gcd_pair_counts()[6] == 3
assert table.lcm_subset_counts(2)[60] == 3
assert LinearSieve(20).sigma()[10:15] == SegmentedSieve(10, 15).sigma()
```

## 分数、整数の和、格子点

[ABC408 G](../../test/atcoder/abc408g/simplest_fraction.py) では開区間内で分母が最小の分数を求めます。`simplest_fraction` と `count_fractions` の端点には有理数も二次無理数も使えます。端点を含めるには `include_left` と `include_right` を指定します。`beatty_sum` は添字 1 から n までの床関数の和を求めます。

`NumericalSemigroup` は剰余ごとの最小の和を使い、繰り返しの問い合わせに答えます。表の大きさは最小の生成元を全体の最大公約数で割った値です。[ABC297 E](../../test/atcoder/abc297e/numerical_semigroup.py) のように生成元が大きく求める順位が小さい場合、`kth` は表を作らずに昇順の数列を併合します。

```python
from cplib.mathematics import NumericalSemigroup, QuadraticSurd, beatty_sum, simplest_fraction

x, y = QuadraticSurd(0, 1, 2), QuadraticSurd(0, 1, 3)
assert simplest_fraction(x, y).as_integer_ratio() == (3, 2)
assert beatty_sum(3, x) == 7
s = NumericalSemigroup([6, 9, 20])
assert (s.frobenius_number(), s.conductor()) == (43, 44)
```

二次部分が正定値のとき、`PlaneConic.integer_slices` は各 x での y の閉区間を返します。[ABC191 D](../../test/atcoder/abc191d/lattice_points.py) では小数入力を整数倍して扱います。[ABC389 D](../../test/atcoder/abc389d/lattice_squares.py) では各正方形の最も遠い頂点を使い、第 1 象限とその境界で数えます。

## 係数と対称性

[ARC117 C](../../test/atcoder/arc117c/binomial_row.py) では二項係数の 1 行を法 3 で求めます。`binomial_valuation_counts` は p 進法の引き算で繰り下がりが起きる回数ごとに、その行の要素数を集計します。p には素数を指定してください。`binomial_row_mod` と `multinomial_mod` は合成数の法にも対応します。

回転を同一視する場合は `necklace_count`、反転も同一視する場合は `bracelet_count` を使います。`cycle_index` は群の全要素を受け取り、巡回型ごとの重みを有理数で返します。2、3、4、8 個の平方数の和について、1 つの係数を求めるには `sum_of_squares_count`、先頭からまとめて求めるには `sum_of_squares_series` を使います。

[enumerate_cycle_types](docs/combinatorics.ja.md#enumerate_cycle_types) は、置換を巡回の長さで分類します。3 要素の置換は全部で 6 通りあり、どの要素も動かさないものが 1 通り、2 要素を交換するものが 3 通り、3 要素を順に入れ替えるものが 2 通りです。[ABC284 Ex](../../test/atcoder/abc284ex/cycle_types.py) に使用例があります。

[QFactorialMod](docs/factorial.ja.md#qfactorialmod) では、階乗に現れる各整数 i を、q の 0 乗から i−1 乗までの和に置き換えます。q = 2 なら最初の 3 項は 1、1 + 2 = 3、1 + 2 + 4 = 7 です。指定した法で各項に逆元が必要です。[ABC278 Ex](../../test/atcoder/abc278ex/q_factorial.py) では逆元の表を使います。

```python
from cplib.mathematics import QFactorialMod, enumerate_cycle_types

assert list(enumerate_cycle_types(3)) == [((1, 1, 1), 1), ((1, 2), 3), ((3,), 2)]
table = QFactorialMod(3, 2)
assert table.factorial(3) == 21 and table.comb(3, 1) == 7
```

## 集合冪級数

[SubsetConvolution](docs/subset.ja.md#subsetconvolution) では、ビットマスクを添字とする長さ `2**n` の配列を使います。`exp` は各集合のすべての分割について、ブロックの重みの積を合計します。逆変換 `log` はブロックの重みを復元します。空集合の係数は `SubsetConvolution.get_mod()` を法として `exp` では 0、`log` では 1 にします。合成数を法にすることもできます。

```python
from cplib.mathematics import SubsetConvolution

weights = [0, 2, 3, 5]
sums = SubsetConvolution.exp(2, weights)
assert sums == [1, 2, 3, 5 + 2 * 3]
assert SubsetConvolution.log(2, sums) == weights
```

[ABC236 Ex](../../test/atcoder/abc236ex/set_power_series.py) では、値が等しい要素をブロックにまとめ、包除原理で決まるブロックの重みを `exp` で合計します。

## オンライン畳み込み

積の係数を使って次の入力を決めるときは [RelaxedConvolutionMod](docs/convolution.ja.md#relaxedconvolutionmod) を使います。添字 n での `append(a, b)` は、i が 0 から n までの `a[i] * b[n-i]` の総和を、`ConvolutionMod` に設定した素数で割った余りを返します。途中で法や原始根を変更しないでください。n 組の処理に合計 O(n log²(n + 1)) 時間、O(n) 空間を使います。

カタラン数の漸化式では、直前の結果を次の 2 つの入力に使います。

```python
from cplib.mathematics import RelaxedConvolutionMod

rc = RelaxedConvolutionMod()
catalan = [1]
for _ in range(5):
    catalan.append(rc.append(catalan[-1], catalan[-1]))
assert catalan == [1, 1, 2, 5, 14, 42]
```

[ABC315 Ex](../../test/atcoder/abc315ex/relaxed_convolution.py) では戻り値の累積和を使います。有限列の積を最後の係数まで求めるには、[Library Checker の解答例](../../test/library_checker/convolution_mod.relaxed.test.py) のように、末尾に達した列から順に 0 を補います。

片方の数列が既知なら、その列を [SemiRelaxedConvolutionMod](docs/convolution.ja.md#semirelaxedconvolutionmod) に渡します。`append(value)` で、もう片方の列の係数を 1 つずつ追加します。`new_stream()` を使うと、固定列とその変換結果を共有しながら、別の入力列で添字 0 から計算できます。

```python
from cplib.mathematics import SemiRelaxedConvolutionMod

forward = SemiRelaxedConvolutionMod([2, 3])
backward = forward.new_stream()
assert [forward.append(x) for x in (1, 4, 5)] == [2, 11, 22]
assert [backward.append(x) for x in (0, 1, 0)] == [0, 2, 3]
```

[ABC213 H](../../test/atcoder/abc213h/semi_relaxed_convolution.py) では、各辺について行きと帰りの 2 方向を別々に計算します。固定列の先頭は長さ 1 の道の本数なので、距離 t での値を入力すると距離 t + 1 への寄与が得られます。

## 加算と XOR の混合畳み込み

[convolution_add_xor](docs/convolution.ja.md#convolutionmodconvolution_add_xor) は行番号を加算し、列番号の XOR を取ります。例えば (1, 3) と (2, 1) にある値の積は、1 + 2 = 3、3 XOR 1 = 2 なので (3, 2) に足されます。[ABC265 Ex](../../test/atcoder/abc265ex/convolution_add_xor.py) のように繰り返し掛けた結果の 1 行だけが必要なら、[power_add_xor_coefficient](docs/convolution.ja.md#convolutionmodpower_add_xor_coefficient) を使います。

## 相互相関とペア和

[cross_correlation](docs/convolution.ja.md#cross_correlation) はパターンが収まる各位置で得点の総和を返します。得点関数を省略すると、整数列をずらしながら内積を計算します。整数値の得点関数を渡すと、直接計算、区間和の更新、有限の得点表を整数の外積に分解する方法から選びます。

[pair_sum](docs/pair_sums.ja.md#pair_sum) は入力順に i < j となる位置のペアについて得点を合計します。整数の加減乗算、非負整数乗、差がアフィン式になる比較、その差に対する `abs` や `max` が使えます。複数の入力に同じ式を使う場合は `compile_pair_sum`、ビット単位の XOR の総和には [sum_of_all_pairs_of_xor](docs/bit.ja.md#sum_of_all_pairs_of_xor) を使います。

```python
from cplib.mathematics import cross_correlation, pair_sum, sum_of_all_pairs_of_xor

assert cross_correlation([1, 2, 3], [2, 1]) == [4, 7]
assert cross_correlation("abc", "a?", lambda x, y: y != "?" and x != y) == [0, 1]
assert pair_sum([4, 1, 3], lambda x, y: max(0, y-x)**2) == 4
assert sum_of_all_pairs_of_xor([1, 2, 3]) == 6
```

## 標数 2 の有限体と畳み込み

有限体とは、足し算・引き算・掛け算と、0 以外の数での割り算ができる有限個の数の集まりです。最も小さな有限体 GF(2) には 0 と 1 だけがあり、1 + 1 = 0 です。GF(2) の元を係数とする多項式を使うと、より大きな有限体を表せます。例えば、3 は 2 進数で 11 なので x + 1 を表します。これを 2 乗すると x の係数が 1 + 1 = 0 になるので x² + 1 となり、2 進数では 101、つまり 5 になります。

[BinaryField64](docs/finite_field.ja.md#binaryfield64) はビット i を xⁱ の係数として扱います。加算と減算は XOR です。乗算は桁上がりなしで行い、x⁶⁴ を x⁴ + x³ + x + 1 に置き換えて簡約します。0 以外の元にはすべて逆元があります。整数の積の下位 64 ビットを使う畳み込みには [Convolution64bit](docs/convolution.ja.md#convolution64bit) を使います。

例えば、二つの検査値から既知のデータの寄与を取り除くと、欠けた二つの値 a, b を復元できます。多項式 x に対応する元を α とすると、そのビット表現は 2 です。検査値が s = a + b と t = a + αb なら、s + t = (1 + α)b となります。1 + α のビット表現は 3 です。

```python
from cplib.mathematics import BinaryField64 as F

assert F.multiply(3, 3) == 5
assert F.multiply(1 << 63, 2) == 27
s, t = 7 ^ 11, 7 ^ F.multiply(2, 11)
b = F.multiply(s ^ t, F.inv(3))
assert (s ^ b, b) == (7, 11)
```

[ConvolutionBinaryField64](docs/convolution.ja.md#convolutionbinaryfield64) は、この体の元を係数とする多項式を掛け合わせます。添字 i, j の組は位置 i + j に寄与し、同じ位置に集まった積を XOR で合計します。片方を 0 と 1 のマスクにすると、選んだ位置の 1 の個数の偶奇を、64 本のビット列について一度の畳み込みで計算できます。

```python
from cplib.mathematics import ConvolutionBinaryField64 as C

values = [3, 5, 7, 8, 6]
mask = [1, 0, 1, 1]
product = C.convolution(values, mask[::-1])
assert product[len(mask)-1:len(values)] == [3 ^ 7 ^ 8, 5 ^ 8 ^ 6]
assert C.autoconvolution([3, 2]) == [5, 0, 4]
```

[Library Checker の使用例](../../test/library_checker/convolution_F_2_64.test.py) も同じ表現を使います。自己畳み込みでは、異なる添字の組が順序を入れ替えて 2 回ずつ現れ、互いに打ち消し合います。残るのは各係数の二乗だけです。

## 2 元体の拡大体を選ぶ

1 バイトの記号には [BinaryField8](docs/finite_field.ja.md#binaryfield8)（法は `0x11D`）、16 ビットの記号には [BinaryField16](docs/finite_field.ja.md#binaryfield16)（`0x1100B`）、64 ビットのワードには `BinaryField64`（`(1 << 64) | 0x1B`）を使います。各演算は入力の下位ビットを使います。別の表現を選ぶには、次数と、最高次の項を含む既約多項式のビット表現を `BinaryExtensionField` に渡します。一連の計算では同じ法を使ってください。型エイリアス `BinaryField` はこれらの選択肢をまとめたものです。

`MatrixBinaryField` と `FormalPowerSeriesBinaryField` の既定の体は `BinaryField64` です。`MatrixBinaryField64` と `FormalPowerSeriesBinaryField64` はそれぞれの別名です。`field=` で計算ごとに体を指定できます。

```python
from cplib.mathematics import (
    BinaryExtensionField, BinaryField8, FormalPowerSeriesBinaryField,
    MatrixBinaryField, berlekamp_massey_binary, evaluate_linear_recurrence_binary,
)

small = BinaryExtensionField(3, 0b1011)
assert small.multiply(4, 2) == 3
f = FormalPowerSeriesBinaryField([1, 2], field=BinaryField8)
assert (f * f.inv(4)).coef[:4] == [1, 0, 0, 0]
a = MatrixBinaryField(2, 2, [[0, 1], [1, 2]], field=BinaryField8)
terms = [1, 2, 5, 8, 21, 34]
bm = berlekamp_massey_binary(terms, field=BinaryField8)
assert bm == [1, 2, 1]
k = 10**18
term = evaluate_linear_recurrence_binary(bm[1:], terms[:2], k, field=BinaryField8)
assert term == a.bilinear_power([1, 0], [1, 2], k)
```

Berlekamp–Massey 法の戻り値の先頭の 1 は現在の項の係数です。残りは直前の項から順に、過去の各項に掛ける係数です。漸化式の次数が D 以下と分かっている場合、`extrapolate_linear_recurrence_binary` に先頭 2D 項を渡すと、以降の項も正しく求められます。

## 加法 FFT と Reed–Solomon 符号

[AdditiveFFT](docs/convolution.ja.md#additivefft) は、体の中から 2 の冪個の異なる点を選び、多項式を一括評価します。同じ変換を繰り返すときは変換用のオブジェクトを再利用できます。評価点の順序は `plan.points` で確認できます。特に `BinaryField64` では Cantor 基底を使う点に注意してください。任意の点を指定するときは `FormalPowerSeriesBinaryField` の `multipoint_evaluation` と `interpolate` を使います。

```python
from cplib.mathematics import AdditiveFFT, BinaryField8, ReedSolomon

plan = AdditiveFFT(4, field=BinaryField8)
code = ReedSolomon(4, 2)
word = code.encode([7, 11])
assert word == plan.forward([7, 11]) == [7, 12, 17, 26]
assert plan.inverse(word) == [7, 11, 0, 0]
assert code.decode([None, 12, None, 26]) == [7, 11]
assert code.repair([99, 12, 17, 26]) == word
assert ReedSolomon(4, 2, systematic=True).encode([7, 12]) == word
```

[ReedSolomon](docs/coding.ja.md#reedsolomon) は既定で `BinaryField8` 上の多項式の係数 k 個を低次から受け取り、0 から n-1 までの点で評価します。`points=` で n 個の異なる評価点を指定できます。`systematic=True` では先頭 k 個に元のデータを残します。符号化と復号で体、評価点、符号化方式を統一してください。体の範囲外の記号は受け付けません。誤りが E 個、消失（`None`）が S 個のとき、2E + S <= n - k なら復元できます。この範囲を超えると `ValueError` が発生したり、元と異なるデータが返ったりすることがあります。

### 2 元体の拡大体を使う AtCoder の解答例

- [競プロ典型 90 問 057](../../test/atcoder/typical90_057/switch_matrix.py) では GF(2) 上の連立方程式の解空間の次元から、スイッチの押し方を数えます。[ABC091 C](../../test/atcoder/abc091c/edmonds_matrix.py) では GF(2⁶⁴) 上のランダムな行列の階数を使って最大マッチングの大きさを推定します。
- ABC009 D は GF(2) 上の独立な 32 本の漸化式に分けて解けます。[与えられた係数を使う方法](../../test/atcoder/abc009d/bitwise_recurrence.py)と[先頭 2K 項から漸化式を復元する方法](../../test/atcoder/abc009d/berlekamp_massey.py)を比較できます。
- [ARC084 F](../../test/atcoder/arc084f/polynomial_gcd.py) では、左シフトと XOR で作れる整数の集合を最大公約多項式で表します。[ARC156 D](../../test/atcoder/arc156d/additive_fft.py) では、GF(2¹⁶) 上の加法 FFT で各和を作る方法の個数の偶奇を求めます。

## 有限体と楕円曲線

[PrimeField](docs/finite_field.ja.md#primefield) は素数を法とする剰余で元を表し、2 元体の拡大体は多項式の係数をビット列で表します。どちらも元の表現には Python の整数を使います。`trace` と `norm` は素体への写像です。`frobenius(x, k)` は標数を p として p 乗を k 回繰り返し、k が負のときは逆写像を適用します。2 元体の拡大体の `sqrt(x)` はフロベニウス写像の逆写像です。素体では平方根のうち小さい方を返し、平方根が存在しない場合は -1 を返します。

`frobenius_orbit` は元の相異なる共役元を列挙します。`field_minimal_polynomial` は素体上の最小多項式の係数を低次から順に返します。

```python
from cplib.mathematics import BinaryExtensionField, field_minimal_polynomial, frobenius_orbit

field = BinaryExtensionField(3, 0b1011)
assert frobenius_orbit(2, field=field) == [2, 4, 6]
assert field_minimal_polynomial(2, field=field) == [1, 1, 0, 1]
```

`EllipticPoint` は整数の組で、無限遠点は `None` です。基礎体が GF(q) のとき、`count_points(n)` は GF(qⁿ) 上の点をすべて数えます。`point_counts(n)` は基礎体を 1 回だけ列挙して、拡大次数 1 から n までの点数をまとめて求めます。`closed_point_counts(n)` はフロベニウス軌道を長さ別に数えます。既定では列挙する体の要素数の上限は 65536 です。標数 2 で曲線の係数がすべて 0 または 1 なら、GF(2) 上の点数から計算します。

```python
from cplib.mathematics import EllipticCurve, PrimeField

e = EllipticCurve(PrimeField(5), 1, 1)  # y² = x³ + x + 1
p = e.point(0, 1)
assert e.multiply(p, 2) == (4, 2)
assert e.add(p, e.negate(p)) is None

curve = EllipticCurve(PrimeField(2), 1, 1, a3=1)  # y² + y = x³ + x + 1
assert curve.point_counts(4) == [1, 5, 13, 25]
assert curve.closed_point_counts(4) == [1, 2, 4, 5]
assert curve.zeta_function() == ([1, -2, 2], [1, -3, 2])
assert curve.zeta_series(5) == [1, 1, 3, 7, 15]
assert curve.zeta_coefficient(10**18, mod=1000) == (pow(2, 10**18, 1000)-1) % 1000
```

## 整数係数の方程式と有理点

[IntegralEllipticCurve](docs/elliptic.ja.md#integralellipticcurve) には `EllipticCurve` と同じ 5 つの係数を整数で指定します。位置引数は a4 と a6 です。`integer_points(lo, hi)` は lo ≤ x ≤ hi を満たす整数点を列挙します。各 x について整数平方根を高々 1 回求めるだけで、y の範囲を指定する必要はありません。

群演算に使う `RationalEllipticPoint` は x = X/Z²、y = Y/Z³ を表す整数の三つ組 `(X, Y, Z)` です。無限遠点は `None` で表します。整数点は `point(x, y)` で三つ組に変換できます。正規化後の Z は正で X と互いに素です。点を大きな整数倍にすると座標の桁数が急増することがあります。

```python
from cplib.mathematics import IntegralEllipticCurve, RationalEllipticPoint

curve = IntegralEllipticCurve(1, 1)  # y² = x³ + x + 1
assert curve.discriminant == -496
assert curve.j_invariant == (6912, 31)
assert list(curve.integer_points(0, 3)) == [(0, -1), (0, 1)]
p: RationalEllipticPoint = curve.point(0, 1)
q = curve.multiply(p, 2)
assert q == (1, -9, 2)  # (1/4, -9/8)
assert curve.add(p, q) == (72, 611, 1)
assert curve.add(q, curve.negate(q)) is None
assert curve.reduce_point(q, 5) == curve.reduction(5).multiply((0, 1), 2)
```

`reduction(p)` と `reduce_point(point, p)` は p で最小な同じ方程式を使い、悪い還元となる素数では `ValueError` を送出します。オイラー因子や L 関数の係数の計算には悪い還元の素数も含めます。`l_series(size)` は添字 n にディリクレ級数の係数を格納し、添字 0 は 0 とします。`l_coefficient(n)` は n の素因数についてだけ点数を求めます。最小化後の点数計算には素数 p ごとに O(p) 回の演算が必要です。列挙する素数や一括計算する級数の添字の上限は既定で 65536 です。

[曲線 11.a3](https://www.lmfdb.org/EllipticCurve/Q/11/a/3) に[対応するモジュラー形式](https://www.math.columbia.edu/~chaoli/docs/BeilinsonBloch.html)は η(τ)²η(11τ)² です。`eta_power_series` を使って係数を照合できます。

```python
from cplib.mathematics import IntegralEllipticCurve, eta_power_series

e = IntegralEllipticCurve(a2=-1, a3=1)  # y² + y = x³ - x²
assert e.frobenius_traces(11) == {2: -2, 3: -1, 5: 1, 7: -2, 11: 1}
assert e.euler_factor(11) == [1, -1]
assert e.l_coefficient(12) == -2
assert e.l_series(9) == [0, 1, -2, -1, 2, 1, 2, -2, 0]
a = eta_power_series(2, 24)
assert e.l_series(25)[1:] == [
    sum(a[i]*a[n-11*i] for i in range(n//11+1)) for n in range(24)
]
```

### 2 つの立方数の和と差

[FermatCubic](docs/elliptic.ja.md#fermatcubic) は 0 でない整数 n に対して x³ + y³ = n を扱います。`difference=True` を指定すると x³ − y³ = n を扱います。`curve` は整数係数の楕円曲線 Y² = X³ − 432n² です。三次曲線の三つ組は共通分母を使った (x/z, y/z) を表し、楕円曲線の三つ組は (X/Z², Y/Z³) を表します。例えば 1³ + 2³ = 9 に対応する点を 2 倍して戻すと、有理解 (20/7, −17/7) が得られます。

```python
from cplib.mathematics import FermatCubic

cubic = FermatCubic(9)
p = cubic.to_elliptic(1, 2)
q = cubic.curve.multiply(p, 2)
assert cubic.from_elliptic(q) == (20, -17, 7)
assert cubic.to_elliptic(20, -17, 7) == q

diff = FermatCubic(397, difference=True)
assert (12, 11) in diff.integer_solutions()
assert diff.from_elliptic(diff.to_elliptic(12, 11)) == (12, 11, 1)
```

[ABC397 D](../../test/atcoder/abc397d/fermat_cubic.py) では、順序を区別して列挙した整数解から両方の座標が正のものを選びます。列挙では d³ ≤ 4|n| を満たす n の正の約数 d = |x − y| ごとに、楕円曲線上で 1 つの x 座標を調べます。

### 平面三次曲線と二元四次形式

[PlaneCubic](docs/elliptic.ja.md#planecubic) は一般の平面三次方程式を扱います。整数係数を x³, x²y, xy², y³, x², xy, y², x, y, 1 の順に指定します。[BinaryQuartic](docs/elliptic.ja.md#binaryquartic) には y² = ax⁴ + bx³ + cx² + dx + e の右辺の係数を降べきの順に 5 つ指定します。`to_weierstrass` に既知の有理点を渡すと、曲線の非特異性を確認し、その点を `transform.curve` の単位元に写す変換を構築します。曲線が特異な場合や基点が不正な場合は `ValueError` を送出します。

| モデル | (X, Y, Z) が表すアフィン座標 | 無限遠点 |
| --- | --- | --- |
| `PlaneCubic` | (X/Z, Y/Z) | 曲線上の (X, Y, 0) |
| `BinaryQuartic` | (X/Z, Y/Z²) | Y² = a を満たす (1, Y, 0) |
| `IntegralEllipticCurve` | (X/Z², Y/Z³) | `None` |

どちらの変換元でも整数の組 (X, Y) は Z = 1 の三つ組を表します。`forward` と `inverse` は正規化した点を返します。変換元に Z = 0 の点が複数存在しても、`None` に写るのは選んだ基点だけです。

```python
from cplib.mathematics import PlaneCubic

cubic = PlaneCubic(b=1, c=1, j=-6)  # xy(x+y) = 6
t = cubic.to_weierstrass((1, 2))
assert t.forward((1, 2)) is None
assert t.inverse(None) == (1, 2, 1)
p = t.forward((1, -1, 0))
assert t.inverse(t.curve.multiply(p, 2)) == (2, 1, 1)
```

次の四次曲線の例では、点を 2 倍して戻すと有理解 x = −8/11、y = 101/121 が得られます。返す三つ組の第 3 成分は 11 です。

```python
from cplib.mathematics import BinaryQuartic

quartic = BinaryQuartic(1, 1, 1, 1, 1)
t = quartic.to_weierstrass((0, 1))
p = t.forward((0, -1))
q = t.curve.multiply(p, 2)
assert t.inverse(q) == (-8, 101, 11)
assert t.forward((-8, 101, 11)) == q
```

### 基点に使う有理点の探索

どちらのモデルでも `integer_points(lo, hi)` は両端を含む x の区間で整数点を列挙します。y に制限はありません。有理点の探索では、`rational_points(bound)` が三次曲線では max(|X|, |Y|, Z)、四次式では max(|X|, Z) を上限 `bound` 以内に制限します。そのため四次式では |Y| が上限を超えることがあります。小さな法で候補を絞り、残った候補を整数演算で厳密に検証します。

`points_at_infinity()` は有理数で表せる無限遠点をすべて列挙します。高さを指定する探索も、既定では範囲内の無限遠点を含みます。アフィン点だけを探すには `include_infinity=False` を指定します。`find_rational_point` が `None` を返しても、上限を超える高さに有理点があるかは未判定です。

```python
from cplib.mathematics import PlaneCubic

cubic = PlaneCubic(a=1, d=1, j=-9)  # x³ + y³ = 9
assert list(cubic.points_at_infinity()) == [(1, -1, 0)]
assert list(cubic.integer_points(-2, 2)) == [(1, 2), (2, 1)]
assert cubic.find_rational_point(1, include_infinity=False) is None
base = cubic.find_rational_point(2, include_infinity=False)
assert base == (1, 2, 1)
assert cubic.to_weierstrass(base).inverse(None) == base
```

`points_mod(m)` は原始的な射影解のうち、単元倍で移り合うものをまとめ、代表元を 1 つずつ返します。原始的である条件は三次曲線では gcd(X, Y, Z, m) = 1、四次式では gcd(X, Z, m) = 1 です。四次式で X と Z を u 倍するときは Y を u² 倍します。`has_point_mod(m)` は m を素数冪に分解し、各素数冪で解を 1 つ見つけた時点でその探索を打ち切ります。全列挙には小さな法を使ってください。

原始的な解が存在しない法が 1 つでも見つかれば、有理点が存在しないことを証明できます。`local_obstructions(limit)` は上限の範囲で、各素数についてそのような最小の素数冪を返します。空リストの場合、存在の有無は未判定です。

```python
from cplib.mathematics import BinaryQuartic

quartic = BinaryQuartic(-1, e=-1)  # y² = −x⁴ − 1
assert quartic.has_point_mod(998244353)
assert list(quartic.points_mod(4)) == []
assert quartic.local_obstructions(16) == [4]
```

ABC397 D の 2 つの例では、d = x − y を探索変数として `integer_points` を使います。[平面三次曲線の例](../../test/atcoder/abc397d/plane_cubic.py) は第 2 座標に y を使います。[四次式の例](../../test/atcoder/abc397d/binary_quartic.py) は 3d(x + y) を使い、元の座標に戻すときに y が整数になることを確認します。

[ABC166 D](../../test/atcoder/abc166d/binary_quartic.py) では五乗の差を因数分解し、`rational_points` で A/B を既約分数にしたときの分子と分母を探します。B = 0 の場合は無限遠点が対応します。[High Rate 2025 B](../../test/atcoder/highrate2025_b/plane_cubic.py) では `points_mod(m, affine_only=True)` で Z = 1 の点だけを取り出し、法 m で各数とその三乗の組を列挙します。

## 整数係数の級数と数え上げ

[級数の関数](docs/elliptic.ja.md#q_series_power)は 0 次から順に `size` 個の係数を返します。既定では整数で厳密に計算します。`mod` に任意の正整数を指定すると、その剰余を求められます。負の累乗では定数項が可逆である必要があります。

`divisor_power_sums(0, size)` は正の約数の個数を求めます。[ABC172 D](../../test/atcoder/abc172d/divisor_power_sums.py) では添字を重みとした約数の個数の総和を求めます。[ABC292 C](../../test/atcoder/abc292c/divisor_power_sums.py) では和が指定された 2 つの数を、それぞれ順序付きの正整数の積で表す方法を数えます。

`sum_of_squares_series` は 0 を含む整数の組を符号と順序を区別して数えます。たとえば平方和が 25 になる 2 整数の絶対値の組は、順序を除けば (0, 5) と (3, 4) で、合計 4 + 8 通りです。`triangular_sum_series` は三角数の添字に非負整数を使います。`eta_power_series(-1, size)` は整数の分割数を求めます。

```python
from cplib.mathematics import (
    divisor_power_sums, eta_power_series, q_series_power,
    sum_of_squares_series, triangular_sum_series,
)

assert sum_of_squares_series(2, 26)[25] == 12
assert triangular_sum_series(2, 6) == [1, 2, 1, 2, 2, 0]
assert eta_power_series(-1, 11)[10] == 42
assert divisor_power_sums(1, 13)[12] == 28
assert q_series_power([1, -1], -2, 5, mod=4) == [1, 2, 3, 0, 1]
```

アイゼンシュタイン級数、モジュラー判別式、j 不変量では q = exp(2πiτ) とします。`j_invariant_series` は q·j(q) の係数を返すため、添字 0 は j の q⁻¹ の係数です。テータ級数では q = exp(πiτ) とします。

```python
from cplib.mathematics import (
    eisenstein_series, j_invariant_series, modular_discriminant_series, theta_series,
)

assert eisenstein_series(4, 4) == [1, 240, 2160, 6720]
assert modular_discriminant_series(4) == [0, 1, -24, 252]
assert j_invariant_series(4) == [1, 744, 196884, 21493760]
assert theta_series(5) == [1, 2, 0, 0, 2]
```

## 実数の楕円積分とヤコビの楕円関数

[JacobiElliptic](docs/floating.ja.md#jacobielliptic) はパラメータ m = k² を使い、角度をラジアンで指定します。振幅を省略すると完全楕円積分を求めます。長半径 a、短半径 b（a ≥ b > 0）の楕円の周長は、第二種完全楕円積分を使って倍精度で計算できます。

```python
from cplib.mathematics.floating import JacobiElliptic

a, b = 5, 3
perimeter = 4*a*JacobiElliptic(1-(b/a)**2).second()
assert abs(perimeter-25.526998863398) < 1e-12
```

## 行列演算と状態遷移

[MatrixMod](docs/matrix.ja.md#matrixmod) では任意の正の整数を法にできます。法が素数のときは [LinearAlgebraFp](docs/matrix.ja.md#linearalgebrafp) を使うと行基本変形や連立一次方程式の求解もできます。法は使用するクラスに設定し、そのクラスの全インスタンスで共有します。セグメント木を使っている間は法を変更しないでください。

[lgv](docs/matrix.ja.md#linearalgebrafplgv) では、始点 i から終点候補 j への経路数を行列の (i, j) 成分に入れます。正方行列ならすべての終点を使い、列が多いときは順序を保って終点を選ぶ各場合を合計します。頂点を共有しない経路の組を符号なしで数えるには、始点と終点の対応順が逆なら必ず経路が交わることを確認してください。[ABC216 H](../../test/atcoder/abc216h/lgv.py) では、2 台のロボットの前後関係が入れ替わるには必ず一度は同じ位置に来るので、この条件を満たします。

```python
from cplib.mathematics import LinearAlgebraFp, MatrixMod
from cplib.datastructure import SegmentTree

LinearAlgebraFp.set_mod(998244353)
a = LinearAlgebraFp(2, 2, [[0, 1], [1, 2]])
lu = a.factorize()
assert lu.solve([3, 7]) == [1, 3]
assert lu.solve_many(LinearAlgebraFp.identity(2))[0, 1] == 1
assert a.null_space() == []
assert a.rref()[1] == [0, 1]

MatrixMod.set_mod(6)
a6 = MatrixMod(2, 2, [[2, 3], [3, 2]])
assert (~a6).matvec([2, 3]) == [1, 0]

MatrixMod.set_mod(1000)
add = MatrixMod(2, 2, [[1, 3], [0, 1]])
double = MatrixMod(2, 2, [[2, 0], [0, 1]])
tree = SegmentTree(2, MatrixMod.then, MatrixMod.identity(2))
tree.build([add, double])
assert tree.prod(0, 2).matvec([4, 1]) == [14, 1]
tree.set(0, double)
assert tree.all_prod().matvec([4, 1]) == [16, 1]
assert double.pow_vec(5, [1, 1]) == [32, 1]
p, s = double.power_sum(5)
assert (p[0, 0], s[0, 0]) == (32, 31)
```

列ベクトルに L、R の順に作用させると、積は R * L になります。Aᵏv には `pow_vec(k, v)`、素数法でスカラー値 uᵀAᵏv だけが必要なら `bilinear_power(k, u, v)` を使います。`power_sum(k)` の 2 番目の戻り値は 0 乗から k−1 乗までの和で、I−A が特異でも求められます。

隣接行列の各行が始点を表すとき、[MatrixBit](docs/matrix.ja.md#matrixbit) で歩道数の偶奇と到達可能性を区別できます。[score_power](docs/matrix.ja.md#score_power) には整数の辺重みを渡し、辺がない箇所は `None` とします。以下ではいずれもちょうど 2 辺を通る歩道を扱います。多重辺は最適値なら最小値または最大値、個数なら和で集約します。

```python
from cplib.mathematics import MatrixBit, score_power

g = MatrixBit(4, 4, [[0, 1, 1, 0], [0, 0, 0, 1], [0, 0, 0, 1], [0]*4])
assert (g**2)[0, 3] == 0
assert g.boolean_power(2)[0, 3] == 1
cost = [[None, 3, -1, None], [None, None, None, 4], [None, None, None, 2], [None]*4]
assert score_power(cost, 2)[0][3] == 1
assert score_power(cost, 2, maximize=True)[0][3] == 7
```

## 多項式による状態更新

[PolynomialMap](docs/polynomial_map.ja.md#polynomialmap) に各変数の更新式を渡すと、すべての右辺を更新前の値で計算します。次の例では、x を 1 増やす前に x の二乗を s に足します。(x+1)² = x² + 2x + 1 なので、x、s、1、x² の 4 成分を保持すれば十分です。

```python
from cplib.mathematics import PolynomialMap

f = PolynomialMap(2, lambda x, s: (x+1, s+x**2))
assert f([3, 5]) == [4, 14]
plan = f.linearize()
assert plan.matrix.shape == (4, 4)
assert plan.pow_vec(10, [1, 0]) == [11, 385]
assert plan.sum_vec(10, [1, 0])[0] == 55

fib = PolynomialMap(3, lambda a, b, s: (b, a+b, s+a**3))
assert fib.linearize().pow_vec(10, [0, 1, 0]) == [55, 89, 51436]
```

`linearize()` は各基底要素に更新式を代入した結果がすべて基底の線形結合で表せるようになるまで、単項式を追加します。得られた行列はどの初期状態にも使えます。`pow_vec(k, v)` は時刻 k の状態、`sum_vec(k, v)` は時刻 0 から k−1 までの状態の和を返します。既定の方法は合成数を法とする場合も使えます。

素数を法とするときは、`span=True` で多項式全体を 1 成分として扱えます。次の例では差 x−y が変化しないため、(x−y)² の 1 成分を追加すれば十分です。

```python
f = PolynomialMap(2, lambda x, y: (x+(x-y)**2, y+(x-y)**2))
plan = f.linearize(span=True)
assert len(plan.basis) == 3
assert plan.pow_vec(10, [5, 2]) == [95, 92]
```

x → x² + 1 を繰り返し合成すると、多項式の次数は毎回 2 倍になります。小さな素数 p を法とするときは、`reduce_powers=True` で各入力値について xᵖ = x が成り立つことを利用できます。それでも n 変数では最大 pⁿ 個の単項式が必要になります。探索上限を超えた場合は項を切り捨てずに `ExpansionLimit` を送出します。

複数の更新式を合成するには、`linearize_many` で各行列の基底をそろえ、`then` で時間順に合成します。セグメント木の単位元には、同じ法で計算する `type(a.matrix).identity(len(a.basis))` を使えます。

```python
inc = PolynomialMap(2, lambda x, s: (x+1, s), mod=100)
add = PolynomialMap(2, lambda x, s: (x, s+x**2), mod=100)
a, b = PolynomialMap.linearize_many([inc, add])
assert a.matrix.then(b.matrix).matvec(a.lift([2, 0]))[:2] == [3, 9]
```

### 出力する多項式の指定と累積和

現在の状態から読み出したい多項式を `outputs` に指定します。`pow_outputs(k, v)` は時刻 k の値を、`sum_outputs(k, v)` は時刻 0 から k−1 までの和を返します。どちらも末尾に `_many` を付けると、同じ初期状態に対する複数の問い合わせで行列の二乗計算を共有できます。行列を直接扱う場合は `pow_vec_many` と `sum_vec_many` が対応します。

`outputs_only=True` を指定すると、出力に必要な多項式だけから基底を作り始めます。この場合、`pow_vec` と `sum_vec` は使えません。次の例では y の次数が増え続けても、x のべき乗和を計算できます。

```python
from cplib.mathematics import LiftedMap, PolynomialMap

f = PolynomialMap(2, lambda x, y: (x+1, y*y+1), mod=2**32)
plan = f.linearize(outputs=lambda x, y: (x**2, x**3), outputs_only=True)
assert plan.pow_outputs(2, [1, 7]) == [9, 27]
assert plan.sum_outputs_many([3, 0, 2], [1, 7]) == [[14, 36], [0, 0], [5, 9]]
```

各ステップで独立に分岐する場合は、同じ `linearize_many` の呼び出しで得た遷移、または同じ `PolynomialAction` から作った遷移を `LiftedMap.weighted_sum` でまとめます。経路の重みは、通った分岐の重みの積です。初期状態に複数の候補がある場合は、各候補を個別に `lift` してからベクトルを足します。

```python
stay, inc = PolynomialMap.linearize_many(
    [PolynomialMap(1, lambda x: x), PolynomialMap(1, lambda x: x+1)],
    outputs=lambda x: x*x,
)
walk = LiftedMap.weighted_sum([stay, inc], [2, 1])
assert walk.pow_outputs(2, [0]) == [8]
```

### パラメータ付きの更新と区間和

更新式の引数は状態変数、パラメータの順に並べます。`compile_action` はパラメータの全ての値に共通する基底を作ります。値を固定して更新を繰り返す場合は `bind`、半開区間を一括更新する場合は `segment_tree` を使います。木では、各要素から読み出した出力の区間和を計算します。基底に定数 1 があれば、その区間和は指定した法での区間長になります。

```python
from cplib.mathematics import PolynomialMap

f = PolynomialMap(2, lambda a, b, u, v: (a+u, b+v), parameters=2)
action = f.compile_action(outputs=lambda a, b: a*b, outputs_only=True)
assert action.bind([1, 2]).pow_outputs(3, [2, 4]) == [50]

tree = action.segment_tree([(1, 3), (2, 4)], composition=lambda f, g: (f[0]+g[0], f[1]+g[1]))
tree.range_apply(0, 2, (1, 0))
tree.range_apply(1, 2, (0, 2))
assert tree.prod(0, 2) == [24]
```

既定では更新行列を合成します。更新を合成しても同じ形式で表せる場合は、`composition(new, old)` を渡すとパラメータだけを保持できます。返すパラメータは old を適用してから new を適用した結果に対応させてください。

### 一つの初期状態から軌道をたどる

短い周期がある場合は、`orbit` で初期状態から訪れた状態を記録できます。`StateOrbit` には、次の状態ベクトルが一意に決まる更新関数を直接渡すこともできます。累積和は、正の法を指定しない限り整数のまま計算します。記録する異なる状態数の上限は既定で 100000 です。

```python
from cplib.mathematics import PolynomialMap

orbit = PolynomialMap(1, lambda x: x*x, 1001).orbit([2])
assert orbit.sum_vec(6) == [1369]
assert orbit.sum_vec(6, mod=1001) == [368]
```

### AtCoder の使用例

| 使用例 | 主な操作 |
| --- | --- |
| [ABC293 E](../../test/atcoder/abc293e/polynomial_map.py) | 合成数を法とする等比数列の和 |
| [ABC357 D](../../test/atcoder/abc357d/polynomial_map.py) | アフィン変換の反復 |
| [ABC129 F](../../test/atcoder/abc129f/polynomial_map.py) | 桁数ごとに倍率を固定 |
| [ABC200 F](../../test/atcoder/abc200f/polynomial_map.py) | 二次式を含む更新の分岐を合算 |
| [ABC357 F](../../test/atcoder/abc357f/polynomial_map.py) | 区間加算後の積の和 |
| [ABC179 E](../../test/atcoder/abc179e/polynomial_map.py) | 軌道上の剰余を整数として集計 |

## DP で先頭の数項を計算し、漸化式で第 k 項を求める

以下の関数は `cplib.mathematics` からインポートできます。添字は 0 始まりです。漸化式や多項式を推定する関数は、`FormalPowerSeriesMod` に設定した素数（既定値は 998244353）を法として計算します。`find_affine_cycle` は通常の整数ベクトルを扱います。

[coefficient_of_rational_polynomial](docs/polynomial.ja.md#coefficient_of_rational_polynomial) の `free_bits` は、添字 `k` のビットのうち 1 から 0 に変えてもよいものを表します。例えば `k=5, free_bits=5` なら、5 は 2 進数で 101 なので、000、001、100、101 に対応する 0、1、4、5 次の係数を足します。[ABC300 Ex](../../test/atcoder/abc300ex/bostan_mori.py) に使用例があります。

```python
from cplib.mathematics import extrapolate_linear_recurrence

def counts():
    # Binary strings without adjacent ones, grouped by the final bit.
    zero, one = 1, 0
    while True:
        yield zero + one
        zero, one = (zero + one) % 998244353, zero

assert extrapolate_linear_recurrence(counts(), 20, order_bound=2) == 17711
```

D 個の状態を持つ DP で、遷移と出力がそれぞれ固定の線形写像で表せるとします。ケーリー・ハミルトンの定理により、出力の数列は階数が高々 D の線形漸化式を満たします。ジェネレータと階数の上限 D を渡すと、階数 d の漸化式を推定するために読み取る項数は最大 D+d です。残差も同じ D 階の漸化式に従うため、残差が D 回連続で 0 になれば、それ以降も 0 と分かります。先に目的の項に到達した場合はそこで読み取りを終え、残りの項は検査しません。

リストなどの `Sequence` を渡すと、目的の項が含まれていればその値を直接返します。外挿が必要な場合は、指定した階数の上限を満たす漸化式が与えられたすべての項と整合するかを調べます。階数の上限が証明されていなければ、先頭の有限個の項から求めた結果は予測にすぎません。

- [ABC204 F](../../test/atcoder/abc204f/recurrence.py) では、列の境界の状態をビットマスクで表し、1 列ずつ処理します。[ABC305 G](../../test/atcoder/abc305g/recurrence.py) では、短い接尾辞を状態として保持します。初期状態は空文字列です。
- [ABC198 F](../../test/atcoder/abc198f/quasipolynomial.py) では、硬貨の組合せを数える DP で数列の先頭部分を求め、その結果から剰余類ごとに多項式を推定します。数列全体を 1 つの多項式で表したい場合は、`find_quasipolynomial` で周期の上限を 1 にします。

## 文字列や桁列から線形 DP を復元する

`find_weighted_automaton` は空文字列を含む指定長以下の全ての文字列について答えを求めます。文字が 2 種類以上の場合、呼び出し回数は長さに対して指数的に増えます。接頭辞 p と接尾辞 q に対して f(pq) を並べた行列から正則な部分行列 H を選びます。接頭辞を基底とすると、文字 c の遷移行列は f(pcq) を並べた行列に右から H の逆行列を掛けたものです。復元した結果を全ての観測値と照合します。

```python
from cplib.mathematics import find_regular_sequence, find_weighted_automaton

machine = find_weighted_automaton(lambda s: s.count('a'), 'ab', 3)
assert machine is not None and machine.dimension == 2
assert machine.evaluate_repeated('aba', 100) == 200
digits = find_regular_sequence([n.bit_count() for n in range(64)])
assert digits is not None and digits.evaluate_index(2**100 - 1) == 100
```

H の階数は真の次元の下界です。証明済みの上界に達すれば正しさを保証できます。[ABC138 F](../../test/atcoder/abc138f/weighted_automaton.py) では上下限のビットを対にして読み、[ABC200 F](../../test/atcoder/abc200f/weighted_automaton.py) では文字列に対応する行列積の累乗を求めます。[ABC246 Ex](../../test/atcoder/abc246h/weighted_automaton.py) ではセグメント木で行列積を管理します。[AGC027 E](../../test/atcoder/agc027e/weighted_automaton.py) は全探索の結果から経験的に推測する例です。

### 有限アルファベット

`"ab"` のような文字列を指定すると、愚直解には文字列が渡されます。リスト、集合、ジェネレーターなど、ハッシュ可能な要素からなる有限のイテラブルを指定すると、愚直解には `()` から始まるタプルが渡されます。重複する要素は初出順にまとめます。`evaluate_index` で数字の順序が重要な場合は、順序の決まったアルファベットを使ってください。評価時には任意のイテラブルを渡せます。

```python
from itertools import product
from cplib.mathematics import find_weighted_automaton

sums = find_weighted_automaton(sum, [1, 3, 5, 7], 3)
assert sums is not None and sums.evaluate([7, 1, 3]) == 11

def differences(pairs):
    return sum(x != y for x, y in pairs)

bits = find_weighted_automaton(differences, product(range(2), range(2)), 3)
assert bits is not None and bits.evaluate(zip([0, 1], [1, 1])) == 1
```

max-plus と多項式を状態に持つDPでも同じ規則を使います。後置記法の木では、`leaves` と `operations` が両方とも文字列なら文字列、それ以外ならタプルを使います。葉と演算は異なるラベルを使ってください。

## 木DP、最適値、多項式を状態に持つDP

[自動 DP](https://scrapbox.io/ecotteaCP/自動_DP) の手法を、愚直解の出力に応じて次のように使い分けます。

| 愚直解の出力 | 手法 | 実装例 |
| --- | --- | --- |
| 根付き木に対するスカラー値 | [双線形写像のテンソル](docs/structured_automaton.ja.md#find_tree_automaton) | [ABC149 F](../../test/atcoder/abc149f/tree_automaton.py) |
| 整数の最適値または `None` | [max-plus 遷移](docs/structured_automaton.ja.md#find_max_plus_automaton) | [ABC155 E](../../test/atcoder/abc155e/max_plus.py) |
| サイズの昇順に並べた個数の列 | [多項式行列](docs/structured_automaton.ja.md#find_fps_automaton) | [ABC248 F](../../test/atcoder/abc248f/fps_automaton.py) |

```python
from cplib.mathematics import find_tree_automaton, find_fps_automaton

tree = find_tree_automaton(lambda t: t.count("x"))
leaf = tree.leaves["x"]
assert tree.output(tree.combine(leaf, leaf)) == tree.evaluate("xx*") == 2

# Each letter multiplies the current monomial by x.
series = find_fps_automaton(lambda w: [0]*len(w) + [1], "a")
assert series.evaluate_repeated("a", 3) == [0, 0, 0, 1]
```

根付き木の `tree_format` には `"adjacency"`、`"edges"`、`"parent"` を指定できます。内部では葉が頂点を 1 つ作り、結合演算が右の根を左の根の末尾の子として追加します。頂点ラベルの候補は `leaves`、辺ラベルの候補は `operations` に渡します。頂点が複数種類なら愚直解は `naive(tree, labels)` と書きます。辺が複数種類なら各辺にラベルを付けます。3 形式の書き方や子の順序、頂点番号、根の指定方法は[木の入力例](../tools/README.ja.md)を参照してください。

木DPでは、穴が1つある木の各パターンに部分木を埋め込み、その答えを1行に並べます。基底となる d 行を選び、基底の部分木を2つ結合した結果をそれぞれ d 個の座標で表すと、遷移テンソルが得られます。真のDPがこの体上で高々 d 次元なら、これらの観測で状態を区別でき、双線形性からすべての結合が定まります。葉と演算が各1種類でも、列挙数はカタラン数に従って増えます。

max-plus では、どの接尾辞でも目標値を超えない範囲で、各接頭辞の行にできるだけ大きな定数を足します。各列の最大値が目標値に一致する場合に遷移を採用し、学習例で不要な辺を削除します。到達不能は `None` で表し、最小化では有限のコストの符号を反転します。

多項式を状態に持つDPでは、各接尾辞に対する全係数を1行に並べます。x のべき乗を掛けて係数をずらすことで、多項式の各成分をスカラーの連立一次方程式で求めます。学習時には多項式の全係数を与え、評価時は x**precision を法として打ち切れます。この探索と max-plus の探索では、表現を見落としたり学習例だけに合う遷移が得られたりするので、[auto_dp](../tools/docs/auto_dp.ja.md) で長い入力を検算してください。

## 数値を重みとする DP

[`find_polynomial_transition`](docs/weighted_automaton.ja.md#find_polynomial_transition) は異なる h+1 個の重みについて共通の状態基底を求め、行列の各成分を補間します。ほかの重みを固定すると、各位置の重みについて次数が h 以下である必要があります。補間に使わなかった重みでも検算してください。[ABC224 F](../../test/atcoder/abc224f/polynomial_transition.py) では 2 種類の数字から全ての数字の遷移を求めます。重みが連続する整数の場合は、FPS の法を合わせて `evaluate_progression` を使えます。

### 重み付きの多項式状態とべき乗の和

[find_weighted_fps_automaton](docs/structured_automaton.ja.md#find_weighted_fps_automaton) は (記号, 重み) の組に対する遷移を復元します。重みに関する次数と出力の添字を表す変数に関する次数には別々の上限を指定します。共通の標本点で学習し、別の重みで補間結果を検算してください。

[ABC481 G](../../test/atcoder/abc481g/weighted_fps.py) では候補を1つ固定し、その順位分布を学習します。他のパンケーキごとに、2つの選択肢のうち固定した候補に先行する個数を重みとします。得られる因子は 2、1+x、2x の3種類です。端点をソートすると指数の変化が小さくなるため、[sum_polynomial_powers](docs/power_sum.ja.md#sum_polynomial_powers) と NTT で全候補の寄与を O(N log² N) 時間で集計できます。c x^p (1+x)^q の和には [sum_shifted_binomials](docs/power_sum.ja.md#sum_shifted_binomials) が使えます。どちらも現在の FPS の法を使います。

1 状態の FPS モデルでは `factors(symbols)` が遷移の多項式を返します。各記号の出現回数で指定した列の出力を定数倍して足し合わせるには `sum_products(symbols, terms)` を使います。各列には終端の多項式が 1 回掛かります。[order_statistic_terms](docs/power_sum.ja.md#order_statistic_terms) は各行の選択肢数が等しいとき、候補を昇順に走査してこの出現回数を作ります。[sum_order_statistics](docs/power_sum.ja.md#sum_order_statistics) では、各行の選択が独立なら任意の得点関数に対する全順位の得点和を直接計算できます。

## 状態の各成分が同じだけ増える周期を見つけて計算を省く

`find_affine_cycle` は、現在の状態ベクトル v から次の状態が一意に決まり、すべての成分に同じ値 c を足しても `T(v + c) = T(v) + c` が成り立つときに使えます。各成分から先頭の成分を引いたベクトルが初めて重複した時点で、周期と 1 周期あたりの共通の増分が決まります。スコアだけが一致しても周期は確定できません。

- [AGC036 B](../../test/atcoder/agc036b/affine_cycle.py) では、スタックが空になる位置から、次に空になる位置まで一気に進みます。1 周期で、読み取り位置と現在のブロックの先頭位置は同じだけ進みます。両者の差は N 個の添字の置換に従って変化するため、調べる状態は最大 N+1 個です。1 周期に読み進める要素数が分かれば、複数の周期をまとめて飛ばせます。全体の時間計算量と空間計算量はいずれも O(N) です。
- [ABC358 G](../../test/atcoder/abc358g/affine_cycle.py) では、各マスに到達したときの最高得点を記録します。あるターンで全マスの得点が同じだけ増えれば、その後も毎ターン同じだけ増えます。残りのターン数は `cycle.reduce` で飛ばせます。この最適化を使わなくても、V 個のマスがあるとき、V-1 手の後は同じ場所にとどまる最適な歩き方が存在します。隣り合うベクトルだけを調べる方法は、調べたベクトルの個数を L とすると O(V) の空間と O(V L) の時間がかかります。

## 数列や母関数が満たす多項式の関係式を推定する

```python
from cplib.mathematics import (
    evaluate_polynomial_recurrence, find_polynomial_recurrence,
    find_algebraic_generating_function,
)

# Catalan numbers from a quadratic DP.
a = [1]
for n in range(12):
    a.append(sum(a[i] * a[n-i] for i in range(n+1)))
coef = find_polynomial_recurrence(a, max_order=2, max_degree=1)
assert coef == [[998244351, 998244349], [2, 1]]
assert evaluate_polynomial_recurrence(coef, [1], 15) == 9694845
assert find_algebraic_generating_function(a, 2, 1) == [[1], [998244352], [0, 1]]
```

多項式の係数は昇べき順に並べます。1 つ目の推定結果は `(n+2) a[n+1] = (4n+2) a[n]`、2 つ目は与えた精度まで `1 - F(x) + x F(x)^2 = 0` が成り立つことを意味します。`find_sequence_relation` は長さの等しい複数の数列が満たす多項式の関係式を探します。これらの関数は、方程式の数が未知数の数以上になるように同次連立方程式を立てて解き、関係式が見つからなければ `None` を返します。代数的関係 P(x,y) を推定する際、因子 x や、F が定数でない場合の因子 y-F(0) があると、誤差の現れる次数がサンプルの範囲を超えて誤りを見落とすことがあります。そのような候補は除外します。外挿に使う前に、得られた関係の正しさを別途証明してください。

AtCoder の 2 つの例では、DP で求めた先頭の数項から漸化式を推定し、目的の項を求める前にその妥当性を確認しています。

- [ARC145 C](../../test/atcoder/arc145c/holonomic.py) では、組の数が 0 から 6 の場合について、条件を満たす並べ方を DP で数えます。各組の 1 個目を選んだ回数と 2 個目を選んだ回数を状態とします。隣り合う項の比から、係数が二次式の 1 階漸化式が正しいことを確認できます。
- [ABC222 H](../../test/atcoder/abc222h/holonomic.py) では、サイズ 23 までの二分木を数えます。母関数を残差に代入して分母を払うと、次数が最大 23 の多項式になります。24 個のサンプルから、係数が三次式の 3 階漸化式が正しいことを確認できます。

ほかの 2 つの例では、推定した多項式を直接使います。

- [ABC222 H の代数的解法](../../test/atcoder/abc222h/algebraic.py) では、サイズごとに二分木の個数を並べた数列の先頭 10 項に `find_algebraic_generating_function` を使います。方程式 T = x H(T) から多項式 H を取り出し、ラグランジュの反転公式で H の N 乗の N-1 次係数を求めて N で割ります。このべき乗を微分すると、係数が一次式の漸化式が得られ、O(sqrt(N) log(N+1)) 時間で評価できます。
- [ABC290 F](../../test/atcoder/abc290f/sequence_relation.py) では、N = 2 から 7 までの次数列を列挙します。m = N-2 とし、次数列の個数を C(m)、各次数列に対して取り得る最大直径の総和を D(m) とします。`find_sequence_relation` で関係式 P(m) C(m) + Q(m) D(m) = 0 を推定します。m が大きいときの C(m) は重複組合せで求めます。各クエリに必要な Q(m) の逆元をまとめて計算すれば、T 個のクエリを合計 O(max(N) + T) 時間で処理できます。

## 方程式から漸化式の成立を証明する

[`algebraic_to_recurrence`](docs/algebraic.ja.md#algebraic_to_recurrence) は P(x,F)=0 の単純根に対応する分枝を扱います。P(0,F(0))=0 を満たし、その点で F に関する偏微分が非零となる F(0) を渡してください。ニュートン法で、探索範囲内の漸化式の成立を証明するために十分な項数を生成します。

```python
from cplib.mathematics import algebraic_to_recurrence, evaluate_polynomial_recurrence

equation = [[1], [-1], [0, 1]]  # 1 - F + x F² = 0
coef = algebraic_to_recurrence(equation, 1)
assert coef is not None
assert evaluate_polynomial_recurrence(coef, [1], 10) == 16796
```

P の x と F に関する次数を (h,m)、漸化式の階数を d、係数の次数を r とし、e = max(0,2r-1) とおきます。微分で生じる分母を払うと残差の次数は高々 (d+eh, 1+e(m-1)) です。分枝に対応する因子との終結式の x に関する次数は高々 m(d+eh)+h(1+e(m-1)) です。この上界を超える次数まで残差が消えれば恒等式が成立します。[ABC222 H](../../test/atcoder/abc222h/certified.py) では方程式を直接使います。推測した方程式には別途その根拠が必要です。

[`find_hypergeometric_ratio`](docs/known_sequences.ja.md#find_hypergeometric_ratio) は隣接項の比を有理関数として推測します。[ARC145 C](../../test/atcoder/arc145c/holonomic.py) では既知の比を代入して分母を払い、漸化式を検証します。[ABC290 F](../../test/atcoder/abc290f/known_sequence.py) ではカタラン数に掛ける有理関数を推測します。既知数列の式は現在の FPS の法で計算します。別の式で数列を定義できる場合も、使用する漸化式の分母が 0 になると計算を続けられません。

## 多項式行列の積を直接使う

[ABC266 G](../../test/atcoder/abc266g/matrix_product.py) では `polynomial_matrix_product` を使って包除原理の項を合計します。`T[i+1] / T[i] = p(i) / q(i)` のとき、部分和と現在の項を並べた列ベクトルに、各ステップで `[[q(i), p(i)], [0, p(i)]]` を掛けます。積の左上成分が分母の積になるため、最後に 1 回割るだけで済みます。各 q(i) は逆元を持つ必要があります。同じ関数で各階乗を 1×1 行列の積として計算できます。L = R + G + B の例は、法を 998244353 とすると O(sqrt(L) log(L+1)) 時間、O(sqrt(L)) 空間で処理します。

`evaluate_polynomial_recurrence` は `polynomial_matrix_product` を使い、多項式を成分とするコンパニオン行列の積をブロックごとに求めます。漸化式の階数と多項式の次数が固定で、NTT が必要な変換長に対応していれば、計算量は添字の平方根に対して準線形です。現在の法で扱える変換長が足りない場合、次数が高く係数が密な多項式の補間には CRT 畳み込みを使えます。二次時間の演算に切り替わると、全体の計算量が添字に対して線形になることがあります。最高階の項の係数多項式が n で 0 になると除算できません。階数 d の漸化式では、添字 n+d までの項を与えることで、その次から計算を再開できます。

## 形式的冪級数で使う法の条件

`FormalPowerSeriesMod.set_mod(m)` には任意の整数 `m >= 2` を指定できます。法が合成数でも、加算、減算、乗算、微分、非負整数乗、級数の合成が可能です。級数の除算（`/`）と逆元の計算（`~f`）では、分母の定数項が `m` と互いに素である必要があります。多項式の商と余り（`//`、`%`、`divmod_poly`）を求める場合は、除数の最高次係数が `m` と互いに素である必要があります。多項式の除数が零多項式の場合や、級数の分母の定数項が 0 の場合は `ZeroDivisionError` が発生します。逆元を求める係数が 0 以外で逆元を持たない場合は `ValueError` が発生します。空でない級数の合成逆関数を求めるには、定数項が 0 で、一次の係数が `m` と互いに素である必要があります。`m` が奇数の合成数の場合、`sqrt` は定数項が 1 と合同な級数に対して、定数項が 1 の平方根を返します。積分、`log`、`exp`、多項式の最大公約数の計算には、現在のところ法が素数である必要があります。

## API リファレンス

### [`algebraic.py`](docs/algebraic.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`algebraic_series_prefix`](docs/algebraic.ja.md#algebraic_series_prefix) | function | P(0,y) の単純根から P(x,F)=0 の解の先頭 count 項を求めます。 |
| [`verify_algebraic_recurrence`](docs/algebraic.ja.md#verify_algebraic_recurrence) | function | 指定した単純根に対応する分枝で多項式係数線形漸化式の成否を判定します。 |
| [`algebraic_to_recurrence`](docs/algebraic.ja.md#algebraic_to_recurrence) | function | 単純根に対応する分枝から成立を証明できる多項式係数線形漸化式を導きます。探索範囲で見つからない場合は None を返します。 |

### [`arithmetic.py`](docs/arithmetic.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`GaussianInteger`](docs/arithmetic.ja.md#gaussianinteger) | class | ガウス整数 ``real + imag * i``。 |
| [`NimProduct64`](docs/arithmetic.ja.md#nimproduct64) | class | 符号なし 64 ビット整数のニム積を計算します。 |
| [`two_square_sum`](docs/arithmetic.ja.md#two_square_sum) | function | ``n`` を 2 つの平方数の和として表す方法をすべて列挙します。 |
| [`linear_indeterminate_equation`](docs/arithmetic.ja.md#linear_indeterminate_equation) | function | 一次不定方程式 ax + by = c を解きます。 |
| [`linear_indeterminate_equation_min_abs_sum`](docs/arithmetic.ja.md#linear_indeterminate_equation_min_abs_sum) | function | ``a * x + b * y = c`` を解き、``abs(x) + abs(y)`` を最小化します。 |
| [`linear_indeterminate_equation_with_limits`](docs/arithmetic.ja.md#linear_indeterminate_equation_with_limits) | function | 解に制約を設けて、一次不定方程式 ax + by = c を解きます。 |
| [`linear_congruence`](docs/arithmetic.ja.md#linear_congruence) | function | 一次合同式 a * x ≡ b (mod m) を解きます。 |
| [`DivisibilityTable`](docs/arithmetic.ja.md#divisibilitytable) | class | limit 以下の正整数の出現頻度を管理します。既定の上限は入力の最大値です。 |
| [`divisor_sum`](docs/arithmetic.ja.md#divisor_sum) | function | 各正の添字の約数にわたって成分を合計します。添字 0 の成分は保持します。 |
| [`multiple_sum`](docs/arithmetic.ja.md#multiple_sum) | function | 各正の添字の倍数にわたって成分を合計します。添字 0 の成分は保持します。 |
| [`divisor_max`](docs/arithmetic.ja.md#divisor_max) | function | 各正の添字の約数に対応する成分の最大値を求めます。添字 0 の成分は保持します。 |
| [`multiple_max`](docs/arithmetic.ja.md#multiple_max) | function | 各正の添字の倍数に対応する成分の最大値を求めます。添字 0 の成分は保持します。 |
| [`coprime_candidates`](docs/arithmetic.ja.md#coprime_candidates) | function | すべての入力値と互いに素な limit 以下の正整数を列挙します。 |
| [`GcdConvolution`](docs/arithmetic.ja.md#gcdconvolution) | class | 最大公約数（GCD）畳み込みを計算するクラス。 |
| [`LcmConvolution`](docs/arithmetic.ja.md#lcmconvolution) | class | 最小公倍数（LCM）畳み込みを計算するクラス。 |
| [`QuadraticInteger`](docs/arithmetic.ja.md#quadraticinteger) | class | 環 Z[√D] の元 a + b√D を表します。負の D にも対応します。 |
| [`PellEquation`](docs/arithmetic.ja.md#pellequation) | class | 平方数でない正整数 D に対する x² - D y² = ±1 の正の解を扱います。 |
| [`PlaneConic`](docs/arithmetic.ja.md#planeconic) | class | 整数係数の二次曲線 ax² + bxy + cy² + dx + ey + f = 0 を表します。 |
| [`BinaryQuadraticForm`](docs/arithmetic.ja.md#binaryquadraticform) | class | 判別式 b² - 4ac の整数係数二元二次形式 ax² + bxy + cy² を表します。 |
| [`pythagorean_triples`](docs/arithmetic.ja.md#pythagorean_triples) | function | a < b < c <= limit を満たす正のピタゴラス数を順に返します。倍数も含められます。 |
| [`DivisorLattice`](docs/arithmetic.ja.md#divisorlattice) | class | 指定した整数の正の約数上でゼータ変換とメビウス変換を行います。 |
| [`EisensteinInteger`](docs/arithmetic.ja.md#eisensteininteger) | class | ω² + ω + 1 = 0 を満たす ω を用いてアイゼンシュタイン整数 a + bω を表します。 |
| [`NumericalSemigroup`](docs/arithmetic.ja.md#numericalsemigroup) | class | 正の生成元を非負整数個ずつ足して作れる値を、0 も含めて扱います。 |
| [`reduced_forms`](docs/arithmetic.ja.md#reduced_forms) | function | 指定した負の判別式を持つ正定値二次形式の簡約形を順に返します。 |
| [`linear_lattice_sums`](docs/arithmetic.ja.md#linear_lattice_sums) | function | 正の a, b に対し、x,y >= 0 かつ ax+by <= c を満たす整数組の個数、x の総和、y の総和を返します。 |
| [`ramanujan_sum`](docs/arithmetic.ja.md#ramanujan_sum) | function | 法 q の既約剰余類にわたるラマヌジャン和 c_q(n) を整数で求めます。 |
| [`DirichletCharacter`](docs/arithmetic.ja.md#dirichletcharacter) | class | 剰余類ごとの値を指定し、周期的な乗法的指標を厳密に扱います。 |

### [`bigint.py`](docs/bigint.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`BigInt`](docs/bigint.ja.md#bigint) | class | 任意精度整数の実装。 |
| [`BigIntHex`](docs/bigint.ja.md#biginthex) | class | 16 進表現を使う任意精度整数の実装。 |

### [`bit.py`](docs/bit.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`sum_of_all_pairs_of_xor`](docs/bit.ja.md#sum_of_all_pairs_of_xor) | function | すべての添字の組 `i < j` について、`arr[i]` と `arr[j]` の XOR を合計します。 |
| [`popcount`](docs/bit.ja.md#popcount) | function | 下位 32 ビットに含まれる 1 の個数を数えます。 |
| [`bit_reverse`](docs/bit.ja.md#bit_reverse) | function | 下位 32 ビットの並びを逆順にします。 |
| [`tzcount`](docs/bit.ja.md#tzcount) | function | 下位 32 ビットを最下位から見て、0 が何個続くかを数えます。 |
| [`lzcount`](docs/bit.ja.md#lzcount) | function | 下位 32 ビットを最上位から見て、0 が何個続くかを数えます。 |
| [`rmbit`](docs/bit.ja.md#rmbit) | function | Python の整数ビット演算で、最下位の 1 のビットだけを取り出します。 |
| [`lmbit`](docs/bit.ja.md#lmbit) | function | 下位 32 ビットのうち、最も上位にある 1 のビットだけを残します。 |
| [`filllower`](docs/bit.ja.md#filllower) | function | 下位 32 ビットのうち、最も上位にある 1 から最下位ビットまでをすべて 1 にします。 |
| [`fillupper`](docs/bit.ja.md#fillupper) | function | 下位 32 ビットのうち、最も下位にある 1 から最上位ビットまでをすべて 1 にします。 |
| [`XorBasis`](docs/bit.ja.md#xorbasis) | class | 非負整数の XOR で生成される線形空間を管理します。 |

### [`coding.py`](docs/coding.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`ReedSolomon`](docs/coding.ja.md#reedsolomon) | class | 2 元体の拡大体上の多項式の評価値を使う Reed–Solomon 符号です。 |

### [`combinatorics.py`](docs/combinatorics.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`enumerate_partition_number`](docs/combinatorics.ja.md#enumerate_partition_number) | function | 五角数定理を使って 0 から n までの分割数を計算します。 |
| [`enumerate_stirling_number_first`](docs/combinatorics.ja.md#enumerate_stirling_number_first) | function | 第一種スターリング数を列挙します。 |
| [`enumerate_stirling_number_second`](docs/combinatorics.ja.md#enumerate_stirling_number_second) | function | 第二種スターリング数を列挙します。 |
| [`enumerate_bell_number`](docs/combinatorics.ja.md#enumerate_bell_number) | function | B(0) から B(n) までのベル数を列挙します。 |
| [`enumerate_bernoulli_number`](docs/combinatorics.ja.md#enumerate_bernoulli_number) | function | B₀ から Bₙ までのベルヌーイ数を列挙します。 |
| [`count_four_sum`](docs/combinatorics.ja.md#count_four_sum) | function | 各リストから 1 要素ずつ選び、合計が ``target`` となる 4 つ組の個数を数えます。 |
| [`count_subset_sums_with_size_in_range`](docs/combinatorics.ja.md#count_subset_sums_with_size_in_range) | function | 和が閉区間内にある、固定サイズの部分集合の個数を数えます。 |
| [`TwelvefoldWay`](docs/combinatorics.ja.md#twelvefoldway) | class | 十二相のいずれかの条件で、ボールを箱に分配する方法の数を求めます。 |
| [`enumerate_montmort_number`](docs/combinatorics.ja.md#enumerate_montmort_number) | function | ``mod`` を法とするモンモール数を列挙します。 |
| [`count_all_subset_sums`](docs/combinatorics.ja.md#count_all_subset_sums) | function | 合計が 0 から target までの各値となる部分集合の個数を数えます。 |
| [`necklace_count`](docs/combinatorics.ja.md#necklace_count) | function | 長さ n の彩色を回転で同一視して数えます。任意の正の法を指定できます。 |
| [`bracelet_count`](docs/combinatorics.ja.md#bracelet_count) | function | 長さ n の彩色を回転と反転で同一視して数えます。 |
| [`enumerate_cycle_types`](docs/combinatorics.ja.md#enumerate_cycle_types) | function | n 要素の置換の巡回型を、長さの昇順の組と正確な個数のペアで列挙します。 |
| [`cycle_index`](docs/combinatorics.ja.md#cycle_index) | function | 指定された置換群の巡回型ごとの比率を求めます。群の閉性は検査しません。 |
| [`restricted_partition`](docs/combinatorics.ja.md#restricted_partition) | function | 指定した正整数を何回でも使って n を作る順序なしの分割数を求めます。 |

### [`convolution.py`](docs/convolution.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`ConvolutionMod`](docs/convolution.ja.md#convolutionmod) | class | NTT 形式の FFT を用いて、素数を法とする畳み込みを計算します。 |
| [`RelaxedConvolutionMod`](docs/convolution.ja.md#relaxedconvolutionmod) | class | 係数を 1 組ずつ受け取り、素数を法とする畳み込みをオンラインで計算します。 |
| [`SemiRelaxedConvolutionMod`](docs/convolution.ja.md#semirelaxedconvolutionmod) | class | 素数を法として、逐次入力される係数と固定列の畳み込みを計算します。 |
| [`set_convolution_mod`](docs/convolution.ja.md#set_convolution_mod) | function | 素数法から原始根を求めて ConvolutionMod を設定します。 |
| [`ConvolutionLargeIntegers`](docs/convolution.ja.md#convolutionlargeintegers) | class | 複数の法による CRT 再構成を用いた大きな整数の畳み込み。 |
| [`Convolution64bit`](docs/convolution.ja.md#convolution64bit) | class | Garner 法による復元を使う、``2**64`` を法とする畳み込み。 |
| [`AdditiveFFT`](docs/convolution.ja.md#additivefft) | class | 評価点の個数が 2 の冪である場合に使える、再利用可能な加法 FFT です。 |
| [`ConvolutionBinaryField64`](docs/convolution.ja.md#convolutionbinaryfield64) | class | ``F_2[x] / (x^64 + x^4 + x^3 + x + 1)`` 上の畳み込み。 |
| [`CorrelationScores`](docs/convolution.ja.md#correlationscores) | class | 開始位置順の正確な得点列と、選んだ手法および内積列の計算回数。 |
| [`cross_correlation`](docs/convolution.ja.md#cross_correlation) | function | ハッシュ可能な記号列で、パターン全体が収まる各位置 i の score(text[i+j], pattern[j]) を j について合計します。 |

### [`elliptic.py`](docs/elliptic.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`EllipticCurve`](docs/elliptic.ja.md#ellipticcurve) | class | 素体または 2 元体の拡大体上の非特異なワイエルシュトラス形の楕円曲線です。 |
| [`IntegralEllipticCurve`](docs/elliptic.ja.md#integralellipticcurve) | class | 整数係数のワイエルシュトラス方程式で与えられた有理数体上の楕円曲線です。 |
| [`FermatCubic`](docs/elliptic.ja.md#fermatcubic) | class | 2 つの立方数の和または差で表される方程式と整数係数の楕円曲線の間で点を変換します。 |
| [`PlaneCubic`](docs/elliptic.ja.md#planecubic) | class | 整数係数を総次数の高い項から指定する平面三次曲線です。 |
| [`BinaryQuartic`](docs/elliptic.ja.md#binaryquartic) | class | 二元四次形式を使った二重被覆 y² = ax⁴ + bx³z + cx²z² + dxz³ + ez⁴ です。 |
| [`WeierstrassTransform`](docs/elliptic.ja.md#weierstrasstransform) | class | 基点を持つ三次曲線または四次曲線と IntegralEllipticCurve の間の厳密な双方向変換です。 |
| [`q_series_power`](docs/elliptic.ja.md#q_series_power) | function | 整数係数の級数を整数乗し、size 次未満の係数を返します。 |
| [`divisor_power_sums`](docs/elliptic.ja.md#divisor_power_sums) | function | 各添字の正の約数 d について `d**power` の総和を返します。 |
| [`eisenstein_series`](docs/elliptic.ja.md#eisenstein_series) | function | 重さ 2、4、6、8、10、14 の正規化したアイゼンシュタイン級数の係数を返します。 |
| [`theta_series`](docs/elliptic.ja.md#theta_series) | function | 引数 0 での θ₃、または符号が交互に変わる θ₄ の係数を size-1 次まで返します。 |
| [`sum_of_squares_series`](docs/elliptic.ja.md#sum_of_squares_series) | function | size 未満の各添字について、その値を平方和とする整数 k 個の順序付きの組を数えます。 |
| [`triangular_sum_series`](docs/elliptic.ja.md#triangular_sum_series) | function | 各添字について、`x*(x+1)//2` の総和がその値になる非負整数 k 個の順序付きの組を数えます。 |
| [`eta_power_series`](docs/elliptic.ja.md#eta_power_series) | function | 正整数 n にわたる `(1-q^n)^exponent` の積の係数を返します。 |
| [`modular_discriminant_series`](docs/elliptic.ja.md#modular_discriminant_series) | function | モジュラー判別式 Δ の整数係数を 0 次から順に返します。 |
| [`j_invariant_series`](docs/elliptic.ja.md#j_invariant_series) | function | q·j(q) の係数を返します。添字 i は j の i−1 次の係数に対応します。 |
| [`sum_of_squares_count`](docs/elliptic.ja.md#sum_of_squares_count) | function | k が 2、3、4、8 のとき、符号と順序を区別して n を k 個の平方数の和で表す方法を数えます。 |

### [`factorial.py`](docs/factorial.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`FactorialMod`](docs/factorial.ja.md#factorialmod) | class | 法演算で階乗、順列、組合せを計算するクラス。 |
| [`QFactorialMod`](docs/factorial.ja.md#qfactorialmod) | class | q 階乗とガウスの二項係数を mod を法として前計算します。 |
| [`LargeFactorialMod`](docs/factorial.ja.md#largefactorialmod) | class | 階乗表全体を作らずに、素数を法とする大きな階乗を計算します。 |
| [`PowMod`](docs/factorial.ja.md#powmod) | class | 固定した底の冪を法の下で効率よく計算するクラス。 |
| [`BinomialCoefficient`](docs/factorial.ja.md#binomialcoefficient) | class | 素数冪を使い、正の整数を法とする二項係数を計算します。 |
| [`factorial_valuation`](docs/factorial.ja.md#factorial_valuation) | function | n >= 0 に対し、n! に含まれる素数 p の指数を返します。 |
| [`binomial_valuation`](docs/factorial.ja.md#binomial_valuation) | function | 0 <= k <= n に対し、C(n,k) に含まれる素数 p の指数を返します。 |
| [`min_factorial_multiple`](docs/factorial.ja.md#min_factorial_multiple) | function | 正の整数 k に対し、n! が k の倍数になる最小の正整数 n を返します。 |
| [`factorial_trailing_zeros`](docs/factorial.ja.md#factorial_trailing_zeros) | function | 2 以上の整数を基数として n! を表したとき、末尾に連続する 0 の個数を返します。 |
| [`binomial_factorization`](docs/factorial.ja.md#binomial_factorization) | function | 分子に対応する区間をふるい、C(n,k) の各素因数の指数を返します。 |
| [`binomial_row_mod`](docs/factorial.ja.md#binomial_row_mod) | function | k が 0 から n までの C(n,k) を mod で割った余りを返します。合成数にも対応します。 |
| [`binomial_nonzero_count`](docs/factorial.ja.md#binomial_nonzero_count) | function | 素数 p を法として二項係数の第 n 行の非零要素数を返します。 |
| [`binomial_valuation_counts`](docs/factorial.ja.md#binomial_valuation_counts) | function | 二項係数の第 n 行を、指定した素数 p に対する付値が 0、1、… の順に集計します。 |
| [`factorial_unit_part`](docs/factorial.ja.md#factorial_unit_part) | function | n! から指定した素数 p の因子をすべて取り除いた値を返します。法も指定できます。 |
| [`multinomial_valuation`](docs/factorial.ja.md#multinomial_valuation) | function | 指定した素数 p に対する多項係数の付値を返します。 |
| [`multinomial_mod`](docs/factorial.ja.md#multinomial_mod) | function | 任意の正整数を法として多項係数を計算します。 |

### [`factorization.py`](docs/factorization.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`PrimeFactor`](docs/factorization.ja.md#primefactor) | class | 素因数分解、素数判定など、整数論に関するユーティリティを提供します。 |
| [`perfect_power_decomposition`](docs/factorization.ja.md#perfect_power_decomposition) | function | n = a**k を満たす最大の k と底を (a, k) で返します。0 と ±1 では k = 1 とします。 |
| [`is_perfect_power`](docs/factorization.ja.md#is_perfect_power) | function | n が絶対値 2 以上の整数の 2 乗以上の累乗かどうかを判定します。 |
| [`count_perfect_powers`](docs/factorization.ja.md#count_perfect_powers) | function | n 以下の正の累乗数を重複なく数えます。1 を含めることもできます。 |
| [`power_free_part`](docs/factorization.ja.md#power_free_part) | function | 非負整数 n から k 乗の因子をすべて取り除きます。0 には 0 を返します。 |
| [`squarefree_part`](docs/factorization.ja.md#squarefree_part) | function | 非負整数 n から平方因子をすべて取り除いた値を返します。0 には 0 を返します。 |
| [`radical`](docs/factorization.ja.md#radical) | function | 正の整数 n の相異なる素因数の積を返します。 |
| [`valuation`](docs/factorization.ja.md#valuation) | function | 2 以上の整数 p と 0 でない整数 n に対し、p**e が n を割り切る最大の e を返します。 |

### [`finite_field.py`](docs/finite_field.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`PrimeField`](docs/finite_field.ja.md#primefield) | class | 整数の剰余を使って素体 GF(p) 上の演算を行います。 |
| [`BinaryExtensionField`](docs/finite_field.ja.md#binaryextensionfield) | class | 2 元体上の既約多項式を指定して GF(2^degree) 上の演算を行います。 |
| [`BinaryField8`](docs/finite_field.ja.md#binaryfield8) | class | 法を 0x11D とし、バイト単位の積の表を使う GF(2^8) です。 |
| [`BinaryField16`](docs/finite_field.ja.md#binaryfield16) | class | 法を 0x1100B とし、対数表を使う GF(2^16) です。 |
| [`BinaryField64`](docs/finite_field.ja.md#binaryfield64) | class | ``F_2[x] / (x^64 + x^4 + x^3 + x + 1)`` 上の演算。 |
| [`frobenius_orbit`](docs/finite_field.ja.md#frobenius_orbit) | function | a の標準表現から始めて、相異なる共役元を順に返します。 |
| [`field_minimal_polynomial`](docs/finite_field.ja.md#field_minimal_polynomial) | function | 素体上の a のモニック最小多項式の係数を低次から順に返します。 |

### [`floating.py`](docs/floating.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`FloatDouble`](docs/floating.ja.md#floatdouble) | class | ダブルダブル精度の浮動小数点数。 |
| [`JacobiElliptic`](docs/floating.ja.md#jacobielliptic) | class | パラメータ m = k² を使う実数のルジャンドル標準形の楕円積分とヤコビ楕円関数です。 |

### [`guessing.py`](docs/guessing.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`find_sequence_relation`](docs/guessing.ja.md#find_sequence_relation) | function | `sum(P_i(n) sequences[i][n]) = 0` を満たす多項式 P_i を求めます。 |
| [`find_polynomial_recurrence`](docs/guessing.ja.md#find_polynomial_recurrence) | function | 多項式を係数とする漸化式 `sum(P_i(n) a[n+i]) = 0` を推定します。 |
| [`find_algebraic_generating_function`](docs/guessing.ja.md#find_algebraic_generating_function) | function | 普通母関数 F(x) が満たす多項式方程式 `sum(P_i(x) F(x)**i) = 0` を推定します。 |
| [`forward_differences`](docs/guessing.ja.md#forward_differences) | function | 各階差の先頭項を並べ、末尾の 0 を取り除いて返します。 |
| [`evaluate_newton`](docs/guessing.ja.md#evaluate_newton) | function | 非負整数 n で整数のニュートン級数 sum(c[k]*comb(n,k)) を評価します。 |
| [`Quasipolynomial`](docs/guessing.ja.md#quasipolynomial) | class | 添字を周期で割った余りごとに、商を変数とする多項式のニュートン係数を保持します。 |
| [`find_quasipolynomial`](docs/guessing.ja.md#find_quasipolynomial) | function | 各剰余類の前進差分を使い、指定範囲で周期が最も短い準多項式を推定します。 |
| [`AffineCycle`](docs/guessing.ja.md#affinecycle) | class | 周期の開始位置、周期の長さ、1 周期で各成分に共通して加わる値を保持します。 |
| [`find_affine_cycle`](docs/guessing.ja.md#find_affine_cycle) | function | 全成分に同じ値を加えて一致する状態を同一とみなし、最初に状態が繰り返される位置を探します。 |

### [`holonomic.py`](docs/holonomic.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`polynomial_matrix_product`](docs/holonomic.ja.md#polynomial_matrix_product) | function | A(start+n-1) ... を返します。 |
| [`evaluate_polynomial_recurrence`](docs/holonomic.ja.md#evaluate_polynomial_recurrence) | function | 漸化式 sum(P_i(n) a[n+i]) = 0 を使って添字 k の項を求めます。 |

### [`interval.py`](docs/interval.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`range_mod`](docs/interval.ja.md#range_mod) | function | 整数範囲 ``[l, r)`` を法で正規化した部分区間を生成します。 |
| [`interval_union`](docs/interval.ja.md#interval_union) | function | 半開区間のリストの和集合を計算します。 |
| [`interval_intersection`](docs/interval.ja.md#interval_intersection) | function | 整列済みで互いに素な区間リストの共通部分を求めます。 |

### [`known_sequences.py`](docs/known_sequences.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`find_hypergeometric_ratio`](docs/known_sequences.ja.md#find_hypergeometric_ratio) | function | a[n+1] = P(n) a[n] / Q(n) を推測し、次数の昇順の係数列の組 (P,Q) を返します。 |
| [`verify_hypergeometric_recurrence`](docs/known_sequences.ja.md#verify_hypergeometric_recurrence) | function | 隣接項の比 P(n)/Q(n) を使って漸化式を記号的に検証します。 |
| [`KnownSequenceRelation`](docs/known_sequences.ja.md#knownsequencerelation) | class | 現在の FPS の法で、指定された既知数列に有理関数 P(n)/Q(n) を掛けた式です。 |
| [`find_known_sequence_relation`](docs/known_sequences.ja.md#find_known_sequence_relation) | function | 既知数列に掛ける有理関数を推測し、失敗すると None を返します。 |

### [`matrix.py`](docs/matrix.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`LinearEquationResult`](docs/matrix.ja.md#linearequationresult) | class | 連立一次方程式の解を表す型。 |
| [`DiagonalizationResult`](docs/matrix.ja.md#diagonalizationresult) | class | 現在の有限体上での対角化。 |
| [`FrobeniusCyclicForm`](docs/matrix.ja.md#frobeniuscyclicform) | class | 巡回行列の 1 ブロックのフロベニウス標準形。 |
| [`FrobeniusForm`](docs/matrix.ja.md#frobeniusform) | class | コンパニオン行列のブロックで表すフロベニウス標準形。 |
| [`KrylovBlockForm`](docs/matrix.ja.md#krylovblockform) | class | 行列のクリロフブロック分解。 |
| [`MatrixMod`](docs/matrix.ja.md#matrixmod) | class | 法演算を行う行列クラス。 |
| [`LinearAlgebraFp`](docs/matrix.ja.md#linearalgebrafp) | class | 素数位数の有限体上の密行列。 |
| [`LUFactorization`](docs/matrix.ja.md#lufactorization) | class | 素数体上の正則行列に対する行交換付き LU 分解。 |
| [`SparseMatrixMod`](docs/matrix.ja.md#sparsematrixmod) | class | 法演算を行う疎行列。 |
| [`BitSet`](docs/matrix.ja.md#bitset) | class | 固定幅の整数にビットを詰めて保持するビット集合。 |
| [`MatrixBinaryField`](docs/matrix.ja.md#matrixbinaryfield) | class | 2 元体の拡大体上の密行列です。既定の体は BinaryField64 です。 |
| [`MatrixBit`](docs/matrix.ja.md#matrixbit) | class | ビット演算で mod 2 の演算を行う行列クラス。 |
| [`score_product`](docs/matrix.ja.md#score_product) | function | 整数の min-plus または max-plus 演算で状態遷移を合成します。 |
| [`score_power`](docs/matrix.ja.md#score_power) | function | ちょうど k 歩の歩道の最小費用または最大費用を求めます。 |
| [`integer_outer_products`](docs/matrix.ja.md#integer_outer_products) | function | 整数行列を高々 min(n,m) 個の整数ベクトルの外積の和に分解します。 |

### [`modular.py`](docs/modular.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`batch_inverse_mod`](docs/modular.ja.md#batch_inverse_mod) | function | 積の逆元を 1 回求めて、複数の法逆元を計算します。 |
| [`discrete_logarithm`](docs/modular.ja.md#discrete_logarithm) | function | base**exponent == value (mod mod) を満たす最小の非負指数を求めます。 |
| [`tonelli_shanks`](docs/modular.ja.md#tonelli_shanks) | function | トネリ・シャンクス法で素数を法とする平方根を計算します。 |
| [`extended_gcd`](docs/modular.ja.md#extended_gcd) | function | 拡張ユークリッドの互除法から最大公約数と正規化した係数を返します。 |
| [`chinese_remainder_theorem`](docs/modular.ja.md#chinese_remainder_theorem) | function | 中国剰余定理（CRT）で連立合同式を解きます。 |
| [`sqrt_mod`](docs/modular.ja.md#sqrt_mod) | function | 任意の正の整数を法とする平方根を計算します。 |
| [`kth_root_mod`](docs/modular.ja.md#kth_root_mod) | function | 素数を法とする k 乗根を計算します。 |
| [`min_mod_linear`](docs/modular.ja.md#min_mod_linear) | function | 0 <= i < n における (a*i+b) mod m の最小値を返します。 |
| [`argmin_mod_linear`](docs/modular.ja.md#argmin_mod_linear) | function | min_mod_linear の最小値を達成する最初の添字を返します。 |
| [`count_mod_less`](docs/modular.ja.md#count_mod_less) | function | 0 <= i < n のうち、(a*i+b) mod m が c 未満になる添字の個数を返します。 |
| [`kth_mod_linear`](docs/modular.ja.md#kth_mod_linear) | function | 重複を含めて小さい順に 0 始まりで k 番目の剰余を返します。 |
| [`count_mod_increases`](docs/modular.ja.md#count_mod_increases) | function | start から周期的に増分を加えた n 項の剰余数列で、前項より大きくなる回数を数えます。 |

### [`pair_sums.py`](docs/pair_sums.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`PairSumPlan`](docs/pair_sums.ja.md#pairsumplan) | class | 厳密な場合分けと、集計に必要な先行要素のべき指数。 |
| [`compile_pair_sum`](docs/pair_sums.ja.md#compile_pair_sum) | function | 整数の加減乗算、非負整数乗、アフィン式の比較、abs、max を展開します。 |
| [`pair_sum`](docs/pair_sums.ja.md#pair_sum) | function | compile_pair_sum を使い i < j の組の score(values[i], values[j]) を合計します。 |

### [`polynomial.py`](docs/polynomial.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`polynomial_trim`](docs/polynomial.ja.md#polynomial_trim) | function | 低次から高次の多項式係数リストを正規化します。具体的には、``mod`` で剰余をとり、末尾のゼロを除去します。 |
| [`polynomial_normalize_monic`](docs/polynomial.ja.md#polynomial_normalize_monic) | function | 非零多項式を、最高次係数が 1 になるように正規化します。 |
| [`polynomial_add`](docs/polynomial.ja.md#polynomial_add) | function | 低次から高次の係数順で表した 2 つの多項式を加算します。 |
| [`polynomial_sub`](docs/polynomial.ja.md#polynomial_sub) | function | 低次から高次の係数順で表した 2 つの多項式を減算します。 |
| [`polynomial_mul_naive`](docs/polynomial.ja.md#polynomial_mul_naive) | function | 二次時間のアルゴリズムで、低次から高次の係数順の多項式を乗算します。 |
| [`polynomial_divmod_naive`](docs/polynomial.ja.md#polynomial_divmod_naive) | function | 二次時間のアルゴリズムで、低次から高次の係数順の多項式を割ります。 |
| [`polynomial_is_zero`](docs/polynomial.ja.md#polynomial_is_zero) | function | ``mod`` を法としてすべての係数が 0 であるかどうかを判定します。 |
| [`FormalPowerSeriesBinaryField`](docs/polynomial.ja.md#formalpowerseriesbinaryfield) | class | 2 元体の拡大体上の多項式と打ち切り形式的冪級数です。係数は低次から並べます。 |
| [`FormalPowerSeriesMod`](docs/polynomial.ja.md#formalpowerseriesmod) | class | 法演算を行う形式的冪級数。 |
| [`polynomial_product`](docs/polynomial.ja.md#polynomial_product) | function | 複数の多項式の積を効率的に計算します。 |
| [`coefficient_of_rational_polynomial`](docs/polynomial.ja.md#coefficient_of_rational_polynomial) | function | P(x)/Q(x) の係数を 1 個求めるか、指定したビットを変えて得られる添字の係数を合計します。 |
| [`multipoint_evaluation`](docs/polynomial.ja.md#multipoint_evaluation) | function | 多項式を複数の点で評価します。 |
| [`polynomial_interpolation`](docs/polynomial.ja.md#polynomial_interpolation) | function | 与えられた点を通る多項式を求めます。 |
| [`polynomial_shift_sampling`](docs/polynomial.ja.md#polynomial_shift_sampling) | function | 与えたサンプルを使い、ずらした位置から連続する点で多項式を評価します。 |
| [`sum_of_exponential_times_polynomial`](docs/polynomial.ja.md#sum_of_exponential_times_polynomial) | function | 有限な指数多項式和、またはその母関数を計算します。 |
| [`polynomial_shift`](docs/polynomial.ja.md#polynomial_shift) | function | テイラーシフト P(x+c) を計算します。 |
| [`polynomial_roots`](docs/polynomial.ja.md#polynomial_roots) | function | F_p 上の多項式の根をすべて求めます。 |

### [`polynomial_map.py`](docs/polynomial_map.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`ExpansionLimit`](docs/polynomial_map.ja.md#expansionlimit) | class | 多項式の展開が項数、次数、次元のいずれかの上限を超えたときの例外です。 |
| [`PolynomialMap`](docs/polynomial_map.ja.md#polynomialmap) | class | 法 mod で n 個の変数を同時に更新する多項式写像です。 |
| [`LiftedMap`](docs/polynomial_map.ja.md#liftedmap) | class | PolynomialMap.linearize が返す厳密な行列表現です。 |
| [`PolynomialAction`](docs/polynomial_map.ja.md#polynomialaction) | class | `PolynomialMap.compile_action` が返す、パラメータ付きの行列族です。 |
| [`PolynomialRange`](docs/polynomial_map.ja.md#polynomialrange) | class | 各区間に基底の評価ベクトルの和を保持する遅延セグメント木です。 |
| [`StateOrbit`](docs/polynomial_map.ja.md#stateorbit) | class | 整数ベクトルの決定的な遷移を、同じ状態が初めて現れるまで記録します。 |

### [`power_sum.py`](docs/power_sum.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`sum_polynomial_powers`](docs/power_sum.ja.md#sum_polynomial_powers) | function | 各組 (c, e) について bases[j] ** e[j] の総積に c を掛けて足し合わせます。 |
| [`sum_shifted_binomials`](docs/power_sum.ja.md#sum_shifted_binomials) | function | 各組 (c, p, q) に対する c x**p (1+x)**q の和から末尾の 0 を除いて返します。 |
| [`order_statistic_terms`](docs/power_sum.ja.md#order_statistic_terms) | function | 候補を昇順に走査し、得点と順位分布の因子ごとの出現回数を求めます。 |
| [`sum_order_statistics`](docs/power_sum.ja.md#sum_order_statistics) | function | 各行から独立に 1 要素ずつ選ぶ全通りについて、昇順に並べた各順位の得点和を求めます。 |

### [`rational.py`](docs/rational.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Rational`](docs/rational.ja.md#rational) | class | 正確な有理数（正規化は遅延されます）。 |
| [`SternBrocotTree`](docs/rational.ja.md#sternbrocottree) | class | 正の有理数からなるシュテルン・ブロコット木におけるノード。 |
| [`continued_fraction_convergents`](docs/rational.ja.md#continued_fraction_convergents) | function | 単純連分数の近似分数を順に返します。 |
| [`sqrt_continued_fraction`](docs/rational.ja.md#sqrt_continued_fraction) | function | √n の（整数部分、循環節）を返します。平方数では循環節は空です。 |
| [`QuadraticSurd`](docs/rational.ja.md#quadraticsurd) | class | 非負整数 D と 0 でない c を使い、実数 (a + b√D) / c を厳密に表します。 |
| [`farey_sequence`](docs/rational.ja.md#farey_sequence) | function | 分母が order 以下で [0, 1] に属する既約分数を昇順で返します。 |
| [`farey_rank`](docs/rational.ja.md#farey_rank) | function | [0, 1] 内の value 以下で最大のファレイ分数の位置を 0 始まりで返します。 |
| [`best_lower_approximation`](docs/rational.ja.md#best_lower_approximation) | function | 分母が bound 以下の分数のうち、value 以下で最大のものを返します。 |
| [`best_upper_approximation`](docs/rational.ja.md#best_upper_approximation) | function | 分母が bound 以下の分数のうち、value 以上で最小のものを返します。 |
| [`simplest_fraction`](docs/rational.ja.md#simplest_fraction) | function | 有限区間内で分母が最小の分数を返します。同じ分母なら分子が最小のものを選びます。既定では開区間です。 |
| [`farey_predecessor`](docs/rational.ja.md#farey_predecessor) | function | ファレイ数列で指定した値より小さい最大の分数を返します。0 なら None を返します。 |
| [`farey_successor`](docs/rational.ja.md#farey_successor) | function | ファレイ数列で指定した値より大きい最小の分数を返します。1 なら None を返します。 |
| [`farey_select`](docs/rational.ja.md#farey_select) | function | ファレイ数列を列挙せずに 0 始まりの第 k 項を返します。 |
| [`count_fractions`](docs/rational.ja.md#count_fractions) | function | 有限区間内にある分母が order 以下の既約分数の個数を求めます。 |
| [`egyptian_fraction`](docs/rational.ja.md#egyptian_fraction) | function | [0,1] の有理数を相異なる単位分数の和に分解し、分母を昇順に返します。 |

### [`recurrence.py`](docs/recurrence.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`evaluate_linear_recurrence`](docs/recurrence.ja.md#evaluate_linear_recurrence) | function | 形式的冪級数を使う Bostan–Mori 法で、線形漸化式の添字 k の項を求めます。 |
| [`enumerate_linear_recurrence`](docs/recurrence.ja.md#enumerate_linear_recurrence) | function | 線形漸化式の連続する項を列挙します。 |
| [`berlekamp_massey`](docs/recurrence.ja.md#berlekamp_massey) | function | Berlekamp–Massey 法で、与えられた整数列が満たす線形漸化式のうち、階数が最小のものの係数を求めます。`FormalPowerSeriesMod._mod`（既定値は 998244353）を法とする有限体上で計算します。 |
| [`extrapolate_linear_recurrence`](docs/recurrence.ja.md#extrapolate_linear_recurrence) | function | 与えた先頭の項や、DP の結果を順に生成するジェネレータから、添字 k の項を求めます。 |
| [`find_linear_recurrence`](docs/recurrence.ja.md#find_linear_recurrence) | function | 与えられた数列から、線形漸化式を直接評価する係数を求めます。 |
| [`berlekamp_massey_binary`](docs/recurrence.ja.md#berlekamp_massey_binary) | function | 2 元体の拡大体上で最短の線形漸化式を求め、[1, c1, ..., cd] を返します。 |
| [`evaluate_linear_recurrence_binary`](docs/recurrence.ja.md#evaluate_linear_recurrence_binary) | function | 直前の項から順に並べた係数と初期値を使って第 k 項を返します。 |
| [`extrapolate_linear_recurrence_binary`](docs/recurrence.ja.md#extrapolate_linear_recurrence_binary) | function | 2 元体の拡大体上の数列の先頭部分から第 k 項を予測します。 |

### [`sieve.py`](docs/sieve.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`enumerate_primes`](docs/sieve.ja.md#enumerate_primes) | function | 分割篩を使って ``n`` 以下の素数を列挙します。 |
| [`enumerate_primes_by_index`](docs/sieve.ja.md#enumerate_primes_by_index) | function | ``n`` 以下の素数をカウントし、指定された添字位置にある素数を列挙します。 |
| [`enumerate_primes_range`](docs/sieve.ja.md#enumerate_primes_range) | function | 半開区間 [start, stop) の素数を列挙します。 |
| [`enumerate_prime_powers`](docs/sieve.ja.md#enumerate_prime_powers) | function | [start, stop) 内の素数冪を素数自身も含めて列挙します。引数が 1 個の場合はその値以下を対象にします。 |
| [`smallest_prime_factors`](docs/sieve.ja.md#smallest_prime_factors) | function | n までの最小素因数を返します。添字 0、1 にはそのまま 0、1 を置きます。 |
| [`SegmentedSieve`](docs/sieve.ja.md#segmentedsieve) | class | [start, stop) 内の正整数について必要な表を構築します。 |
| [`LinearSieve`](docs/sieve.ja.md#linearsieve) | class | 線形篩で n までの素数と最小素因数の表 spf を求めます。 |

### [`structured_automaton.py`](docs/structured_automaton.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`TreeAutomaton`](docs/structured_automaton.ja.md#treeautomaton) | class | 演算ごとの双線形写像を表すテンソルで順序付き二分木を畳み込みます。 |
| [`postfix_tree_layers`](docs/structured_automaton.ja.md#postfix_tree_layers) | function | ラベル付きの木を後置記法で列挙し、葉から始めて二項演算の個数ごとにまとめます。 |
| [`find_tree_automaton`](docs/structured_automaton.ja.md#find_tree_automaton) | function | 二項演算が max_nodes 回以下のすべての木を後置記法で与え、双線形な結合則を復元します。 |
| [`MaxPlusAutomaton`](docs/structured_automaton.ja.md#maxplusautomaton) | class | 経路上の整数の重みの和を最大化します。到達不能な状態は None で表します。 |
| [`find_max_plus_automaton`](docs/structured_automaton.ja.md#find_max_plus_automaton) | function | 短い文字列から max-plus オートマトンを推測します。負の無限大は None で表します。 |
| [`FPSAutomaton`](docs/structured_automaton.ja.md#fpsautomaton) | class | 第1単位ベクトルから始め、各文字に対応する多項式行列を順に掛けます。 |
| [`find_fps_automaton`](docs/structured_automaton.ja.md#find_fps_automaton) | function | 短い文字列の答えの全係数から多項式の遷移行列を推測します。 |
| [`WeightedFPSAutomaton`](docs/structured_automaton.ja.md#weightedfpsautomaton) | class | 各成分が整数の重みにも依存する多項式行列を評価します。 |
| [`find_weighted_fps_automaton`](docs/structured_automaton.ja.md#find_weighted_fps_automaton) | function | 各記号の重みに関して多項式となる FPS の遷移を復元します。 |

### [`subset.py`](docs/subset.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`bitmask_from_indices`](docs/subset.ja.md#bitmask_from_indices) | function | 指定されたビット位置を立てたビットマスクを作ります。 |
| [`bitmask_indices`](docs/subset.ja.md#bitmask_indices) | function | 立っているビットの位置を昇順で列挙します。 |
| [`format_bitmask`](docs/subset.ja.md#format_bitmask) | function | ``value`` の下位 ``width`` ビットを固定幅のバイナリ文字列としてフォーマットします。 |
| [`enumerate_bitmasks`](docs/subset.ja.md#enumerate_bitmasks) | function | ``width`` ビットのすべてのマスクを整数値の昇順に列挙します。 |
| [`enumerate_subsets_ascending`](docs/subset.ja.md#enumerate_subsets_ascending) | function | ビットマスクの部分集合を整数値の昇順にすべて列挙します。 |
| [`enumerate_supersets`](docs/subset.ja.md#enumerate_supersets) | function | ``width`` ビットの範囲で ``mask`` のすべての上位集合を昇順に列挙します。 |
| [`enumerate_combinations`](docs/subset.ja.md#enumerate_combinations) | function | 要素数が ``size`` の組合せをビットマスクで表し、整数値の昇順に列挙します。 |
| [`BitFlagSet`](docs/subset.ja.md#bitflagset) | class | 1 個の Python 整数を内部表現に使う、可変の固定幅ビットフラグ集合。 |
| [`BitwiseAndConvolution`](docs/subset.ja.md#bitwiseandconvolution) | class | ゼータ変換とメビウス変換によるビット単位 AND 畳み込み。 |
| [`BitwiseOrConvolution`](docs/subset.ja.md#bitwiseorconvolution) | class | ゼータ変換とメビウス変換によるビット単位 OR 畳み込み。 |
| [`BitwiseXorConvolution`](docs/subset.ja.md#bitwisexorconvolution) | class | ウォルシュ・アダマール変換によるビット単位 XOR 畳み込み。 |
| [`enumerate_subsets_descending`](docs/subset.ja.md#enumerate_subsets_descending) | function | ビットマスクの部分集合を整数値の降順に列挙します。 |
| [`SubsetConvolution`](docs/subset.ja.md#subsetconvolution) | class | 部分集合畳み込みと集合冪級数の指数関数・対数関数を計算します。 |

### [`summatory.py`](docs/summatory.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`count_primes`](docs/summatory.ja.md#count_primes) | function | Lucy DP アルゴリズムを使って n 以下の素数の個数を数えます。 |
| [`count_squarefrees`](docs/summatory.ja.md#count_squarefrees) | function | n 以下の平方因子を持たない整数の個数を数えます。 |
| [`sum_of_primes`](docs/summatory.ja.md#sum_of_primes) | function | Lucy DP アルゴリズムで n 以下の素数の和を計算します。 |
| [`sum_over_quotients`](docs/summatory.ja.md#sum_over_quotients) | function | 1 <= i <= n で weight(n // i) の総和を求めます。weight は商ごとに 1 回呼び出します。 |
| [`sum_over_divisors`](docs/summatory.ja.md#sum_over_divisors) | function | n の正の約数 d にわたる weight(d) の総和を求めます。n が 0 の場合は空和とします。 |
| [`DirichletSeries`](docs/summatory.ja.md#dirichletseries) | class | ディリクレ畳み込みを積とする数論的関数を、指定した項まで扱います。 |
| [`Summatory`](docs/summatory.ja.md#summatory) | class | 商ごとの区間分割と杜教篩を用いて数論的関数の累積和を繰り返し求めます。 |
| [`sum_of_totients`](docs/summatory.ja.md#sum_of_totients) | function | n 以下の正整数に対するオイラーの φ 関数の総和を返します。 |
| [`mertens`](docs/summatory.ja.md#mertens) | function | n 以下の正整数に対するメビウス関数の総和を返します。 |
| [`sum_of_divisor_counts`](docs/summatory.ja.md#sum_of_divisor_counts) | function | 1 から n の各整数の正の約数の個数を合計して返します。 |
| [`sum_of_divisor_sums`](docs/summatory.ja.md#sum_of_divisor_sums) | function | 1 から n の各整数の正の約数の和を合計して返します。 |
| [`count_coprime_pairs`](docs/summatory.ja.md#count_coprime_pairs) | function | 正の下限を持つ [lo,n] × [other_lo,m] 内で互いに素な順序対を数えます。 |
| [`sum_of_gcd`](docs/summatory.ja.md#sum_of_gcd) | function | [1,n] × [1,m] の順序対について最大公約数の総和を求めます。 |
| [`sum_of_lcm`](docs/summatory.ja.md#sum_of_lcm) | function | [1,n] × [1,m] の順序対について最小公倍数の総和を求めます。 |
| [`count_k_free`](docs/summatory.ja.md#count_k_free) | function | k >= 2 に対して、どの素数の k 乗でも割り切れない n 以下の正整数を数えます。 |
| [`sum_multiplicative`](docs/summatory.ja.md#sum_multiplicative) | function | Min_25 篩で乗法的関数の n までの総和を求めます。 |
| [`beatty_sum`](docs/summatory.ja.md#beatty_sum) | function | 格子の軸を入れ替えながら i が 1 から n までの floor(i*alpha) の和を求めます。 |

### [`utility.py`](docs/utility.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`integer_nth_root`](docs/utility.ja.md#integer_nth_root) | function | 実数の k 乗根を負の無限大方向に丸めた整数を返します。k が奇数なら負の n も扱えます。 |
| [`absolute`](docs/utility.ja.md#absolute) | function | 任意の整数の絶対値を返します。 |
| [`sign`](docs/utility.ja.md#sign) | function | 任意の整数の符号に応じて -1、0、1 のいずれかを返します。 |
| [`clamp`](docs/utility.ja.md#clamp) | function | 任意の整数を閉区間 [a, b] に収めます。 |
| [`xorshift64`](docs/utility.ja.md#xorshift64) | function | 64 ビット xorshift 乱数生成器を 1 ステップ進めます。 |
| [`generate_quotient`](docs/utility.ja.md#generate_quotient) | function | [1, n] の各 i に対する floor(n/i) の異なる値をすべて生成します。 |
| [`floor_sum`](docs/utility.ja.md#floor_sum) | function | sum((a * i + b) // m for i in range(n)) を返します。 |
| [`floor_sum_moments`](docs/utility.ja.md#floor_sum_moments) | function | 0 <= i < n にわたる i**p と floor((a*i+b)/m)**q の積の総和を返します。 |

### [`weighted_automaton.py`](docs/weighted_automaton.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`WeightedAutomaton`](docs/weighted_automaton.ja.md#weightedautomaton) | class | 初期行ベクトル、文字ごとの行列、終端列ベクトルの積を計算します。 |
| [`find_weighted_automaton`](docs/weighted_automaton.ja.md#find_weighted_automaton) | function | 空文字列を含む指定長以下の全ての文字列から線形表現を推測します。 |
| [`find_regular_sequence`](docs/weighted_automaton.ja.md#find_regular_sequence) | function | 0 始まりの数列の先頭部分から k 進線形表現を推測し、失敗すると None を返します。 |
| [`PolynomialTransition`](docs/weighted_automaton.ja.md#polynomialtransition) | class | 行ベクトルに作用する遷移行列が各入力の重みについて多項式となる線形 DP です。 |
| [`find_polynomial_transition`](docs/weighted_automaton.ja.md#find_polynomial_transition) | function | 共通の Hankel 基底で重みに依存する遷移を補間します。 |
