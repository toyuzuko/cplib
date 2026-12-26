<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.algorithm

[English](README.md)

`cplib.algorithm` には、競技プログラミングでよく使うアルゴリズムが含まれています。ナップサックと SAT のソルバーは [`optimization`](../optimization/README.ja.md) に移動しました。以前のインポートパスも引き続き利用できます。

シグネチャ、使用例、計算量については[API リファレンス](#api-リファレンス)を参照してください。

## アルゴリズムの選び方

| 用途 | API・モジュール | 注意点 |
| --- | --- | --- |
| 条件の真偽が切り替わる境界を探す | [`binary_search`](docs/bisearch.ja.md#binary_search) | 判定結果が一度だけ切り替わる区間で、偽になる端点と真になる端点を指定します。 |
| ソート済みの列で指定した値の出現回数を数える | [`bisect_left`](docs/bisearch.ja.md#bisect_left) と [`bisect_right`](docs/bisearch.ja.md#bisect_right) | `bisect_right` の戻り値から `bisect_left` の戻り値を引くと出現回数になります。どちらの戻り値も列の長さと等しくなることがあります。 |
| 条件を初めて満たす更新回数をクエリごとに求める | [`ParallelBinarySearch`](docs/bisearch.ja.md#parallelbinarysearch) | 一度成立した条件は、その後の更新でも成立し続ける必要があります。 |
| 区間クエリをオフラインで並べ替える | [`Mo`](docs/mo.ja.md#mo) または [`RollbackMo`](docs/mo.ja.md#rollbackmo) | 任意の要素を削除するより直前の変更を取り消す方が簡単な場合は `RollbackMo` が適しています。 |
| 列をソートする、複数の列を結合する | [`sort`](docs/sort.ja.md) | 入力が書き換わるか、事前にソートが必要かを確認してください。 |
| 閉路のないゲームを解く | [ゲーム木探索](docs/game.ja.md) | 手番によって合法手が変わる場合は手番も状態に含めます。 |

## クイックスタート

23 個の荷物を 5 回以内で運ぶには、1 回に何個運べれば十分でしょうか。1 回に運べる個数の上限を `capacity` とし、条件を満たす最小の `capacity` を二分探索で求めます。

```python
from cplib.algorithm import binary_search

capacity = binary_search(0, 23, lambda size: 5 * size >= 23)
assert capacity == 5
```

貪欲法を使うには、その問題で常に最適解が得られることを証明する必要があります。たとえば額面が 1、3、4 の硬貨で合計 6 を作るとき、大きい順に選ぶと 4、1、1 の 3 枚になります。[動的計画法](docs/dp.ja.md#minimum_coin_count)で求めた最適解は 3 の硬貨 2 枚です。

```python
from cplib.algorithm import greedy_coin_count, minimum_coin_count

coins = [1, 3, 4]
assert greedy_coin_count(coins, 6) == 3
assert minimum_coin_count(coins, 6) == 2
```

LIS、LCS、スライディングウィンドウは [`sequence`](../sequence/README.ja.md) を参照してください。以前のインポートパスからも使えるソルバーの詳細は [`knapsack`](../optimization/docs/knapsack.ja.md) と [`sat`](../optimization/docs/sat.ja.md) で説明しています。

## ゲーム木探索

特定のプレイヤーから見た得点を扱うには `minimax` を使います。手番が交互に移る場合、`negamax` はその手で得る点数から相手の評価値を引きます。どちらにも操作と遷移先の組を渡し、第 3 要素としてその手の得点を追加できます。次の例では両端のいずれかから数を 1 個ずつ取り、各自が自分の得点から相手の得点を引いた差を最大化します。

```python
from cplib.algorithm import negamax

numbers = (10, 80, 90, 30)

def moves(interval):
    l, r = interval
    yield 'left', (l + 1, r), numbers[l]
    yield 'right', (l, r - 1), numbers[r - 1]

result = negamax((0, 4), moves, lambda interval: 0 if interval[0] == interval[1] else None)
assert (result.value, result.move) == (10, 'right')
```

終局時にだけ得点が決まる場合、[AlphaBetaSearch](docs/game.ja.md#alphabetasearch) は枝刈りを行い、評価値の上下界を再利用します。[ProofNumberSearch](docs/game.ja.md#proofnumbersearch) は AND/OR 木で命題の真偽を判定します。通常ルールの不偏ゲームの 1 局面には [grundy_number](docs/game.ja.md#grundy_number) が使えます。局面の反復で対局が続きうる場合は[後退解析](../graph/docs/game.ja.md#retrograde_analysis)を参照してください。

## API リファレンス

### [`bisearch.py`](docs/bisearch.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`binary_search`](docs/bisearch.ja.md#binary_search) | function | 整数上の単調な判定関数が真偽を変える境界を求めます。 |
| [`float_binary_search`](docs/bisearch.ja.md#float_binary_search) | function | 実数上の単調な判定関数が真偽を変える境界の近似値を求めます。 |
| [`bisect_left`](docs/bisearch.ja.md#bisect_left) | function | ``arr[i] >= x`` を満たす最初の添字 ``i`` を返します。 |
| [`bisect_right`](docs/bisearch.ja.md#bisect_right) | function | ``arr[i] > x`` を満たす最初の添字 ``i`` を返します。 |
| [`ParallelBinarySearch`](docs/bisearch.ja.md#parallelbinarysearch) | class | 同じ更新列に対して、各クエリの条件を初めて満たす更新回数をまとめて求めます。 |

### [`dp.py`](docs/dp.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`fibonacci_number`](docs/dp.ja.md#fibonacci_number) | function | フィボナッチ型数列の第 n 項を返します。 |
| [`minimum_coin_count`](docs/dp.ja.md#minimum_coin_count) | function | 各種類の硬貨を何枚でも使えるとき、金額 ``amount`` を作るのに必要な最小枚数を返します。 |
| [`matrix_chain_multiplication_cost`](docs/dp.ja.md#matrix_chain_multiplication_cost) | function | 連鎖行列積に必要なスカラー乗算の最小回数を返します。 |
| [`optimal_binary_search_tree_cost`](docs/dp.ja.md#optimal_binary_search_tree_cost) | function | 最適な二分探索木における最小期待検索コストを返します。 |

### [`game.py`](docs/game.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`grundy_number`](docs/game.ja.md#grundy_number) | function | メモ化した帰りがけ順の探索で、動けない側が負けるゲームの Grundy 数を求めます。 |
| [`GameSearchResult`](docs/game.ja.md#gamesearchresult) | class | 最適な評価値と、列挙順で最初の最善手です。 |
| [`minimax`](docs/game.ja.md#minimax) | function | 閉路のないゲームを特定のプレイヤーの視点で解きます。 |
| [`negamax`](docs/game.ja.md#negamax) | function | 交互手番のゲームで、その手の得点から相手の評価値を引いた値を最大化します。 |
| [`AlphaBetaSearch`](docs/game.ja.md#alphabetasearch) | class | Negamax による αβ 枝刈りと上下界の再利用で終局まで探索します。 |
| [`ProofResult`](docs/game.ja.md#proofresult) | class | 命題の真偽と、該当する場合は根での証明に使える手です。 |
| [`ProofNumberSearch`](docs/game.ja.md#proofnumbersearch) | class | 証明数または反証数に基づいて葉を選び、命題を証明または反証します。 |

### [`greedy.py`](docs/greedy.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`maximum_profit`](docs/greedy.ja.md#maximum_profit) | function | ``i < j`` の場合の最大差 ``prices[j] - prices[i]`` を返します。 |
| [`greedy_coin_count`](docs/greedy.ja.md#greedy_coin_count) | function | 標準的な貪欲アルゴリズムによって選択された硬貨の数を返します。 |
| [`max_non_overlapping_intervals`](docs/greedy.ja.md#max_non_overlapping_intervals) | function | 互いに重ならないように選べる区間の最大数を返します。 |
| [`huffman_encoded_length`](docs/greedy.ja.md#huffman_encoded_length) | function | ハフマン符号化における最小の符号化長を返します。 |

### [`mo.py`](docs/mo.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`hilbert_order`](docs/mo.ja.md#hilbert_order) | function | 正方形グリッド内の点のヒルベルト曲線添字を返します。 |
| [`Mo`](docs/mo.ja.md#mo) | class | 半開区間のクエリを Mo のアルゴリズムに従って並べ替えます。 |
| [`HilbertMo`](docs/mo.ja.md#hilbertmo) | class | ヒルベルト順にクエリを並べ替える Mo のアルゴリズムの一種です。 |
| [`RollbackMo`](docs/mo.ja.md#rollbackmo) | class | 削除操作のないデータ構造向けにロールバックを使う Mo のアルゴリズムです。 |

### [`search.py`](docs/search.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`solve_n_queens`](docs/search.ja.md#solve_n_queens) | function | 固定されたクイーンの位置を保ったまま、N クイーン問題の解を 1 つ返します。 |
| [`sliding_puzzle_distance`](docs/search.ja.md#sliding_puzzle_distance) | function | 長方形のスライドパズルを解くのに必要な最小手数を返します。 |

### [`sort.py`](docs/sort.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`insertion_sort`](docs/sort.ja.md#insertion_sort) | function | 指定した間隔で取り出した各部分列を挿入ソートしたコピーを返します。 |
| [`bubble_sort`](docs/sort.ja.md#bubble_sort) | function | バブルソートを使用して安定なソート済みコピーを返します。 |
| [`selection_sort`](docs/sort.ja.md#selection_sort) | function | 選択ソートを使用してソートされたコピーを返します。 |
| [`shell_sort`](docs/sort.ja.md#shell_sort) | function | シェルソートを使用してソートされたコピーを返します。 |
| [`merge_sort`](docs/sort.ja.md#merge_sort) | function | 指定された比較関数を使用して、配列 ``arr`` の安定ソートされたコピーを返します。 |
| [`intro_sort`](docs/sort.ja.md#intro_sort) | function | 指定された比較関数を使用して、introsort アルゴリズムでソートされたコピーを返します。 |
| [`includes_sorted`](docs/sort.ja.md#includes_sorted) | function | ソート済みの ``values`` がソート済みの ``targets`` をすべて含むかを判定します。 |
| [`sorted_set_union`](docs/sort.ja.md#sorted_set_union) | function | ソート済みで重複のない 2 列の和集合を返します。 |
| [`sorted_set_intersection`](docs/sort.ja.md#sorted_set_intersection) | function | 2 つのソート済みで重複のない列の共通部分を求めます。 |
| [`sorted_set_difference`](docs/sort.ja.md#sorted_set_difference) | function | ソート済みセットの差集合 ``a - b`` を返します。 |
| [`sorted_set_symmetric_difference`](docs/sort.ja.md#sorted_set_symmetric_difference) | function | ソート済みで重複のない 2 列の対称差を返します。 |
| [`counting_sort`](docs/sort.ja.md#counting_sort) | function | 計数ソートで値を昇順に並べて返します。 |
| [`partition`](docs/sort.ja.md#partition) | function | 最後の要素をピボットとして分割したコピーを返します。 |
| [`quick_sort`](docs/sort.ja.md#quick_sort) | function | 反復版 Lomuto クイックソートを使用してソート済みのコピーを返します。 |
| [`minimum_cost_sort`](docs/sort.ja.md#minimum_cost_sort) | function | 昇順に並べ替えるために必要な交換コストの最小値を返します。 |
