<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization

[English](README.md)

`cplib.optimization` には、数理最適化、組合せ探索、凸最適化の機能が含まれています。

線形の目的関数や制約を扱うには [`linear`](docs/linear.ja.md)、リテラルからなる節の充足可能性を判定するには [`sat`](docs/sat.ja.md)、容量の範囲内で品物を選ぶには [`knapsack`](docs/knapsack.ja.md) を使います。シグネチャ、使用例、計算量については [API リファレンス](#api-リファレンス) を参照してください。

ソルバーと結果型は `cplib.optimization` から直接インポートします。`from cplib.optimization.exactcover import ExactCover` のような旧形式のインポートは、`from cplib.optimization import ExactCover` に変更してください。`integer`、`lowdim`、`isotonic`、`maxsat`、`setcover`、`smawk` からのインポートも同様に変更します。

## 線形計画法と整数計画法

```python
from cplib.optimization import IntegerProgramming, LinearProgramming

for model in (LinearProgramming(2, exact=True), IntegerProgramming(2)):
    model.add_leq([2, 1], 4)
    model.add_leq([1, 2], 4)
    result = model.maximize([3, 2])
    print(result.status, result.value, result.solution)
    # LP gives 20/3 at (4/3, 4/3). ILP gives 6 at (2, 0).
```

- 既定ではすべての変数に非負制約があります。`set_bounds(i, lower, upper)` で上下限を指定し、制限を設けない側には `None` を渡します。制約は `add_leq`、`add_geq`、`add_eq` で追加します。同じモデルに対して `maximize(c)` や `minimize(c)` を繰り返し呼び出せます。
- 係数行列が密な線形計画問題では、既定で浮動小数点演算を使い、絶対許容誤差は 1e-9 です。係数の大きさにばらつきがある場合や厳密解が必要な場合は、整数または `cplib.mathematics.rational.Rational` で値を渡し、`exact=True` を指定してください。
- 小規模な混合整数計画問題には `IntegerProgramming(n, integer_variables=[...])` を使います。既定ではすべての変数が整数です。`set_binary(i)` は変数 `i` が取れる値を 0 と 1 に限定します。分枝限定法では有理数の厳密演算を使います。探索するノード数の上限は既定で 10,000 です。終了が保証される場合（整数領域が有限など）に限り、`node_limit=None` を指定してください。
- `value` と `solution` を使う前に `result.status` を確認してください。選択した計算方法で最適性が保証されるのは `OPTIMAL` の場合だけです。`INFEASIBLE` は制約を満たす解が存在しないこと、`UNBOUNDED` は目的関数をいくらでも改善できることを表します。どちらの場合も解は返りません。`LIMIT` の場合は、探索を打ち切るまでに見つかった最良の実行可能解が返ることがあります。
- `linear_programming_2d(rows, (p, q))` は、`a*x + b*y <= c` を表す整数の 3 つ組 `(a, b, c)` を受け取ります。既定ではどちらの変数にも上限・下限を設けません。
- `linear_programming_3d(rows, (p, q, r))` も同様に、`a*x + b*y + c*z <= d` を表す 4 つ組 `(a, b, c, d)` を受け取ります。現在の解が制約を満たさない場合は、その制約の境界平面上で変数を 1 つ消去します。最小化には `minimize=True`、毎回同じ順序で制約をシャッフルするには `seed=0` を指定します。浮動小数点入力は厳密な二進有理数に変換されるため、演算コストが増える場合があります。

## プロジェクト選択

`ProjectSelection(n)` は、選んだプロジェクトの利益の合計から不一致コストを引いた純利益を最大化します。`add_profit(i, value)` でプロジェクト `i` の利益を整数で指定します。負の値を指定すると、その絶対値が費用になります。`imply(i, j)` は、`i` を選ぶなら `j` も選ぶという制約を加えます。`add_disagreement_cost(i, j, cost)` は、片方だけを選んだときにかかる費用を非負整数で指定します。利益や費用は呼び出すたびに加算されます。`solve()` の戻り値の `value` は最大純利益、`selected` は各プロジェクトを選んだかどうかを示す真偽値のリストです。`selected` で選ばれたプロジェクトは、どの最適解にも含まれます。

## 二値変数の二次費用

[reduce_binary_quadratic](docs/quadratic.ja.md#reduce_binary_quadratic) は、隣接する変数が 2 個以下の変数について最小値を取り、順に消去します。森や閉路ではすべて消去できます。変数が残る場合は [minimize_binary_quadratic](docs/project_selection.ja.md#minimize_binary_quadratic) で変数反転と最小カットへの帰着を試せます。残りの費用に消去時の定数を加え、`restore` で変数の値を復元します。得点関数を受け取って解法を選ぶ [auto_qubo](../tools/docs/auto_qubo.ja.md#auto_qubo) も利用できます。

## 変数消去 DP

[variable_elimination](docs/elimination.ja.md#variable_elimination) は局所的な整数得点の総和を最小化または最大化します。変数ごとに選択肢の数を指定できます。変数番号のタプルと、最後の変数が最も速く変化する `itertools.product` 順の一次元の得点表を組にして渡します。1 つの表に含める変数の個数は任意です。選択肢がそれぞれ 2 個と 3 個の変数なら、選択 `(x, y)` の得点は添字 `3*x + y` の要素です。

```python
from cplib.optimization import variable_elimination

terms = [((0, 1), [5, 3, 7, 4, 6, -2]), ((0,), [0, 1])]
r = variable_elimination([2, 3], terms)
assert r is not None and (r.value, r.assignment) == (-1, [1, 2])
best = variable_elimination([2, 3], terms, objective='max', decomposition=r.decomposition)
assert best is not None and best.value == 7
```

各表に含まれる変数同士をすべて結んで[木分解](../graph/docs/treewidth.ja.md#tree_decomposition)を構築します。各表の変数がいずれかのバッグに収まれば分解を再利用できます。各バッグの状態数は含まれる変数の選択肢数の積で、その総和が `states` です。得られた幅が `max_width`（既定値 12）を超えるか、総状態数が `max_states`（既定値 2²²）を超えると `None` を返します。成功時には必ず厳密な最適値とそれを達成する割り当てを返します。

## 組合せ探索

各変数が 0 以上 M 以下の整数で M が小さいときに [BoundedIntegerTwoSatSolver](docs/sat.ja.md#boundedintegertwosatsolver) を使えます。変数ごとに `x >= t` という M 個の条件を真偽値で表します。例えば、非負整数について `x + y >= 3` は、`x >= 1 または y >= 3`、`x >= 2 または y >= 2`、`x >= 3 または y >= 1` の 3 条件をすべて満たすことと同じです。[ABC277 Ex](../../test/atcoder/abc277ex/bounded_integer_two_sat.py) に使用例があります。

```python
from cplib.optimization import BoundedIntegerTwoSatSolver

solver = BoundedIntegerTwoSatSolver(2, 4)
solver.add_sum(0, 1, 5, 5)
solver.add_difference(0, 1, 1, 1)
assert solver.solve() == [3, 2]
```

[EDPC D](../../test/atcoder/dpd/knapsack.py) と [EDPC E](../../test/atcoder/dpe/knapsack.py) は `knapsack` を直接使います。各品物を 1 回だけ選べるときは、[EDPC X](../../test/atcoder/dpx/knapsack.py) のように選択直前の重量を `limits` で制限したり、[TDPC H](../../test/atcoder/tdpch/knapsack.py) のように使える色の数を `groups` と `max_groups` で制限したりできます。

```python
from cplib.optimization import ExactCover, MaxSatSolver

cover = ExactCover(2, secondary=1)
for row in ([0, 2], [1, 2], [0, 1]):
    cover.add_row(row)
assert cover.solve() == [2]

sat = MaxSatSolver(2)
sat.add_hard_clause([(0, False), (1, False)])
sat.add_soft_clause([(0, True)], weight=10)
sat.add_soft_clause([(1, True)], weight=7)
assert sat.solve().value == 10
```

`ExactCover(primary, secondary=0)` は、主列、副列の順に列番号を割り当てます。各主列はちょうど 1 回、各副列は高々 1 回覆う必要があります。`solve()` は選んだ行の ID のリストまたは `None` を返し、`solutions()` はすべての被覆を列挙します。`count()` は被覆の個数を数えます。同じ内容の行も追加した順序で区別します。

`WeightedSetCover(n)` は、n 個の要素をそれぞれ少なくとも 1 回覆うように、合計コストが最小になる集合の組合せを求めます。候補の集合を `add_set(elements, cost)` で登録します。すべてのコストを既定値の 1 にすると、選ぶ集合の個数を最小化できます。`solve()` の戻り値の `cost` は合計コスト、`selected` は選んだ集合の ID のリストです。全要素を覆えない場合は `None` を返します。集合どうしが重なっていても構いません。ビットマスク DP を使うため、n が小さい問題に適しています。

`MaxSatSolver` はリテラルを `(variable, desired_value)` の組で受け取ります。すべてのハード節を満たす必要があります。スコアは満たしたソフト節の重みの合計で、各重みは非負整数です。ハード節が矛盾する場合、`value` と `assignment` はどちらも `None` です。どちらのソルバーも最悪時は指数時間です。

## 単調回帰、行列の各行の最小値、差分制約

- `isotonic_regression(values, weights=None)` は、重み付き二乗誤差を最小にする非減少列を求めます。観測値には整数または有限の `Rational`、重みには正の整数を指定します。算術演算の回数は線形で、厳密な `Rational` 値を返します。非増加列を求めるには `increasing=False` を指定します。`IsotonicRegression.append(value, weight=1)` は近似列の末尾の値を償却定数時間で返します。`fitted()` は各ブロックを展開して近似列を返します。
- `smawk(rows, columns, value)` は、全単調行列の各行で最小値をとる最も左の列を O(rows + columns) 回の評価で求めます。`min_plus_convolution_convex(a, b)` は、任意の整数列 a と離散凸列 b の min-plus 畳み込みを線形時間で計算します。
- `DifferenceConstraints(n).add_leq(i, j, c)` は `x[i] - x[j] <= c` を表します。下限や等式には `add_geq` と `add_eq` を使います。`solve()` は実行可能な整数割り当て、または `None` を返します。`upper_bounds(s)` は各 `x[i] - x[s]` の最小上界を返し、差が上に有界でない場合は `None` を返します。いずれかの連結成分が実行不可能な場合は `ValueError` が発生します。

## 単峰探索と幾何学的中央値

探索関数は閉区間上の `(f, left, right)` を受け取り、最小値を取る座標を返します。最大値を求めるには、`ternary_search`、`golden_section_search`、`fibonacci_search` に `maximize=True` を指定します。最適値が一定となる区間の外側では、関数が厳密に単調であると仮定します。

- 実数区間には `ternary_search` と `golden_section_search` を使います。黄金分割探索では、各ステップで関数値を再利用します。
- 整数区間には `fibonacci_search` と `discrete_convex_minimize` を使います。どちらも最適値を取る最左の点を返します。後者は離散凸関数の隣接する値を比較します。
- `geometric_median(points, weights=None)` は、重み付きユークリッド距離の総和を最小化する平面上の点を近似的に返します。ステップ幅の許容誤差と反復上限は `eps` と `iterations` で調整します。最後の反復結果は近似値の場合があります。

## API リファレンス

### [`convex.py`](docs/convex.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`ternary_search`](docs/convex.ja.md#ternary_search) | function | 区間 [left, right] 上の単峰関数が極値を取る位置を近似します。 |
| [`golden_section_search`](docs/convex.ja.md#golden_section_search) | function | ternary_search と同じ仮定のもとで、極値を取る位置を近似します。 |
| [`discrete_convex_minimize`](docs/convex.ja.md#discrete_convex_minimize) | function | [left, right] で離散凸関数が最小値を取る最も左の点を返します。 |
| [`fibonacci_search`](docs/convex.ja.md#fibonacci_search) | function | フィボナッチ探索で、区間 [left, right] 内で最適値をとる最も左の整数を返します。 |
| [`geometric_median`](docs/convex.ja.md#geometric_median) | function | ユークリッド距離の重み付き総和を最小化する点を近似します。 |
| [`IsotonicRegression`](docs/convex.ja.md#isotonicregression) | class | 平均値の順序が逆転した隣接ブロックをまとめ、連続する観測値に単調な列を当てはめます。 |
| [`isotonic_regression`](docs/convex.ja.md#isotonic_regression) | function | 重み付き最小二乗法で単調な列を当てはめます。既定の重みはすべて 1 です。 |

### [`cover.py`](docs/cover.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`ExactCover`](docs/cover.ja.md#exactcover) | class | 主列をちょうど 1 回ずつ、副列を高々 1 回ずつ覆います。 |
| [`SetCoverResult`](docs/cover.ja.md#setcoverresult) | class | 最小の合計コストと、選んだ集合の ID を追加順に並べた列。 |
| [`WeightedSetCover`](docs/cover.ja.md#weightedsetcover) | class | 各要素を少なくとも 1 回覆うように集合を選び、整数コストの合計を最小化します。 |

### [`difference_constraints.py`](docs/difference_constraints.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`DifferenceConstraints`](docs/difference_constraints.ja.md#differenceconstraints) | class | 符号の制限がない整数変数に対する差分制約 x[i] - x[j] <= bound を表します。 |

### [`elimination.py`](docs/elimination.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`EliminationResult`](docs/elimination.ja.md#eliminationresult) | class | 最適値、それを達成する割り当ての一例、木分解、全バッグの総状態数を保持します。 |
| [`variable_elimination`](docs/elimination.ja.md#variable_elimination) | function | 有限個の値を取る変数に対し、整数得点表の総和を最適化し、割り当てを復元します。 |

### [`knapsack.py`](docs/knapsack.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`SubsetSumResult`](docs/knapsack.ja.md#subsetsumresult) | class | 半分全列挙で部分和問題を解いた結果。 |
| [`subset_sum_meet_in_the_middle`](docs/knapsack.ja.md#subset_sum_meet_in_the_middle) | function | 和がちょうど ``target`` となる部分集合を 1 つ求めます。 |
| [`maximum_subset_sum_at_most_meet_in_the_middle`](docs/knapsack.ja.md#maximum_subset_sum_at_most_meet_in_the_middle) | function | 和が ``limit`` 以下の部分集合のうち、和が最大のものを求めます。 |
| [`KnapsackItem`](docs/knapsack.ja.md#knapsackitem) | class | ナップサック問題の各形式に共通する品物の情報。 |
| [`KnapsackResult`](docs/knapsack.ja.md#knapsackresult) | class | 選んだ品物の個数も復元するナップサック問題の結果。 |
| [`bounded_knapsack_small_values`](docs/knapsack.ja.md#bounded_knapsack_small_values) | function | 各品物の価値が小さい場合に、個数制限付きナップサック問題の最適値を返します。 |
| [`knapsack`](docs/knapsack.ja.md#knapsack) | function | 重さの合計が上限以下となる範囲で、価値の合計の最大値を返します。 |
| [`fractional_knapsack`](docs/knapsack.ja.md#fractional_knapsack) | function | 品物を分割して選べる場合に、価値の合計の最大値を返します。 |
| [`subset_sum_bitset`](docs/knapsack.ja.md#subset_sum_bitset) | function | ``limit`` 以下の実現可能な部分和を Python の整数の各ビットで表します。 |

### [`linear.py`](docs/linear.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`OptimizationResult`](docs/linear.ja.md#optimizationresult) | class | 目的関数値と主問題の最適解、または、それらが返らない場合にその理由を表すステータス。 |
| [`LinearProgramming`](docs/linear.ja.md#linearprogramming) | class | 係数行列が密な線形計画問題を二段階シンプレックス法で解きます。 |
| [`IntegerProgramming`](docs/linear.ja.md#integerprogramming) | class | 線形緩和で厳密な限界値を求め、双対シンプレックス法で前回の解を再利用しながら、有理数係数の混合整数線形計画問題を解きます。 |
| [`linear_programming_2d`](docs/linear.ja.md#linear_programming_2d) | function | 上下限のない実数変数 x、y について、整数係数の制約 a*x + b*y <= c のもとで p*x + q*y を最適化します。 |
| [`linear_programming_3d`](docs/linear.ja.md#linear_programming_3d) | function | 上下限のない実数変数 x、y、z について、制約 a*x + b*y + c*z <= d のもとで線形関数を最適化します。 |

### [`monge.py`](docs/monge.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`smawk`](docs/monge.ja.md#smawk) | function | 関数で与えられる行列の各行について、最小値を取る最も左の列を返します。 |
| [`min_plus_convolution_convex`](docs/monge.ja.md#min_plus_convolution_convex) | function | 有効な添字 j について c[k] = min(a[j] + b[k-j]) を計算します。b は凸な数列とします。 |
| [`min_plus_convolution_convex_convex`](docs/monge.ja.md#min_plus_convolution_convex_convex) | function | 離散凸な 2 列の min-plus 畳み込みを計算します。 |
| [`aliens_minimize`](docs/monge.ja.md#aliens_minimize) | function | ペナルティ付きの最適化から選択数を指定した最小値を求めます（Alien Trick）。 |
| [`monotone_minima`](docs/monge.ja.md#monotone_minima) | function | 単調行列の各行で最小値をとる最も左の列を求めます。 |

### [`project_selection.py`](docs/project_selection.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`ProjectSelectionResult`](docs/project_selection.ja.md#projectselectionresult) | class | 最大純利益と、プロジェクト ID ごとの選択の有無を示す真偽値の列。 |
| [`ProjectSelection`](docs/project_selection.ja.md#projectselection) | class | 前提条件を満たす選択のうち、符号付きの利益の合計から選択の不一致に伴うコストを引いた値を最大化します。 |
| [`BinarySubmodularResult`](docs/project_selection.ja.md#binarysubmodularresult) | class | 最小費用と、それを達成するビットの割り当ての一例。 |
| [`BinarySubmodularMinimizer`](docs/project_selection.ja.md#binarysubmodularminimizer) | class | 二値変数に対する有限の整数費用の総和を最小化します。負の費用も扱えます。 |
| [`minimize_binary_quadratic`](docs/project_selection.ja.md#minimize_binary_quadratic) | function | 各組 (i,j,w) の w*x[i]*x[j] と線形項の和を、ビット反転と最小カットで最小化します。 |

### [`quadratic.py`](docs/quadratic.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`BinaryQuadraticReduction`](docs/quadratic.ja.md#binaryquadraticreduction) | class | 変数消去後の目的関数と、元の変数の値を復元するための情報。 |
| [`reduce_binary_quadratic`](docs/quadratic.ja.md#reduce_binary_quadratic) | function | 二値変数の二次費用で、隣接する変数が 2 個以下の変数を最小化して消去します。 |

### [`sat.py`](docs/sat.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`TwoSatResult`](docs/sat.ja.md#twosatresult) | class | 2-SAT の求解結果。 |
| [`TwoSatSolver`](docs/sat.ja.md#twosatsolver) | class | 強連結成分に基づく 2-SAT ソルバー。 |
| [`BoundedIntegerTwoSatSolver`](docs/sat.ja.md#boundedintegertwosatsolver) | class | 値域が限られた整数変数 2 個の和や差に上下限を指定し、2-SAT で解きます。 |
| [`ThreeSatResult`](docs/sat.ja.md#threesatresult) | class | 3-SAT の求解結果。 |
| [`CnfSatResult`](docs/sat.ja.md#cnfsatresult) | class | 3-SAT への帰着で解いた一般の CNF-SAT の結果。 |
| [`ThreeSatSolver`](docs/sat.ja.md#threesatsolver) | class | 単位伝播付きのバックトラック探索を反復処理で実装した 3-SAT ソルバー。 |
| [`CnfSatSolver`](docs/sat.ja.md#cnfsatsolver) | class | Tseitin 型の変換で 3-SAT に帰着する一般の CNF-SAT ソルバー。 |
| [`MaxSatResult`](docs/sat.ja.md#maxsatresult) | class | 満たしたソフト節の重みの最大合計と、その値を達成する割り当て。ハード節を同時に満たせない場合はどちらも None です。 |
| [`MaxSatSolver`](docs/sat.ja.md#maxsatsolver) | class | すべてのハード節を満たしつつ、満たしたソフト節の重みの合計を最大化します。 |
