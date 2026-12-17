<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.tools

[English](README.md)

`cplib.tools` には、I/O、テスト、共通型のためのユーティリティが含まれています。

シグネチャ、使用例、計算量については[API リファレンス](#api-リファレンス)を参照してください。

各機能は対応するモジュールから直接インポートします。これにより、PyPy 専用の入出力機能を読み込まずに、ほかの Python 環境でも共通の機能を使えます。

## コンテスト用 I/O

[`FastIO`](docs/fastio.ja.md#fastio) はクラスメソッド間でバッファを共有します。入力が `3 10 20 30` の場合、以下の PyPy コードは `60` を出力します。

```python
from cplib.tools.fastio import FastIO

n = FastIO.read_int()
values = FastIO.read_ints(n)
FastIO.writeln(str(sum(values)))
FastIO.flush()
```

`FastIO` を使うときは、標準入力を独自にバッファリングするほかの読み取り処理と併用しないでください。トークンの直後にある区切り文字は未読のまま残るため、続けて `read_line()` を呼ぶと同じ行の残りを取得できます。真偽値を Yes/No に変換するには [`yneos`](docs/misc.ja.md#yneos) を使います。

```python
from cplib.tools.misc import yneos

assert yneos(7 in {3, 7}) == "Yes"
```

## 自動DPの探索

[auto_dp](docs/auto_dp.ja.md#auto_dp) は、愚直解と既知の入出力、計算時間の予算から、手法と探索範囲を自動で選びます。愚直解は同じ入力に対して毎回同じ答えを返すようにしてください。次の例では2つの配列のビットを組にして、値が異なる位置の個数を数えます。

```python
from itertools import product
from cplib.tools.auto_dp import auto_dp

def naive(pairs):
    return sum(x != y for x, y in pairs)

r = auto_dp(naive, product(range(2), range(2)), mod=998244353,
            checks=[([(0, 1)] * 100, 100)], time_limit=5)
print(r.report())
if r.fit is not None:
    assert r.evaluate(zip([0, 1, 0], [0, 0, 1])) == 2
    assert r.validate([([(0, 1), (1, 1)], 1)])
    source = r.generate_code(standalone=True)
```

| 入力 | 探索方法 |
| --- | --- |
| 0項目から始まる数列 | イテラブルを渡します。n の関数なら `kind="sequence"` を指定します。`max_n` には必要な最大の添字を指定します。 |
| 関数とアルファベット | 線形遷移と max-plus を試します。整数のアルファベットでは一部の記号を使った補間も試します。答えが係数列なら FPS を選びます。 |
| 整数の重み | アルファベットや添字の指定がない関数には `weights` を使います。愚直解に渡す重みを正の整数に限るには `options=DPSearchOptions(nodes=(1, 2, 3, 4))` のように指定します。 |
| 木 | 後置記法なら `kind="tree"` を、根付き木なら `tree_format="adjacency"`、`"edges"`、`"parent"` のいずれかを指定します。頂点と辺にはラベルを付けられます。 |
| 重み付き記号 | 多項式を出力する場合に記号集合と `weights` を与えます。 |
| 独立な選択 | 順位別の和を求める場合に `choices=k` を与えます。 |
| 最適化 | `kind="max_plus"` または `kind="min_plus"` を指定します。得点やコストは元の符号のまま、到達不能は `None` で渡します。 |
| 整数の判定 | `kind="digits"` と `base`、`arity` を指定します。`sum_ranges` に各変数の閉区間を渡します。 |
| 各ステップで同じ遷移 | `kind="states"` に `initial` と必要に応じて `accept` を渡します。整数ベクトルが決定的に遷移する場合は `kind="simulation"` を使えます。 |
| 部分集合のスコア | `kind="subsets"` に `size` と `choose` を指定すれば 1 個の係数、両方省略すると全係数を返します。 |
| 複数の出力 | 固定長のスコア列なら `kind="vector"`、1 個のスコアのべき乗をまとめて学習するなら `kind="moments"` を使います。 |

剰余を取る数え上げでは `mod` を指定してください。省略すると 998244353 を法とする数え上げに加え、整数の最適化も候補になります。`kind="word"` や `kind="fps"` を指定すると手法を限定できます。数列の `order_bound` や `equation`、列や木の `dimension_bound` には独立に証明できた条件を使ってください。重み付きDPの保証には、さらに次数の上界 `degree_bound` が必要です。

入力ごとに愚直解の結果を保存し、数列の項数や列挙の深さを増やしながら次数を変えて探索します。長い入力、偏りのある入力、乱数のシードから生成した入力で追加検算し、候補間で予測が異なるものを優先します。見つけた反例は再探索でも使います。`VALIDATED` の外部検算には、学習と内部検算の範囲を超えるユーザー指定のサンプルだけを数えます。自動生成した検算例だけでは正しさを保証できません。

既定の時間予算は10秒です。実行中の愚直解や推測処理が予算を超えることがあります。探索に成功するとその時点で終了し、時間切れなら `FAILED` を返します。愚直解が重い場合は [DPSearchOptions](docs/auto_dp.ja.md#dpsearchoptions) で追加検算を含む入力サイズの上限を指定できます。`verbose=True` で探索の経過を標準エラー出力に表示します。選択された推測結果は `r.fit` から取得できます。生成したコードに探索処理は含まれません。

| 入力または目的 | `auto_dp` を使った AtCoder の実装例 |
| --- | --- |
| 数列 | [ABC247 F](../../test/atcoder/abc247f/auto.py)、[ARC066 D](../../test/atcoder/arc066b/auto.py) |
| 二進文字列と整数の重み | [ABC310 E](../../test/atcoder/abc310e/auto.py)、[ABC288 F](../../test/atcoder/abc288f/auto.py)、[ARC116 B](../../test/atcoder/arc116b/auto.py) |
| 最適化と木 | [ARC156 A](../../test/atcoder/arc156a/auto.py)、[DP P](../../test/atcoder/dpp/auto.py) |
| 多項式出力と順位別の集計 | [ABC231 G](../../test/atcoder/abc231g/auto.py)、[ABC481 G](../../test/atcoder/abc481g/auto.py) |

`strategy="active"` で反例を使って記号列モデルを改善できます。学習した線形モデルでは、`sum_choices` で独立な選択肢の総和、`expectation` で各行の重みを正規化した期待値、`sum_subsequences` で位置の選び方ごとの総和を求めます。`segment_tree` と `evaluate_runs` は線形、max-plus、min-plus の各記号列モデルで使えます。

ワイルドカードの総和は [ABC104 D](../../test/atcoder/abc104d/auto.py)、区間クエリは [ABC473 F](../../test/atcoder/abc473f/auto.py)、桁の上下限は [ABC138 F](../../test/atcoder/abc138f/auto.py)、状態列挙は [ABC204 F](../../test/atcoder/abc204f/auto.py) を参照してください。[ABC471 E](../../test/atcoder/abc471e/auto.py) は部分集合の補完、[ARC231 E](../../test/atcoder/arc231e/auto.py) は単調増加する入力での補間の例です。

## DP の第 n 項を高速に求める方法の探索

[`auto_guess`](docs/auto_dp.ja.md#auto_guess) に、`dp[0]` から始まるイテレーターと、ほかのパラメーターを固定したときの既知の答えを渡します。この例では、空文字列を含め、1 が隣り合わない二進文字列の個数を求めます。

```python
from cplib.tools.auto_dp import auto_guess

def counts():
    zero, one = 1, 0
    while True:
        yield zero + one
        zero, one = (zero + one) % 998244353, zero

result = auto_guess(counts(), checks=[(30, 2178309)], max_n=10**18)
assert result.status == 'VALIDATED'
assert result.evaluate(10) == 144
print(result.report())
source = result.generate_code()
```

既定では最初に 20 項を読み、先頭 16 項から推測して残り 4 項で検算します。推測が失敗した場合や候補の予測が食い違った場合は、`max_terms` を上限に項数を倍増します。リストやタプルでは上限までの全項を使います。読み込んだ範囲より後の検算データだけを外部サンプルとして数えます。候補を選んだ後に `result.validate(checks)` で検証できるよう、別の検算データを残しておくと便利です。

| ステータス | 意味 |
| --- | --- |
| `PROVEN` | 定数係数線形漸化式の階数上界 `order_bound` または正しいと分かっている方程式 `equation` を前提に保証されます。この例は 2 状態なので `order_bound=2` を指定できます。 |
| `VALIDATED` | 推測に使わなかった項と、少なくとも 1 件の外部サンプルで一致しました。偶然一致した可能性は残ります。 |
| `CONJECTURED` | 推測に使わなかった項だけで検算しました。 |
| `AMBIGUOUS` | 残った候補の予測が食い違います。項数や検算データを増やしてください。 |
| `FAILED` | 候補が残りませんでした。`report()` でデータの矛盾や特異点を確認できます。 |

最後の 2 つの状態では評価もコード生成もできません。それ以外の状態では、非負の添字を 1 つ読み込む解答を生成できます。`generate_code()` は cplib をインポートするコードを返します。`generate_code(standalone=True)` はこのリポジトリの `expander.sh` で展開した提出用コードを返します。

## 既知数列と代数方程式

`auto_guess` は既定で 8 種類の[既知数列](../mathematics/docs/known_sequences.ja.md#find_known_sequence_relation)に有理関数を掛けた式も探索します。`known_sequences=('catalan',)` で既知数列を 1 種類に限定し、`()` でこの探索を無効にできます。1 階の多項式係数線形漸化式では、特異点を飛び越えて再開する必要がない場合に `report()` が隣接項の比を表示します。

`max_power` を指定すると推測用の項から代数方程式を探します。変換時に、その方程式から漸化式が導かれることを証明します。方程式が正しいと分かっているときは `equation` と少なくとも定数項を渡します。この場合、イテレーターからは定数項だけを読みます。単純根に対応する分枝である必要があります。

```python
from cplib.tools.auto_dp import auto_guess

result = auto_guess([1], equation=[[1], [-1], [0, 1]], max_n=10**6)
assert result.status == 'PROVEN' and result.evaluate(10) == 16796
```

## 遷移を復元する

`auto_guess` は 2 進と 10 進の桁遷移も試します。`bases=(2, 3)` で探索対象を変更し、`bases=()` で桁遷移の探索を無効にできます。文字列に対する愚直解には [`auto_guess_word`](docs/auto_dp.ja.md#auto_guess_word) を使います。

```python
from cplib.tools.auto_dp import auto_guess_word

result = auto_guess_word(lambda s: s.count('a'), 'ab', dimension_bound=2)
assert result.status == 'PROVEN'
assert result.evaluate('aba') == 2
source = result.generate_code()
```

愚直解は空文字列も扱える必要があります。最長の文字列は全て検算用に残します。`dimension_bound=D` を指定すると、階数 d が D に達するか、長さ D+d-1 以下の全ての文字列で一致することを要求します。この条件は 2 つの線形表現の差の到達可能空間から導けます。生成コードは入力を 1 行読みます。繰り返しや区間積については [数学モジュールのガイド](../mathematics/README.ja.md) を参照してください。

要素が取り得る値が有限なら、そのアルファベットを直接渡せます。愚直解にはタプルが渡されます。`evaluate` の入力や `checks` の各列には、リストや1回だけ走査できるイテレーターも使えます。

```python
from cplib.tools.auto_dp import auto_guess_word

result = auto_guess_word(sum, {1, 3, 7}, max_length=4, checks=[([7]*20, 140)])
assert result.status == "VALIDATED"
assert result.evaluate(iter([1, 7, 3])) == 11
```

生成したプログラムは、文字列のアルファベットなら入力行をそのまま、整数のアルファベットなら空白区切りの整数列として読み込みます。他のリテラルを記号に使う場合は、`[(0, 1), (1, 0)]` のように Python のリストかタプルを1行で入力します。ライブラリの呼び出しには独自のハッシュ可能なオブジェクトも使えます。コード生成には `ast.literal_eval` で復元できる記号が必要です。

整数列に対する [`auto_guess_weights`](docs/auto_dp.ja.md#auto_guess_weights) は正しさを保証する際に次数上界も前提とします。生成した解答は空白区切りの整数を 1 行読み込みます。

```python
from cplib.tools.auto_dp import auto_guess_weights

result = auto_guess_weights(sum, 1, checks=[([9, -3], 6)])
assert result.status == 'VALIDATED'
assert result.evaluate([100, -20, 1]) == 81
```

重み付きの記号から多項式を出力する場合は [auto_guess_weighted_fps](docs/auto_dp.ja.md#auto_guess_weighted_fps) を使います。愚直解は (記号, 重み) の組を並べたタプルを受け取ります。各重みに関する次数には `weight_degree`、出力変数に関する遷移の次数には `max_degree` を使います。生成コードは組を並べた Python のリストを1行で読み込みます。

```python
from cplib.tools.auto_dp import auto_guess_weighted_fps
from math import prod

def naive(word):
    return [0]*len(word) + [prod(w for _, w in word)]

r = auto_guess_weighted_fps(naive, "a", checks=[([("a", 3)], [0, 3])])
assert r.status == "VALIDATED"
assert r.evaluate([("a", 5), ("a", 7)]) == [0, 0, 35]
```

### 重み付き FPS と順位別の和の自動探索

記号集合と `weights` を与えると、重みの次数と FPS の遷移の次数を別々に探索します。愚直解には（記号、整数）の組を並べたタプルを渡します。探索では重みの先頭から予算に応じた個数を優先して使います。素数を法として相異なる点を指定してください。少数の補間点を採用する前に、補間に使わなかった重みで検算します。重みが少ない場合は記号と重みの全組をアルファベットとする通常の FPS も試します。補間を使う手法に限定するには `kind="weighted_fps"` とします。この場合の既定の探索点は小さな非負整数です。外挿する場合は独立した検算例も与えてください。

```python
from math import prod
from cplib.tools.auto_dp import auto_dp

def weighted(word):
    return [0]*len(word) + [prod(w*w+1 for _, w in word)]

r = auto_dp(weighted, "a", weights=range(10**9))
assert r.evaluate([("a", 10)]) == [0, 101]
assert r.sum_products([("a", 2)], [(1, [2])]) == [0, 0, 25]
```

各行から独立に選ぶ場合は `choices=k` または `kind="order_statistics"`（既定は k=2）を指定します。愚直解は長さ k のタプルのリストを受け取り、昇順の順位ごとの和を返します。探索時は各行が狭義単調増加する正整数列で、行をまたぐ同値を許します。法には k より大きな素数を使います。まず 1 行の入力から共通の得点多項式を補間します。次に、他の値との大小関係を保って 1 要素を動かし、出力の差から順位分布の一次因子を学習します。最後に別の入力で全順位の出力を検算します。有限回の検算では独立性や多項式であることは証明できません。

```python
from itertools import product
from cplib.tools.auto_dp import auto_dp

def ranks(rows):
    columns = zip(*(sorted(values) for values in product(*rows)))
    return [sum(x*x for x in col) for col in columns]

r = auto_dp(ranks, choices=3)
assert r.evaluate([(1, 2, 3)]) == [14]
```

生成コードは n に続いて選択肢を n 行読み、末尾の 0 も含めて各順位の答えを 1 行ずつ出力します。[ABC481 G の実装例](../../test/atcoder/abc481g/auto.py) を参照してください。順位分布が分かっていれば、得点関数を指定して [sum_order_statistics](../mathematics/docs/power_sum.ja.md#sum_order_statistics) を直接呼べます。

### 木、最適値、係数列への応用

根付き木には [auto_guess_tree](docs/auto_dp.ja.md#auto_guess_tree) を使います。既定の `tree_format="postfix"` ではアルファベットを葉、`operations` を結合演算として扱います。既定値はそれぞれ `x` と `*` です。`max_nodes` は二項演算の回数です。観測したランクが根拠のある双線形表現の次元上界と一致した場合に限り `PROVEN` になります。[auto_guess_max_plus](docs/auto_dp.ja.md#auto_guess_max_plus) と [auto_guess_fps](docs/auto_dp.ja.md#auto_guess_fps) は最適化と多項式出力を実験的に検証します。いずれも最大サイズを検証用に残し、それより大きなケースだけを外部検算として数えます。

```python
from cplib.tools.auto_dp import auto_guess_tree, auto_guess_max_plus, auto_guess_fps

tree = auto_guess_tree(lambda t: t.count("x"), dimension_bound=2)
assert tree.status == "PROVEN" and tree.evaluate("xxx**") == 3
score = auto_guess_max_plus(lambda w: -w.count("b"), "ab", checks=[("b"*100, -100)])
assert score.status == "VALIDATED"
series = auto_guess_fps(lambda w: [1, len(w)], "a")
assert series.evaluate("aaa") == [1, 3]
```

グラフ形式では `auto_dp` と `auto_guess_tree` の愚直解、検算、評価、生成コードに同じ `tree_format` を使えます。愚直解には根の 0 から行きがけ順に頂点番号を振った新しいリストを毎回渡します。ラベルと子の順序を保って頂点番号を振り直しても、答えが変わらないことが必要です。n 頂点の木なら `max_nodes` で数える辺は n-1 本です。

| 形式 | 3 頂点のパス | 子の順序 |
| --- | --- | --- |
| `"adjacency"` | `[[1], [0, 2], [1]]` | 親を除いた隣接リストの順 |
| `"edges"` | `[(0, 1), (1, 2)]` | 無向辺の入力順 |
| `"parent"` | `[-1, 0, 1]` | 頂点番号の昇順 |

```python
from cplib.tools.auto_dp import auto_dp

# Count the children of the root.
r = auto_dp(lambda g: len(g[0]), tree_format="adjacency",
            checks=[([list(range(1, 21))] + [[0]]*20, 20)])
assert r.evaluate([[1], [0, 2], [1]]) == 1
assert r.evaluate([(0, 1), (1, 2)], tree_format="edges", root=1) == 2
assert r.evaluate([1, -1, 1], tree_format="parent") == 2
```

隣接リストと辺のリストを評価するときは、`root` を省くと頂点 0 が根になります。親配列には全頂点の親を並べ、根の親を -1 とします。

頂点に使うラベルの全種類を `alphabet`（`auto_guess_tree` では `leaves`）、辺に使うラベルの全種類を `operations` に渡します。グラフ形式では両方に同じ値を使えます。1 種類の側はラベルなしの形式です。頂点が複数種類なら愚直解を `naive(tree, labels)` と書きます。`labels` は頂点番号順に並び、`alphabet` が文字列なら文字列、それ以外ではタプルです。評価は `r.evaluate(tree, labels=values)` または `r.evaluate((tree, values))`、`checks` と `validate` の各要素は `((tree, values), answer)` です。

辺が複数種類なら、辺のリストでは `(u, v, w)` と書きます。隣接リストの u 側には `(v, w)`、v 側には `(u, w)` を入れます。親配列では `(親, w)` とし、根は `(-1, None)` です。頂点ラベルを使わなければ愚直解の引数は木だけです。

```python
from cplib.tools.auto_dp import auto_dp

def total(edges, labels):
    return sum(labels) + sum(w for u, v, w in edges)

r = auto_dp(total, [0, 1], operations=[0, 1], tree_format="edges",
            dimension_bound=2)
edges = [(0, 1, 1), (1, 2, 0)]
assert r.evaluate(edges, labels=[1, 0, 1]) == 3
assert r.validate([((edges, [0, 0, 1]), 2)])
```

生成コードは 1 回の実行で木または列を 1 つ読みます。グラフ形式では Python のリテラルで `tree` または `(tree, labels)` を 1 行で入力します。到達できない場合の得点は `None`、多項式の答えは末尾の 0 を除いた係数の空白区切りで出力します。零多項式なら空行を出力します。

## ローカルテスト

[`Tester`](docs/tester.ja.md#tester) または [`run_tester`](docs/tester.ja.md#run_tester) を使って、次のいずれかのモードでテストを実行します。

| モード | 入力 | 結果の確認方法 |
| --- | --- | --- |
| `random` | 自動生成した小さなテストケース | テスト対象の出力と参照実装の出力を比較します。 |
| `stress` | 自動生成した大きなテストケース | 実行時間と実行時エラーの有無を確認します。`judge.is_valid` を指定した場合は出力の妥当性も検査します。 |
| `cases` | 保存済みの `*.in` ファイル | 対応する `*.out` ファイルがあれば、その内容と出力を比較します。なければ `stress` モードと同じ検査を行います。 |

[`record_cases`](docs/tester.ja.md#record_cases) でテストの入力を保存しておくと、同じ条件で再実行できます。[`Comparable`](docs/type.ja.md#comparable) は、さまざまな型のキーを扱うアルゴリズムで必要になる比較演算を定義します。

## API リファレンス

### [`auto_dp.py`](docs/auto_dp.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`GuessResult`](docs/auto_dp.ja.md#guessresult) | class | 検算件数、候補ごとの計算量、棄却理由を含む探索結果です。 |
| [`auto_guess`](docs/auto_dp.ja.md#auto_guess) | function | 素数を法とする 0 始まりのスカラー値の DP について、第 n 項を高速に求める方法を探索します。 |
| [`WordGuessResult`](docs/auto_dp.ja.md#wordguessresult) | class | 復元したオートマトンまたは失敗した理由を含む文字列の探索結果です。 |
| [`auto_guess_word`](docs/auto_dp.ja.md#auto_guess_word) | function | 文字ごとの行列を推測します。最長の文字列は全て検算用に残します。 |
| [`WeightGuessResult`](docs/auto_dp.ja.md#weightguessresult) | class | 多項式遷移を使う整数の重み列の探索結果です。 |
| [`auto_guess_weights`](docs/auto_dp.ja.md#auto_guess_weights) | function | 補間点からなる最長の列を検算用に残し、多項式遷移を推測します。 |
| [`StructuredGuessResult`](docs/auto_dp.ja.md#structuredguessresult) | class | 木、max-plus の得点、多項式の答えに対する探索結果です。 |
| [`auto_guess_tree`](docs/auto_dp.ja.md#auto_guess_tree) | function | 二項演算がちょうど max_nodes 回の木を検証用に取り分け、それより小さい後置記法の木で学習します。 |
| [`auto_guess_max_plus`](docs/auto_dp.ja.md#auto_guess_max_plus) | function | 整数の max-plus 得点を学習し、最大長の全文字列で検算します。 |
| [`auto_guess_fps`](docs/auto_dp.ja.md#auto_guess_fps) | function | 多項式行列を学習し、最大長の全文字列で係数列全体を比較します。 |
| [`auto_guess_weighted_fps`](docs/auto_dp.ja.md#auto_guess_weighted_fps) | function | (記号, 重み) の組に対して FPS の遷移を復元し、最大長を検証用に残します。 |
| [`OrderStatisticResult`](docs/auto_dp.ja.md#orderstatisticresult) | class | 独立な選択に対して復元した得点多項式と順位分布の因子です。 |
| [`DPSearchOptions`](docs/auto_dp.ja.md#dpsearchoptions) | class | 追加検算の入力も含めた auto_dp の探索上限を指定します。 |
| [`DPWordTree`](docs/auto_dp.ja.md#dpwordtree) | class | 数え上げ、最大化、最小化を行う記号列モデルの遷移積を更新しながら管理します。 |
| [`DPSearchResult`](docs/auto_dp.ja.md#dpsearchresult) | class | auto_dp が選んだ推測結果、探索履歴、計測結果です。 |
| [`auto_dp`](docs/auto_dp.ja.md#auto_dp) | function | 愚直解の答えを保存し、時間予算を目安にDPの高速な評価方法を探索します。 |

### [`fastio.py`](docs/fastio.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`FastIO`](docs/fastio.ja.md#fastio) | class | PyPy で動く競技プログラミング用のバッファ付き入出力。 |

### [`misc.py`](docs/misc.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`yneos`](docs/misc.ja.md#yneos) | function | 真偽値を ``'Yes'`` または ``'No'`` に変換します。 |

### [`tester.py`](docs/tester.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Result`](docs/tester.ja.md#result) | class | ``Tester`` によって実行された 1 つのテストケースの結果。 |
| [`OutputType`](docs/tester.ja.md#outputtype) | class | テストケース実行時に捕捉されたログ断片の種類。 |
| [`Output`](docs/tester.ja.md#output) | class | テストケースの実行中に収集された、種別付きのログ断片 1 件。 |
| [`CaseData`](docs/tester.ja.md#casedata) | class | 非対話型テストケースの入力と、必要に応じて指定する期待出力。 |
| [`MainRun`](docs/tester.ja.md#mainrun) | class | ``main.py`` サブプロセスの実行結果。 |
| [`Tester`](docs/tester.ja.md#tester) | class | 自動生成したケース、固定ケース、対話型ケースをローカルで実行します。 |
| [`run_tester`](docs/tester.ja.md#run_tester) | function | キーワード引数を指定して `Tester` を実行します。 |
| [`record_cases`](docs/tester.ja.md#record_cases) | function | ``cases`` モードで使用する固定入力/出力ファイルを作成します。 |

### [`type.py`](docs/type.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Comparable`](docs/type.ja.md#comparable) | class | 厳密な弱順序を定義する型のためのプロトコル。 |
