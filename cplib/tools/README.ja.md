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

## 自動変換と有限サンプルからの探索

[auto_qubo](docs/auto_qubo.ja.md#auto_qubo) は、1 個または 2 個の二値変数で決まる整数得点の総和を最大化または最小化します。値が既知の変数は `fixed` で指定します。その値を代入すると、残りの変数について制約なし二値二次最適化問題（QUBO）が得られます。隣接する変数が 2 個以下の変数を消去し、残った変数について適切な変数反転と最小カットを試します。

反転の条件に矛盾がある場合は、[木分解](../graph/docs/treewidth.ja.md#tree_decomposition)を自動で構築し、[変数消去 DP](../optimization/docs/elimination.ja.md#variable_elimination) を試します。`treewidth_dp` の結果には残ったグラフの分解幅 `width` と全バッグの総状態数 `states` が入ります。より幅の小さい分解を見逃すことがあります。既定の上限は `max_width=12` と `max_states=1 << 22` です。どちらかを超えても、残った変数が `max_sat_variables=16` 個以下なら重み付き Max-SAT で厳密解を求めます。両方の手法を無効にするには `max_states` と `max_sat_variables` をともに 0 にします。

```python
from itertools import combinations

from cplib.tools.auto_qubo import auto_qubo

edges = [(i, (i+1) % 3, lambda x, y: x != y) for i in range(3)]
r = auto_qubo(3, pairwise=edges)
assert (r.method, r.value) == ('elimination_dp', 2)

clique = [(i, j, lambda x, y: x != y) for i, j in combinations(range(4), 2)]
r = auto_qubo(4, pairwise=clique)
assert (r.method, r.width, r.value) == ('treewidth_dp', 3, 4)
```

`PROVEN` は最適値と元の変数順での割り当てが得られたこと、`FAILED` は有効な手法で残りの問題を解けなかったことを表します。局所的な得点が分かっている場合は `auto_qubo` を使います。根付き木などの小さな入力に対する解法から遷移を推測する場合は `auto_dp` を使います。

以下の探索関数では、[auto_dp](docs/auto_dp.ja.md#auto_dp) と同じように `checks` で既知の答え、`time_limit` で探索時間の目安を秒単位で指定し、`verbose=True` で経過を表示できます。結果は `status`、`method`、`fit`、`report()` で確認します。1 件の評価には `evaluate(x)`、追加の検算には `validate(checks)` を使います。`FAILED` と `AMBIGUOUS` では評価できません。`CONJECTURED` と `VALIDATED` はどちらも、正しさの根拠を別途確認する必要があります。

[auto_sequence](docs/auto_dp.ja.md#auto_sequence) は 0 始まりの添字を受け取る関数か、各項を順に返すイテラブルを受け取り、`auto_dp` と同じ `DPSearchResult` を返します。`mod` を省略すると整数の式を、素数を指定するとその剰余での漸化式などを探索します。`auto_dp` から整数の式を探索するときは `kind='sequence', mod=0` とします。数列と区間のどちらの探索にも `DPSearchOptions` を渡せます。

```python
from cplib.tools.auto_dp import DPSearchOptions, auto_sequence

r = auto_sequence(lambda n: n // 3, options=DPSearchOptions(max_terms=90))
assert r.validate([(100, 33)])
assert auto_sequence(lambda n: 2**n, mod=101, order_bound=1).evaluate(10) == 14
```

[auto_range](docs/auto_dp.ja.md#auto_range) の区間は 0 始まりの半開区間です。静的な問い合わせをまとめて扱う `solve` は、和には累積和、各値の出現回数の多項式を足す場合には Mo 法、その他の区間集計にはセグメント木を使います。木が必要なときは `update='set'` または `update='swap'` とします。アルファベットを渡すと剰余を取る記号列モデルを使います。整数列の探索では負の値も試します。非負のラベルだけで頻度の式を探索し、追加・削除を扱うには `kind='multiset'` を指定します。

```python
from cplib.tools.auto_dp import auto_range

r = auto_range(lambda a: len(set(a)))
assert r.solve([2, 3, 2], [(0, 3), (1, 2)]) == [2, 1]
tracker = r.tracker()
assert [tracker.add(2), tracker.add(2), tracker.remove(2)] == [1, 1, 1]
tree = auto_range(sum, update='set').segment_tree([2, 3, 2])
tree.set(0, 5)
assert tree.evaluate(0, 2) == 8
```

[auto_greedy](docs/auto_greedy.ja.md#auto_greedy) は小さな入力の厳密解と貪欲法の結果を照合します。一度だけ並べ替える場合は `score(ordered_items)`、選択を繰り返す場合は `simulate(items, priority)`、名前付きの解法を渡す場合は `rules` を指定します。これらは併用できます。各キーについて優先する向きを両方試し、棄却した規則ごとに最初の反例を記録します。同点の扱いを確認し、残った規則の正当性は別途証明してください。

```python
from cplib.tools.auto_greedy import auto_greedy

r = auto_greedy(min, [(1, 2), (2, 1)], score=lambda a: a[0])
assert r.evaluate([3, 4, 1]) == 1


def simulate(items, priority):
    q = priority.queue(items)
    total = 0
    while len(q) > 1:
        merged = q.pop() + q.pop()
        total += merged
        q.push(merged)
    return total


# For three items, the cost is the total plus the sum of the two smallest.
r = auto_greedy(lambda a: 2*sum(a) - max(a), [(1, 2, 4)], simulate=simulate)
assert r.method == 'value min' and r.evaluate([1, 2, 4, 8]) == 25
```

シミュレーションでは、選べる手と状態の更新方法、終了条件を指定します。探索ではすべての手に共通の優先規則を選びます。毎回キーを計算し直すには [`priority.choose(actions)`](docs/auto_greedy.ja.md#greedyprioritychoose) を使います。例えば `priority.choose(range(n), features=loads.__getitem__)` は現在の負荷に基づいて添字を返します。各キーが一定で候補の集合が変化する場合は、[`priority.queue(items)`](docs/auto_greedy.ja.md#greedypriorityqueue) で作った[優先度付きキュー](../datastructure/docs/queue.ja.md#keyedpriorityqueue)を使うと、挿入と取り出しが対数時間で済みます。同点なら列挙順または挿入順で先の候補を選びます。自動生成した規則が一つに絞れたら、`r.priority` から再利用できます。

## 自動DPの探索

[auto_dp](docs/auto_dp.ja.md#auto_dp) は、愚直解と既知の入出力、計算時間の予算から、手法と探索範囲を自動で選びます。愚直解は同じ入力に対して毎回同じ答えを返すようにしてください。次の例では2つの配列のビットを組にして、値が異なる位置の個数を数えます。

```python
from itertools import product

from cplib.tools.auto_dp import auto_dp


def naive(pairs: tuple[tuple[int, int], ...]) -> int:
    return sum(x != y for x, y in pairs)

r = auto_dp(naive, product(range(2), range(2)), mod=998244353,
            checks=[([(0, 1)] * 100, 100)], time_limit=5)
print(r.report())
if r.fit is not None:
    assert r.evaluate(zip([0, 1, 0], [0, 0, 1])) == 2
    assert r.validate([([(0, 1), (1, 1)], 1)])
    source = r.generate_code(minimal=True)
```

`kind` で入力の構造、`objective` で計算の目的、`output` で出力形式を指定します。既定値はいずれも `"auto"` です。探索で選ばれた手法は結果の `method` で確認できます。

| 入力 | 探索方法 |
| --- | --- |
| 0項目から始まる数列 | イテラブルを渡します。n の関数なら `kind="sequence"` を指定します。`max_n` には必要な最大の添字を指定します。 |
| 有限アルファベット | 第 2 引数に記号集合を渡します。スカラーの得点に対して `kind="word"` を選ぶと、既定で線形遷移を探索します。`kind` を省略すると、整数の最適化や、記号が整数の場合は補間も候補になります。 |
| 整数の重み | アルファベットや添字の指定がない関数には `kind="weights"` を使います。入力が正の整数に限られる場合は `domain="positive"` を指定します。 |
| 木 | 後置記法なら `kind="tree"` を、根付き木なら `tree_format="adjacency"`、`"edges"`、`"parent"` のいずれかを指定します。頂点と辺にはラベルを付けられます。 |
| 整数の得点 | `kind="digits"` と `base`、`arity` を指定します。`sum_ranges` に変数ごとの区間を渡し、右端も含める場合は `inclusive=True` を指定します。 |
| 各ステップで同じ遷移 | `kind="states"` に `initial` と必要に応じて `accept` を渡します。整数ベクトルが決定的に遷移する場合は `kind="simulation"` を使えます。 |

剰余を取る数え上げでは `objective="sum"` または `mod` を指定します。法の既定値は 998244353 です。記号列上で整数の得点を最適化するときは、`mod` を省略し、`objective="max"` または `objective="min"` を指定します。愚直解は得点を元の符号のまま返し、到達不能なら `None` を返します。

得点が 1 個なら `output="scalar"` を指定できます。記号列を受け取る愚直解がリストを返す場合、既定では多項式の係数列（`output="fps"`）として扱います。末尾の 0 を含めて固定長の得点列を扱う場合は `output="vector"` を指定します。桁 DP ではスカラーとベクトルを自動判別します。記号列や桁 DP の得点がスカラー x なら、`moments=k` で x の 0 乗から k 乗までをまとめて学習できます。

`output="vector"` を指定する場合、愚直解は整数を並べた空でないリストまたはタプルを返すようにします。長さはどの入力でも同じにしてください。`checks` に渡す答えも同じ長さにします。`evaluate` はリストを返し、生成コードは全成分を空白区切りで 1 行に出力します。`tree` と `weights` では全成分が同じ状態遷移を使います。`dimension_bound` はこの共通の状態の次元の上界です。出力の長さと状態の次元は異なっていても構いません。木で `PROVEN` を得るには、観測したランクと上界が一致する必要があります。`r.automaton.evaluate` は木の得点の先頭成分を返します。ベクトル全体を得るには `r.evaluate` を使います。

```python
from cplib.tools.auto_dp import auto_dp

tree = auto_dp(lambda t: (t.count("x"), t.count("*")), kind="tree", output="vector")
assert tree.evaluate("xxx**") == [3, 2]

weights = auto_dp(lambda w: (sum(w), len(w), 0), kind="weights", output="vector")
assert weights.evaluate([4, -1, 5]) == [8, 3, 0]
```

`kind="sequence"` では各項がベクトルです。全成分で同じ範囲の項を使って成分ごとに式を推測し、それぞれに `order_bound` を適用します。`equation` はスカラーの数列で使えます。`kind="states"` では終了時の重みをベクトルで返す `accept(state)` を指定します。到達可能な状態を一度だけ列挙し、成分ごとに和を求めます。

入力の大きさに合わせて得点の個数を変えるには `output="per_element"` を指定します。`word` と `weights` では各位置に整数を 1 個ずつ返し、空入力には `[]` を返します。グラフ形式の木では頂点番号順に各頂点の得点を返します。後置記法の木では、葉ごとに返すか、演算子を含む全トークンごとに返すかを統一します。`checks` の答えも同じ順序にします。生成コードは各得点を指定した法で割った余りを空白区切りで 1 行に出力します。

```python
from itertools import accumulate
from cplib.tools.auto_dp import auto_dp

prefix = auto_dp(lambda w: list(accumulate(w)), kind="weights", output="per_element")
assert prefix.evaluate([4, -1, 5]) == [4, 3, 8]

suffix = auto_dp(lambda w: [w[i:].count("a") for i in range(len(w))],
                 "ab", kind="word", output="per_element")
assert suffix.evaluate("abba") == [2, 1, 1, 1]

children = auto_dp(lambda p: [p.count(i) for i in range(len(p))],
                   tree_format="parent", output="per_element")
assert children.evaluate([2, 2, -1, 0]) == [1, 0, 2, 0]
```

得点同士が依存していても、各得点が入力全体に依存していても構いません。探索では、ある位置に注目してその得点を求める共通の規則を学習します。記号列と重み列では左右から線形遷移で求めた状態を組み合わせます。木では注目する頂点を含む場合と含まない場合の双線形な結合を学習し、葉から根、根から葉の順に情報を伝えます。入力が大きくなっても状態の次元が一定の範囲に収まる必要があります。次元と多項式の次数が固定なら、全 n 個の得点を求める時間と空間はともに O(n) です。`dimension_bound` は `r.report()` に表示される 2 つの次元それぞれの上界です。`weights` で正しさを保証するには `degree_bound` も必要です。評価には `r.evaluate` を使います。

整数列の部分集合について要素数ごとに得点を合計するには `subsets=True` を指定します。長さ n の入力から k 個の位置を選ぶ場合の和だけが必要なら `size=n, choose=k` を指定します。昇順の順位ごとの和には [`auto_guess_order_statistics`](docs/auto_dp.ja.md#auto_guess_order_statistics) を使います。

```python
from cplib.tools.auto_dp import auto_dp

assert auto_dp(len, "ab", moments=2).evaluate("aba") == [1, 3, 9]
assert auto_dp(sum, subsets=True).evaluate([1, 2, 3]) == [0, 6, 12, 6]
assert auto_dp(sum, size=3, choose=2).evaluate([1, 2, 3]) == 12
```

数列の `order_bound` や `equation`、列や木の `dimension_bound` には独立に証明できた条件を使ってください。重み付き DP の保証には、さらに次数の上界 `degree_bound` が必要です。

`auto_dp` は `max_terms`、`max_dimension`、`max_degree` のうち省略した項目だけを自動調整します。既定の上限は順に 256、32、6 で、それぞれ `order_bound` の 2 倍、`dimension_bound`、`degree_bound` を下回らないように引き上げます。明示した上限や補間点、入力サイズと時間の制限は変わりません。

入力ごとに愚直解の結果を保存し、数列の項数や列挙の深さを増やしながら次数を変えて探索します。長い入力、偏りのある入力、乱数のシードから生成した入力で追加検算し、候補間で予測が異なるものを優先します。見つけた反例は再探索でも使います。`VALIDATED` の外部検算には、学習と内部検算の範囲を超えるユーザー指定のサンプルだけを数えます。自動生成した検算例だけでは正しさを保証できません。

既定の時間予算は10秒です。実行中の愚直解や推測処理が予算を超えることがあります。探索に成功するとその時点で終了し、時間切れなら `FAILED` を返します。愚直解が重い場合は [DPSearchOptions](docs/auto_dp.ja.md#dpsearchoptions) で追加検算を含む入力サイズの上限を指定できます。`verbose=True` で探索の経過を標準エラー出力に表示します。選択された推測結果は `r.fit` から取得できます。生成したコードに探索処理は含まれません。

`FAILED` または `AMBIGUOUS` なら `r.fit` は `None` で、評価すると `ValueError` が発生します。`r.report()` で、どの検算や上限が探索に影響したかを確認できます。探索に成功した場合、`evaluate` は整数、整数のリスト、または到達不能を表す `None` を返します。計算や添字アクセスの前に型を確認してください。

記号列、木、得点、FPS の遷移は [`r.automaton`](docs/auto_dp.ja.md#dpsearchresultautomaton) から取得できます。それ以外のモデルでは `None` です。モデル固有のメソッドを呼ぶ前に `isinstance` で型を確認してください。FPS の評価結果では末尾の 0 が省かれるため、指定した精度の範囲内でリストに含まれない次数の係数は 0 です。

`kind="states"` では、評価したい最大のステップ数を `max_n` に指定します。手法が `direct` の場合、`evaluate` で参照できるのは保存した範囲までです。`max_n` を超える検算例を渡すと、その最大のステップ数まで計算します。

`kind="word"` と `kind="digits"` で出力が整数の場合、既定の `strategy="auto"` が能動学習と全列挙を組み合わせます。まず仮の規則を作ります。次に、記号の種類数と探索予算に応じて長さの上限を決め、そこまでの列を全て調べます。規則の予測が愚直解と違うたびに規則を修正します。両方の探索で同じ列に対する `naive` の答えを使い回します。

短い列の答えだけから別の規則も作れる場合は、二つの規則を比較します。予測が異なる列があれば、そのうち最短のものを優先して検算します。手元の答えには両方が一致し、探索の上限内で区別できない場合は `AMBIGUOUS` が返り、評価はできません。二つの規則が一致しても、愚直解と常に同じ答えになるという証明にはなりません。

`strategy="active"` は反例を探して規則を修正します。`strategy="exhaustive"` は列の長さの上限を少しずつ伸ばし、その長さまでの全ての列を使って規則を探します。`auto` で `DPSearchOptions(probes=0)` を指定すると、二つの探索を併用しません。愚直解の呼び出し回数は `max_cases`、入力の長さは `max_length` で制限できます。証明済みの次元上界 `dimension_bound` があれば、探索を早く終えられる場合があります。

記号列と桁 DP の線形モデルでは、追加検算で接頭辞と接尾辞を組み合わせて Hankel 行列を作ります。各要素を予測と照合し、観測した階数を必要な次元の下限として報告します。食い違いがあれば、反例を使って再学習することがあります。この内部検算は `VALIDATED` の根拠には含めません。

得点が全て 0 なら、予算内で長い繰り返しや周期列も試します。それでも珍しい条件を見落とすことがあります。非零の例を `checks` に含め、その長さまで調べられるように `max_length` を設定してください。`probes=0` でこの 2 種類の追加検算を省けます。

学習した線形モデルでは、`sum_choices` で独立な選択肢の総和、`expectation` で各行の重みを正規化した期待値、`sum_subsequences` で位置の選び方ごとの総和を求めます。`segment_tree` と `evaluate_runs` は線形、max-plus、min-plus の各記号列モデルで使えます。

`kind="digits"` で 1 以上 K 未満の得点を合計するには `sum_ranges((1, K))`、1 以上 K 以下なら `sum_ranges((1, K), inclusive=True)` と書きます。2 変数の場合、`sum_ranges((L, R), (A, B), inclusive=(False, True))` は L 以上 R 未満の x と A 以上 B 以下の y の全ての組を対象にします。

区間の端点、`evaluate` の引数、`checks` の入力には、整数または指定した基数（2～36）の数字列を使えます。`base=2` で `"0010"` は 2 を表します。`base=10` なら長い十進数を文字列のまま渡せます。愚直解が受け取る値は整数です。出力がベクトルの場合は能動学習を使い、`sum_ranges` は成分ごとに和を求めます。

### 複数の得点をまとめて学習する

求めたい合計に寄与する入力が少ないときは、`output="vector"` で分類ごとの値を返すと、短い入力からも分類間の遷移を学べます。次の例では、二進表記の 1 の個数が 3 以下なら、その個数を添字とする成分に整数自身を入れます。

```python
from cplib.tools.auto_dp import auto_dp


def scores(x: int) -> list[int]:
    return [x if x.bit_count() == k else 0 for k in range(4)]


r = auto_dp(scores, kind="digits", base=2, output="vector")
assert r.sum_ranges((1, 7), inclusive=True) == [0, 7, 14, 7]
```

一度学習すれば、どの分類や区間にも同じ規則を使えます。成分数は探索予算に収まるように選びます。追加したい成分が 1 個の得点の累乗なら `moments=k` が使えます。

### 行動列の制約の学習

得点表を受け取って最適値を返す関数には `choice_scores` を使えます。次の例では全ての行で同じ列を選びます。`restore=True` を指定すると、最適な行動列も取得できます。

```python
from cplib.tools.auto_dp import auto_dp


def naive(rows: list[list[int]]) -> int:
    return max(sum(row[a] for row in rows) for a in range(2))


rows = [[4, 1], [2, 3]]
r = auto_dp(naive, "AB", objective="max", choice_scores=(1, 2), checks=[(rows, 6)])
assert r.evaluate(rows) == 6
assert r.best_choices(rows, restore=True) == (6, ["A", "A"])
```

`choice_scores=(1, 2)` で最大化すると、調べたい行動だけに 2 点、ほかに 1 点を与えます。n 行で 2n 点を取れる条件は、調べたい行動列を選べることです。`objective="min"` では調べたい行動だけを 1 点にします。得点表を変えても選べる列が変わらず、目的が各行で選んだ得点の和に限られる場合に使います。未検査の列については推測を含むため、`checks` に実際の得点表とその答えを渡すと追加検算できます。

行動列を採点する関数があれば `choice_scores` を省きます。このとき `r.evaluate(plan)` は指定した列を採点し、`r.best_choices(rows)` は各位置で選んだ得点も加えて最適な列を探します。各行はアルファベット順の得点列か、選べる行動をキーにした得点の辞書です。`r.generate_code(operation="best_choices")` が生成する軽量版は、表全体を Python のリテラル形式で 1 行で読みます。

行動ごとに進む距離が異なる場合は `best_choices` に `steps` を渡します。位置 0 から始めて、位置 i に着地するときに `rows[i - 1]` の行動と得点を使います。飛び越した行の得点は加えません。`restore=True` で終点に到達できるときは最適値と行動列の組を返します。到達できないときは常に `None` を返します。

### 提出用コードの軽量化

`generate_code` に `operation="sum_choices"` と置換表を渡すと、置換後の全ての列の得点を合計するコードを生成できます。生成したプログラムは 1 行を読み込み、cplib や展開ツールがなくても実行できます。

```python
from cplib.tools.auto_dp import auto_dp


def naive(word: str) -> int:
    return word.count("1")


r = auto_dp(naive, "01", kind="word", dimension_bound=2)
assert r.status == "PROVEN", r.report()
assert r.sum_choices("1?", choices={"?": "01"}) == 3
source = r.generate_code(operation="sum_choices", choices={"?": "01"})
print(source, end="")
```

全モードで `generate_code(minimal=True)` を指定すると、`evaluate` に相当する処理を単独で実行できるプログラムが得られます。簡単な遷移はループで出力します。漸化式の評価、形式的べき級数、順位統計などで数学ライブラリを使う場合は、生成時にリポジトリの `expander.sh` で必要な定義を展開します。生成したプログラムは cplib のない環境で動作し、学習時に固定したパラメーターを使います。

集計操作を指定すると自動で軽量版になります。`word`、`vector`、`moments` では `sum_choices` を使えます。置換表を省いた場合の入力は `["1", "01"]` のような Python リテラルです。`word` では `sum_subsequences` と `sum_substrings` も使えます。

`digits` の `r.generate_code(operation="sum_ranges", inclusive=True)` は、モデルの基数にかかわらず、十進数で `L1 R1 L2 R2 ...` の順に 1 行読み込みます。既定は半開区間です。`inclusive=(True, False)` のように指定すると、1 番目の区間だけ上端を含めます。ベクトルの各成分は空白区切りで 1 行に出力します。

## DP の第 n 項を高速に求める方法の探索

[`auto_guess`](docs/auto_dp.ja.md#auto_guess) に、`dp[0]` から始まるイテレーターと、ほかのパラメーターを固定したときの既知の答えを渡します。この例では、空文字列を含め、1 が隣り合わない二進文字列の個数を求めます。

```python
from collections.abc import Iterator

from cplib.tools.auto_dp import auto_guess


def counts() -> Iterator[int]:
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

result = auto_guess_word(sum, {1, 3, 7}, max_length=4, checks=[([7] * 20, 140)])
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
from math import prod

from cplib.tools.auto_dp import auto_guess_weighted_fps


def naive(word: tuple[tuple[str, int], ...]) -> list[int]:
    return [0] * len(word) + [prod(w for _, w in word)]

r = auto_guess_weighted_fps(naive, "a", checks=[([("a", 3)], [0, 3])])
assert r.status == "VALIDATED"
assert r.evaluate([("a", 5), ("a", 7)]) == [0, 0, 35]
```

### 重み付き FPS と順位別の和の自動探索

記号集合と `weights` を与えると、重みの次数と FPS の遷移の次数を別々に探索します。愚直解には（記号、整数）の組を並べたタプルを渡します。探索では重みの先頭から予算に応じた個数を優先して使います。素数を法として相異なる点を指定してください。少数の補間点を採用する前に、補間に使わなかった重みで検算します。重みが少ない場合は記号と重みの全組をアルファベットとする通常の FPS も試します。重みに関する補間を必須にするには、`weights` とともに `output="fps"` を指定します。外挿の検算には独立した入力と答えを用意してください。

```python
from math import prod

from cplib.tools.auto_dp import auto_dp


def weighted(word: tuple[tuple[str, int], ...]) -> list[int]:
    return [0] * len(word) + [prod(w * w + 1 for _, w in word)]

r = auto_dp(weighted, "a", weights=range(10**9), output="fps")
assert r.evaluate([("a", 10)]) == [0, 101]
assert r.sum_products([("a", 2)], [(1, [2])]) == [0, 0, 25]
```

各行から独立に 1 個ずつ選ぶ場合は `auto_guess_order_statistics(naive, choices=k)` を使います。既定は k=2 です。愚直解は長さ k のタプルのリストを受け取り、昇順の順位ごとの和を返します。探索時は各行が狭義単調増加する正整数列で、行をまたぐ同値を許します。法には k より大きな素数を使います。まず 1 行の入力から共通の得点多項式を補間します。次に、他の値との大小関係を保って 1 要素を動かし、出力の差から順位分布の一次因子を学習します。最後に別の入力で全順位の出力を検算します。有限回の検算では独立性や多項式であることは証明できません。

```python
from itertools import product

from cplib.tools.auto_dp import auto_guess_order_statistics


def ranks(rows: list[tuple[int, ...]]) -> list[int]:
    columns = zip(*(sorted(values) for values in product(*rows)))
    return [sum(x * x for x in col) for col in columns]

r = auto_guess_order_statistics(ranks, choices=3)
assert r.evaluate([(1, 2, 3)]) == [14]
```

生成コードは n に続いて選択肢を n 行読み、末尾の 0 も含めて各順位の答えを 1 行ずつ出力します。順位分布が分かっていれば、得点関数を指定して [sum_order_statistics](../mathematics/docs/power_sum.ja.md#sum_order_statistics) を直接呼べます。

### 木、最適値、係数列への応用

根付き木には [auto_guess_tree](docs/auto_dp.ja.md#auto_guess_tree) を使います。既定の `tree_format="postfix"` ではアルファベットを葉、`operations` を結合演算として扱います。既定値はそれぞれ `x` と `*` です。`max_nodes` は二項演算の回数です。観測したランクが根拠のある双線形表現の次元上界と一致した場合に限り `PROVEN` になります。[auto_guess_max_plus](docs/auto_dp.ja.md#auto_guess_max_plus) と [auto_guess_fps](docs/auto_dp.ja.md#auto_guess_fps) は最適化と多項式出力を実験的に検証します。いずれも最大サイズを検証用に残し、それより大きなケースだけを外部検算として数えます。

```python
from cplib.tools.auto_dp import auto_guess_tree, auto_guess_max_plus, auto_guess_fps

tree = auto_guess_tree(lambda t: t.count("x"), dimension_bound=2)
assert tree.status == "PROVEN" and tree.evaluate("xxx**") == 3
score = auto_guess_max_plus(lambda w: -w.count("b"), "ab", checks=[("b" * 100, -100)])
assert score.status == "VALIDATED"
series = auto_guess_fps(lambda w: [1, len(w)], "a")
assert series.evaluate("aaa") == [1, 3]
```

グラフ形式では `auto_dp` と `auto_guess_tree` の愚直解、検算、評価、生成コードに同じ `tree_format` を使えます。愚直解には、根を 0 として行きがけ順に頂点番号を振り直したリストを毎回新しく作って渡します。ラベルと子の順序を保って頂点番号を振り直しても、それぞれの得点が変わらないようにしてください。`output="per_element"` では頂点と一緒に得点も並べ替え、元の頂点番号順で返します。n 頂点の木なら `max_nodes` で数える辺は n-1 本です。

| 形式 | 3 頂点のパス | 子の順序 |
| --- | --- | --- |
| `"adjacency"` | `[[1], [0, 2], [1]]` | 親を除いた隣接リストの順 |
| `"edges"` | `[(0, 1), (1, 2)]` | 無向辺の入力順 |
| `"parent"` | `[-1, 0, 1]` | 頂点番号の昇順 |

```python
from cplib.tools.auto_dp import auto_dp


def root_degree(graph: list[list[int]]) -> int:
    return len(graph[0])


r = auto_dp(root_degree, tree_format="adjacency",
            checks=[([list(range(1, 21))] + [[0]] * 20, 20)])
assert r.evaluate([[1], [0, 2], [1]]) == 1
assert r.evaluate([(0, 1), (1, 2)], tree_format="edges", root=1) == 2
assert r.evaluate([1, -1, 1], tree_format="parent") == 2
```

隣接リストと辺のリストを評価するときは、`root` を省くと頂点 0 が根になります。親配列には全頂点の親を並べ、根の親を -1 とします。

頂点に使うラベルの全種類を `alphabet`（`auto_guess_tree` では `leaves`）、辺に使うラベルの全種類を `operations` に渡します。グラフ形式では両方に同じ値を使えます。1 種類の側はラベルなしの形式です。頂点が複数種類なら愚直解を `naive(tree, labels)` と書きます。`labels` は頂点番号順に並び、`alphabet` が文字列なら文字列、それ以外ではタプルです。評価は `r.evaluate(tree, labels=values)` または `r.evaluate((tree, values))`、`checks` と `validate` の各要素は `((tree, values), answer)` です。

辺が複数種類なら、辺のリストでは `(u, v, w)` と書きます。隣接リストの u 側には `(v, w)`、v 側には `(u, w)` を入れます。親配列では `(親, w)` とし、根は `(-1, None)` です。頂点ラベルを使わなければ愚直解の引数は木だけです。

```python
from cplib.tools.auto_dp import auto_dp

def total(edges: list[tuple[int, int, int]], labels: tuple[int, ...]) -> int:
    return sum(labels) + sum(w for _, _, w in edges)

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

### 判定結果と再実行

`run_tester()` と `Tester.run()` は従来どおり真偽値を返します。結果の詳細は `run_report()` で取得できます。期待出力と `is_valid` がどちらもないときは UNCHECKED とし、正しさを確認せずに実行成功として扱います。ケース処理中に補助関数で例外が起きた場合は、発生元に応じたエラーになります。結果を逐次処理するには `retain="none"` と `on_case` を組み合わせます。

```python
from cplib.tools.tester import Result, Tester

tester = Tester(solution="other.py", python_executable="pypy3",
                random_seed=42, independent_case_seeds=True,
                log_format="both", log_scope="failures")
report = tester.run_report(retain="failures")
for case in report.failures:
    print(case.case_id, case.verdict, case.stage, case.diagnostic)
    if case.verdict is Result.WA and case.input_data is not None:
        replay = tester.run_input(case.input_data, expected_output=case.expected_output)
        regenerated = tester.run_case(case.case_id, case_seed=case.case_seed)
```

独立シードを使うと、入力生成または対話ジャッジの構築前に Python のグローバルな `random` を初期化します。モジュールの可変状態や他の乱数源、解答側の動作までは再現できません。反例を縮小するときは `validate_input(candidate) is True` を確認してから `run_reference(candidate)` と `run_input()` を呼びます。入力検査関数が未定義の場合は `None` が返ります。検査などを単独で呼び出して補助処理が失敗すると `TesterError` が発生します。

JSON ログは実行ごとに `log_dir` の下に新しいディレクトリを作ります。`report.json_dir` にある `summary.json` と保存対象の `case_*.json` を参照してください。バージョン 1 では時間は秒、メモリはバイトで、未計測値は `null` です。テキストログは該当ケースのファイルだけを更新します。`log_scope="none"` で保存を無効にできます。

### 出力比較

期待出力がある場合、`comparison="auto"` は `judge.is_accepted` を使い、未定義なら完全一致で判定します。`exact`、`tokens`、`numeric`、`unordered_tokens`、`unordered_lines` を明示的に指定できます。順不同でも重複数を比較します。数値比較ではトークン数の一致と有限値を要求し、期待値 `y` に対して `abs(x-y) <= max(abs_tol, rel_tol * abs(y))` で判定します。

最適解が複数ある場合は、制約と目的関数の値を検査します。次の例では最大値を取る添字をすべて正解とします。

```python
def is_accepted(inp: str, out: str, exp: str) -> bool:
    values = list(map(int, inp.split()))
    try:
        index = int(out)
    except ValueError:
        return False
    return 0 <= index < len(values) and values[index] == values[int(exp)]
```

### 対話式の判定と計測

対話ジャッジには `query_count`、`query_limit`、`final_answer` を定義できます。`next_input` で質問だけを数えます。上限を超えると QLE になります。プロトコル違反による WA の理由は `protocol_error` に設定します。未計測のケースはクエリ数の統計から除外します。

```sh
python -m cplib.tools.tester --interactive --solution other.py --timeout 5 --judge-timeout 1 --log-format json
```

固定入力での逐次計測には [benchmark](docs/benchmark.ja.md#benchmark) を使います。インタプリタの起動時間を含めて計測し、出力は破棄します。正常終了した試行は UNCHECKED です。プロセスごとの計測に対応した環境ではピーク RSS も取得できます。

```python
from cplib.tools.benchmark import BenchmarkTarget, benchmark

targets = [BenchmarkTarget(), BenchmarkTarget("other.py", "pypy3")]
for result in benchmark(targets, ["cases/a.in"], repeat=3, timeout=2):
    print(result.target, result.median, result.peak_rss_bytes)
```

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
| [`DPSearchResult`](docs/auto_dp.ja.md#dpsearchresult) | class | 1 回の探索で選ばれたモデル、探索履歴、計測結果です。 |
| [`auto_guess_order_statistics`](docs/auto_dp.ja.md#auto_guess_order_statistics) | function | 各行から独立に選ぶときの昇順の順位ごとの和を学習します。 |
| [`auto_dp`](docs/auto_dp.ja.md#auto_dp) | function | 愚直解の答えを保存し、時間予算を目安にDPの高速な評価方法を探索します。 |
| [`auto_sequence`](docs/auto_dp.ja.md#auto_sequence) | function | 関数またはイテラブルから 0 始まりの数列を推測します。 |
| [`FrequencyFit`](docs/auto_dp.ja.md#frequencyfit) | class | 要素数に関する多項式と、各値の正の出現回数に適用して足し合わせる多項式を保持します。 |
| [`MultisetTracker`](docs/auto_dp.ja.md#multisettracker) | class | 1 個ずつ挿入・削除しながら推測式の値を維持します。 |
| [`RangeResult`](docs/auto_dp.ja.md#rangeresult) | class | 静的な区間集計、1 点更新、多重集合の追加・削除に対する探索結果。 |
| [`RangeTree`](docs/auto_dp.ja.md#rangetree) | class | 選択したモデルで 1 点代入・交換と半開区間の問い合わせを行います。 |
| [`auto_range`](docs/auto_dp.ja.md#auto_range) | function | 小さな入力に対する決定的な解法から区間の集計方法を探索します。 |

### [`auto_greedy.py`](docs/auto_greedy.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`GreedyPriority`](docs/auto_greedy.ja.md#greedypriority) | class | シミュレーション中のすべての選択で使う優先規則の候補です。 |
| [`GreedyResult`](docs/auto_greedy.ja.md#greedyresult) | class | 残った選択規則と、除外した各規則の最初の反例。 |
| [`auto_greedy`](docs/auto_greedy.ja.md#auto_greedy) | function | 安定ソートの順序、繰り返し選択する際の優先規則、名前付きの候補解法を探索します。 |

### [`auto_qubo.py`](docs/auto_qubo.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`BinaryOptimizationResult`](docs/auto_qubo.ja.md#binaryoptimizationresult) | class | 最適値と元の二値変数への割り当て。利用可能な解法がない場合は FAILED。 |
| [`auto_qubo`](docs/auto_qubo.ja.md#auto_qubo) | function | n 個の二値変数の整数得点の和を最適化します。一部の値を固定できます。 |

### [`benchmark.py`](docs/benchmark.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`BenchmarkTarget`](docs/benchmark.ja.md#benchmarktarget) | class | 解答ファイルとインタプリタの組です。 |
| [`Measurement`](docs/benchmark.ja.md#measurement) | class | 1 回分の計測結果です。 |
| [`BenchmarkReport`](docs/benchmark.ja.md#benchmarkreport) | class | 各試行の結果と正常終了した試行の統計です。単位は秒とバイトです。 |
| [`benchmark`](docs/benchmark.ja.md#benchmark) | function | 同じ入力ファイルを変更せず、各対象を順番に実行します。 |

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
| [`MainRun`](docs/tester.ja.md#mainrun) | class | 解答プロセスを 1 回実行した結果です。 |
| [`CaseResult`](docs/tester.ja.md#caseresult) | class | 1 ケースの判定結果、入出力、任意の計測値です。 |
| [`RunReport`](docs/tester.ja.md#runreport) | class | 集計結果と、実行順に保持したケースです。 |
| [`TesterError`](docs/tester.ja.md#testererror) | class | 補助処理の失敗を表す例外です。判定、発生箇所、時間超過の有無を保持します。 |
| [`Tester`](docs/tester.ja.md#tester) | class | 自動生成したケース、固定ケース、対話型ケースをローカルで実行します。 |
| [`run_tester`](docs/tester.ja.md#run_tester) | function | キーワード引数を指定して `Tester` を実行します。 |
| [`record_cases`](docs/tester.ja.md#record_cases) | function | ``cases`` モードで使用する固定入力/出力ファイルを作成します。 |

### [`type.py`](docs/type.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Comparable`](docs/type.ja.md#comparable) | class | 厳密な弱順序を定義する型のためのプロトコル。 |
