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
| 短い文字列や桁列から遷移を推測する | [重み付きオートマトン](docs/weighted_automaton.ja.md) |
| 木DP、最適値、係数列の遷移を推測する | [structured_automaton](docs/structured_automaton.ja.md) |
| 漸化式の導出と検証 | [代数的母関数](docs/algebraic.ja.md)と[既知数列](docs/known_sequences.ja.md) |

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
| [`ReedSolomon`](docs/coding.ja.md#reedsolomon) | class | 二元拡大体上の多項式の評価値を使う Reed–Solomon 符号です。 |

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
| [`EllipticCurve`](docs/elliptic.ja.md#ellipticcurve) | class | 素体または二元拡大体上の非特異なワイエルシュトラス形の楕円曲線です。 |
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
| [`MatrixBinaryField`](docs/matrix.ja.md#matrixbinaryfield) | class | 二元拡大体上の密行列です。既定の体は BinaryField64 です。 |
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
| [`FormalPowerSeriesBinaryField`](docs/polynomial.ja.md#formalpowerseriesbinaryfield) | class | 二元拡大体上の多項式と打ち切り形式的冪級数です。係数は低次から並べます。 |
| [`FormalPowerSeriesMod`](docs/polynomial.ja.md#formalpowerseriesmod) | class | 法演算を行う形式的冪級数。 |
| [`polynomial_product`](docs/polynomial.ja.md#polynomial_product) | function | 複数の多項式の積を効率的に計算します。 |
| [`coefficient_of_rational_polynomial`](docs/polynomial.ja.md#coefficient_of_rational_polynomial) | function | P(x)/Q(x) の係数を 1 個求めるか、指定したビットを変えて得られる添字の係数を合計します。 |
| [`multipoint_evaluation`](docs/polynomial.ja.md#multipoint_evaluation) | function | 多項式を複数の点で評価します。 |
| [`polynomial_interpolation`](docs/polynomial.ja.md#polynomial_interpolation) | function | 与えられた点を通る多項式を求めます。 |
| [`polynomial_shift_sampling`](docs/polynomial.ja.md#polynomial_shift_sampling) | function | 与えたサンプルを使い、ずらした位置から連続する点で多項式を評価します。 |
| [`sum_of_exponential_times_polynomial`](docs/polynomial.ja.md#sum_of_exponential_times_polynomial) | function | 有限な指数多項式和、またはその母関数を計算します。 |
| [`polynomial_shift`](docs/polynomial.ja.md#polynomial_shift) | function | テイラーシフト P(x+c) を計算します。 |
| [`polynomial_roots`](docs/polynomial.ja.md#polynomial_roots) | function | F_p 上の多項式の根をすべて求めます。 |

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
| [`berlekamp_massey_binary`](docs/recurrence.ja.md#berlekamp_massey_binary) | function | 二元拡大体上で最短の線形漸化式を求め、[1, c1, ..., cd] を返します。 |
| [`evaluate_linear_recurrence_binary`](docs/recurrence.ja.md#evaluate_linear_recurrence_binary) | function | 直前の項から順に並べた係数と初期値を使って第 k 項を返します。 |
| [`extrapolate_linear_recurrence_binary`](docs/recurrence.ja.md#extrapolate_linear_recurrence_binary) | function | 二元拡大体上の数列の先頭部分から第 k 項を予測します。 |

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
