<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics

[English](README.md)

`cplib.mathematics` には、整数論と代数のアルゴリズムが含まれています。

シグネチャ、使用例、計算量については[API リファレンス](#api-リファレンス)を参照してください。

## モジュールの選び方

| 用途 | モジュール |
| --- | --- |
| 整数の素因数分解、上限を指定した素数列挙 | [`factorization`](docs/factorization.ja.md)、[`sieve`](docs/sieve.ja.md) |
| 連立合同式の解や、法を指定した平方根・k 乗根の計算 | [`modular`](docs/modular.ja.md) |
| 場合の数や階乗の計算 | [`combinatorics`](docs/combinatorics.ja.md)、[`factorial`](docs/factorial.ja.md) |
| 畳み込み、多項式や形式的冪級数の演算 | [`convolution`](docs/convolution.ja.md)、[`polynomial`](docs/polynomial.ja.md) |
| 線形な状態遷移の計算（行列・漸化式） | [`matrix`](docs/matrix.ja.md)、[`recurrence`](docs/recurrence.ja.md) |
| 数列の先頭部分を使った漸化式・母関数の推定 | [`guessing`](docs/guessing.ja.md)、[`holonomic`](docs/holonomic.ja.md) |

## DP で先頭の数項を計算し、漸化式で第 k 項を求める

以下の関数は `cplib.mathematics` からインポートできます。添字は 0 始まりです。漸化式や多項式を推定する関数は、`FormalPowerSeriesMod` に設定した素数（既定値は 998244353）を法として計算します。`find_affine_cycle` は通常の整数ベクトルを扱います。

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

## 多項式行列の積を直接使う

[ABC266 G](../../test/atcoder/abc266g/matrix_product.py) では `polynomial_matrix_product` を使って包除原理の項を合計します。`T[i+1] / T[i] = p(i) / q(i)` のとき、部分和と現在の項を並べた列ベクトルに、各ステップで `[[q(i), p(i)], [0, p(i)]]` を掛けます。積の左上成分が分母の積になるため、最後に 1 回割るだけで済みます。各 q(i) は逆元を持つ必要があります。同じ関数で各階乗を 1×1 行列の積として計算できます。L = R + G + B の例は、法を 998244353 とすると O(sqrt(L) log(L+1)) 時間、O(sqrt(L)) 空間で処理します。

`evaluate_polynomial_recurrence` は `polynomial_matrix_product` を使い、多項式を成分とするコンパニオン行列の積をブロックごとに求めます。漸化式の階数と多項式の次数が固定で、NTT が必要な変換長に対応していれば、計算量は添字の平方根に対して準線形です。現在の法で扱える変換長が足りない場合、次数が高く係数が密な多項式の補間には CRT 畳み込みを使えます。二次時間の演算に切り替わると、全体の計算量が添字に対して線形になることがあります。最高階の項の係数多項式が n で 0 になると除算できません。階数 d の漸化式では、添字 n+d までの項を与えることで、その次から計算を再開できます。

## 形式的冪級数で使う法の条件

`FormalPowerSeriesMod.set_mod(m)` には任意の整数 `m >= 2` を指定できます。法が合成数でも、加算、減算、乗算、微分、非負整数乗、級数の合成が可能です。級数の除算（`/`）と逆元の計算（`~f`）では、分母の定数項が `m` と互いに素である必要があります。多項式の商と余り（`//`、`%`、`divmod_poly`）を求める場合は、除数の最高次係数が `m` と互いに素である必要があります。多項式の除数が零多項式の場合や、級数の分母の定数項が 0 の場合は `ZeroDivisionError` が発生します。逆元を求める係数が 0 以外で逆元を持たない場合は `ValueError` が発生します。空でない級数の合成逆関数を求めるには、定数項が 0 で、一次の係数が `m` と互いに素である必要があります。`m` が奇数の合成数の場合、`sqrt` は定数項が 1 と合同な級数に対して、定数項が 1 の平方根を返します。積分、`log`、`exp`、多項式の最大公約数の計算には、現在のところ法が素数である必要があります。

## API リファレンス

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
| [`GcdConvolution`](docs/arithmetic.ja.md#gcdconvolution) | class | 最大公約数（GCD）畳み込みを計算するクラス。 |
| [`LcmConvolution`](docs/arithmetic.ja.md#lcmconvolution) | class | 最小公倍数（LCM）畳み込みを計算するクラス。 |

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

### [`convolution.py`](docs/convolution.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`ConvolutionMod`](docs/convolution.ja.md#convolutionmod) | class | NTT 形式の FFT を用いて、素数を法とする畳み込みを計算します。 |
| [`set_convolution_mod`](docs/convolution.ja.md#set_convolution_mod) | function | 素数法から原始根を求めて ConvolutionMod を設定します。 |
| [`ConvolutionLargeIntegers`](docs/convolution.ja.md#convolutionlargeintegers) | class | 複数の法による CRT 再構成を用いた大きな整数の畳み込み。 |
| [`Convolution64bit`](docs/convolution.ja.md#convolution64bit) | class | Garner 法による復元を使う、``2**64`` を法とする畳み込み。 |
| [`BinaryField64`](docs/convolution.ja.md#binaryfield64) | class | ``F_2[x] / (x^64 + x^4 + x^3 + x + 1)`` 上の演算。 |
| [`ConvolutionBinaryField64`](docs/convolution.ja.md#convolutionbinaryfield64) | class | ``F_2[x] / (x^64 + x^4 + x^3 + x + 1)`` 上の畳み込み。 |

### [`factorial.py`](docs/factorial.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`FactorialMod`](docs/factorial.ja.md#factorialmod) | class | 法演算で階乗、順列、組合せを計算するクラス。 |
| [`LargeFactorialMod`](docs/factorial.ja.md#largefactorialmod) | class | 階乗表全体を作らずに、素数を法とする大きな階乗を計算します。 |
| [`PowMod`](docs/factorial.ja.md#powmod) | class | 固定した底の冪を法の下で効率よく計算するクラス。 |
| [`BinomialCoefficient`](docs/factorial.ja.md#binomialcoefficient) | class | 素数冪を使い、正の整数を法とする二項係数を計算します。 |

### [`factorization.py`](docs/factorization.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`PrimeFactor`](docs/factorization.ja.md#primefactor) | class | 素因数分解、素数判定など、整数論に関するユーティリティを提供します。 |

### [`floating.py`](docs/floating.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`FloatDouble`](docs/floating.ja.md#floatdouble) | class | ダブルダブル精度の浮動小数点数。 |

### [`guessing.py`](docs/guessing.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`find_sequence_relation`](docs/guessing.ja.md#find_sequence_relation) | function | `sum(P_i(n) sequences[i][n]) = 0` を満たす多項式 P_i を求めます。 |
| [`find_polynomial_recurrence`](docs/guessing.ja.md#find_polynomial_recurrence) | function | 多項式を係数とする漸化式 `sum(P_i(n) a[n+i]) = 0` を推定します。 |
| [`find_algebraic_generating_function`](docs/guessing.ja.md#find_algebraic_generating_function) | function | 普通母関数 F(x) が満たす多項式方程式 `sum(P_i(x) F(x)**i) = 0` を推定します。 |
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
| [`SparseMatrixMod`](docs/matrix.ja.md#sparsematrixmod) | class | 法演算を行う疎行列。 |
| [`BitSet`](docs/matrix.ja.md#bitset) | class | 固定幅の整数にビットを詰めて保持するビット集合。 |
| [`MatrixBit`](docs/matrix.ja.md#matrixbit) | class | ビット演算で mod 2 の演算を行う行列クラス。 |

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
| [`FormalPowerSeriesMod`](docs/polynomial.ja.md#formalpowerseriesmod) | class | 法演算を行う形式的冪級数。 |
| [`polynomial_product`](docs/polynomial.ja.md#polynomial_product) | function | 複数の多項式の積を効率的に計算します。 |
| [`coefficient_of_rational_polynomial`](docs/polynomial.ja.md#coefficient_of_rational_polynomial) | function | 有理関数 P(x)/Q(x) の k 次係数を求めます。 |
| [`multipoint_evaluation`](docs/polynomial.ja.md#multipoint_evaluation) | function | 多項式を複数の点で評価します。 |
| [`polynomial_interpolation`](docs/polynomial.ja.md#polynomial_interpolation) | function | 与えられた点を通る多項式を求めます。 |
| [`polynomial_shift_sampling`](docs/polynomial.ja.md#polynomial_shift_sampling) | function | 与えたサンプルを使い、ずらした位置から連続する点で多項式を評価します。 |
| [`sum_of_exponential_times_polynomial`](docs/polynomial.ja.md#sum_of_exponential_times_polynomial) | function | 有限な指数多項式和、またはその母関数を計算します。 |
| [`polynomial_shift`](docs/polynomial.ja.md#polynomial_shift) | function | テイラーシフト P(x+c) を計算します。 |
| [`polynomial_roots`](docs/polynomial.ja.md#polynomial_roots) | function | F_p 上の多項式の根をすべて求めます。 |

### [`rational.py`](docs/rational.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Rational`](docs/rational.ja.md#rational) | class | 正確な有理数（正規化は遅延されます）。 |
| [`SternBrocotTree`](docs/rational.ja.md#sternbrocottree) | class | 正の有理数からなるシュテルン・ブロコット木におけるノード。 |

### [`recurrence.py`](docs/recurrence.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`evaluate_linear_recurrence`](docs/recurrence.ja.md#evaluate_linear_recurrence) | function | 形式的冪級数を使う Bostan–Mori 法で、線形漸化式の添字 k の項を求めます。 |
| [`enumerate_linear_recurrence`](docs/recurrence.ja.md#enumerate_linear_recurrence) | function | 線形漸化式の連続する項を列挙します。 |
| [`berlekamp_massey`](docs/recurrence.ja.md#berlekamp_massey) | function | Berlekamp–Massey 法で、与えられた整数列が満たす線形漸化式のうち、階数が最小のものの係数を求めます。`FormalPowerSeriesMod._mod`（既定値は 998244353）を法とする有限体上で計算します。 |
| [`extrapolate_linear_recurrence`](docs/recurrence.ja.md#extrapolate_linear_recurrence) | function | 与えた先頭の項や、DP の結果を順に生成するジェネレータから、添字 k の項を求めます。 |
| [`find_linear_recurrence`](docs/recurrence.ja.md#find_linear_recurrence) | function | 与えられた数列から、線形漸化式を直接評価する係数を求めます。 |

### [`sieve.py`](docs/sieve.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`enumerate_primes`](docs/sieve.ja.md#enumerate_primes) | function | 分割篩を使って ``n`` 以下の素数を列挙します。 |
| [`enumerate_primes_by_index`](docs/sieve.ja.md#enumerate_primes_by_index) | function | ``n`` 以下の素数をカウントし、指定された添字位置にある素数を列挙します。 |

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
| [`SubsetConvolution`](docs/subset.ja.md#subsetconvolution) | class | 要素数別のゼータ変換とメビウス変換による部分集合畳み込み。 |

### [`summatory.py`](docs/summatory.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`count_primes`](docs/summatory.ja.md#count_primes) | function | Lucy DP アルゴリズムを使って n 以下の素数の個数を数えます。 |
| [`count_squarefrees`](docs/summatory.ja.md#count_squarefrees) | function | n 以下の平方因子を持たない整数の個数を数えます。 |
| [`sum_of_primes`](docs/summatory.ja.md#sum_of_primes) | function | Lucy DP アルゴリズムで n 以下の素数の和を計算します。 |

### [`utility.py`](docs/utility.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`absolute`](docs/utility.ja.md#absolute) | function | 任意の整数の絶対値を返します。 |
| [`sign`](docs/utility.ja.md#sign) | function | 任意の整数の符号に応じて -1、0、1 のいずれかを返します。 |
| [`clamp`](docs/utility.ja.md#clamp) | function | 任意の整数を閉区間 [a, b] に収めます。 |
| [`xorshift64`](docs/utility.ja.md#xorshift64) | function | 64 ビット xorshift 乱数生成器を 1 ステップ進めます。 |
| [`generate_quotient`](docs/utility.ja.md#generate_quotient) | function | [1, n] の各 i に対する floor(n/i) の異なる値をすべて生成します。 |
