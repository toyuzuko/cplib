<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.sequence

[English](README.md)

`cplib.sequence` には、列・区間クエリ・順列のアルゴリズムがあります。

2 つの列の比較には [`alignment`](docs/alignment.ja.md)、連続区間の処理には [`window`](docs/window.ja.md)、途中の要素を飛ばせる部分列の処理には [`subseq`](docs/subseq.ja.md) を使います。シグネチャ、使用例、計算量については[API リファレンス](#api-リファレンス)を参照してください。

公開 API は `cplib.sequence` または以下の各モジュールから直接インポートできます。すべての公開関数・クラス・メソッドの docstring には、実行可能な例があります。

```python
from cplib.sequence import SuffixMaxSum, bit_lcs_length, lcs, shortest_sum_at_least

sums = SuffixMaxSum()
assert [sums.push(x) for x in [3, 1, 4]] == [3, 4, 12]
assert shortest_sum_at_least([2, -1, 2], 3) == 3
assert lcs("abcde", "ace") == ["a", "c", "e"]
assert bit_lcs_length("abcde", "ace") == 3
```

- `alignment` では編集距離や最長共通部分列（LCS）を求められます。LCS を復元するには `lcs` を使います。長さだけを求める場合は、要素の一致判定だけで使える `lcs_length` が便利です。要素がハッシュ可能で種類が少ない場合は `bit_lcs_length` が適しています。
- `stack` では、各要素について、それより小さい要素や大きい要素のうち最も近いものを左右それぞれで探せます。等しい値も候補に含めるには `strict=False` を指定します。該当する要素がなければ、左側では `-1`、右側では `n` が添字として返ります。全区間にわたる最小値や最大値の総和も計算できます。区間の長さ別に集計した場合、添字 `k - 1` が長さ `k` に対応します。`SuffixMinSum` と `SuffixMaxSum` は、要素を追加するたびに全接尾辞の最小値や最大値の総和を更新します。重みを指定すると、その位置から始まる接尾辞に適用されます。
- `window` では、幅を固定して区間をずらしながら最小値や最大値を求めたり、条件に応じて区間の長さを変えたりできます。`sliding_argmin` と `sliding_argmax` は元の配列での添字を返します。最小値や最大値を取る位置が複数あれば、最も左の位置を選びます。`shortest_sum_at_least` は負の値を含む配列にも使えます。条件を満たす空でない区間がなければ 0 を返します。`count_sum_at_most` には非負の値だけを渡してください。
- `subseq` は整数列の最長増加部分列（LIS）を扱います。最長非減少部分列を求めるには `strict=False` を指定してください。`offline_prefix_lis` のクエリ `(r, x)` は `arr[:r]` のうち値が `x` 以下の要素を対象にします。
- `permutation` は、0 始まりの順列の合成、逆置換、巡回置換への分解、べき乗を扱います。`compose_permutations(p, q)` は、先に `q` を適用します。辞書順順位は 0 から始まり、最大値は n! - 1 です。
- `rangestat` は順序統計量、異なる値の個数、過半数を占める値、最頻値に関するクエリを扱います。非負整数配列では、`StaticRangeOrderQuery.sum_k_smallest(l, r, k)` と `sum_k_largest(l, r, k)` を使って、`arr[l:r]` の小さい方または大きい方からちょうど `k` 個の要素の和を O(log V) 時間で求められます。
- `rangeoffline` では、区間ごとの転倒数、mex、部分集合の XOR に関するクエリを一括処理します。`OfflineStaticRangeXorBasisQuery` は、指定した値を XOR で作れるかどうかの判定、XOR の最大値の計算、2 元体上の階数の計算に対応します。
- `rangelis` は、順列の部分区間に対する LIS クエリに対応します。

階数とは、区間内のすべての値を XOR で表すのに必要な基底ベクトルの本数です。例えば `[3, 5, 6]` では 3 と 5 は互いに独立で、`3 ^ 5 == 6` です。したがって階数は 2 で、部分集合の XOR として得られる値は 0 を含めて 2² = 4 通りです。

[ABC223 H](../../test/atcoder/abc223h/range_xor_basis.py) では、1 始まりの閉区間を 0 始まりの半開区間に変換してから `solve` を呼び出します。空集合の XOR は常に 0 です。

## 旧実装からの移行

`cartesian_tree` と `largest_rectangle_area` は `cplib.sequence` または `cplib.sequence.stack` からインポートしてください。以前 `rangestat` にあった LIS とオフラインクエリは、それぞれ `rangelis` と `rangeoffline` に移りました。以前は、和の下限が 0 以下のとき、最短区間を求める際に空区間も候補に含めていました。現在の `shortest_sum_at_least` は、この場合に下限以上の要素が 1 つでもあれば 1、なければ 0 を返します。

| 旧名称 | 現在の名称 |
| --- | --- |
| `longest_common_subsequence_length` | `lcs_length` |
| `longest_increasing_subsequence` | `lis` |
| `count_subarrays_with_sum_at_most_nonnegative` | `count_sum_at_most` |
| `minimum_subarray_length_with_sum_at_least_nonnegative` | `shortest_sum_at_least` |
| `minimum_window_covering_multiset` | `min_cover_length` |
| `largest_rectangle_area_in_grid` | `grid_rectangle_area` |
| `largest_square_area_in_grid` | `grid_square_area` |
| `sum_subarray_maximums_by_length` | `max_sums_by_length` |
| `sum_subarray_minimums_by_length` | `min_sums_by_length` |
| `offline_static_range_inversions` | `range_inversions` |
| `offline_static_range_mex` | `range_mex` |
| `static_range_count_distinct` | `range_distinct` |
| `static_range_lis` | `range_lis` |

## API リファレンス

### [`alignment.py`](docs/alignment.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`edit_distance`](docs/alignment.ja.md#edit_distance) | function | 2 つの列間の重み付き編集距離を計算します。 |
| [`lcs_length`](docs/alignment.ja.md#lcs_length) | function | 要素の等値比較だけで最長共通部分列の長さを求めます。 |
| [`lcs`](docs/alignment.ja.md#lcs) | function | Hirschberg のアルゴリズムを使用して、最長共通部分列を 1 つリストとして返します。 |
| [`bit_lcs_length`](docs/alignment.ja.md#bit_lcs_length) | function | ハッシュ可能な要素に対して整数ビットセットを使用して最長共通部分列の長さを返します。 |

### [`grid.py`](docs/grid.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`grid_square_area`](docs/grid.ja.md#grid_square_area) | function | すべてのマスが指定した値である最大の正方形領域の面積を返します。 |
| [`count_squares_in_grid`](docs/grid.ja.md#count_squares_in_grid) | function | すべてのマスが指定した値である正方形領域の個数を求めます。 |
| [`grid_rectangle_area`](docs/grid.ja.md#grid_rectangle_area) | function | すべてのマスが指定した値である最大の長方形領域の面積を返します。 |
| [`count_rectangles_in_grid`](docs/grid.ja.md#count_rectangles_in_grid) | function | すべてのマスが指定した値である長方形領域の個数を求めます。 |

### [`permutation.py`](docs/permutation.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`next_permutation`](docs/permutation.ja.md#next_permutation) | function | 辞書順で次の順列を求めます。 |
| [`prev_permutation`](docs/permutation.ja.md#prev_permutation) | function | 辞書順で直前の順列を求めます。 |
| [`count_inversions`](docs/permutation.ja.md#count_inversions) | function | 列の転倒数を求めます。 |
| [`is_permutation`](docs/permutation.ja.md#is_permutation) | function | p が range(len(p)) の各整数をちょうど 1 回ずつ含むかどうかを判定します。 |
| [`inverse_permutation`](docs/permutation.ja.md#inverse_permutation) | function | result[p[i]] == i を満たす逆置換を返します。 |
| [`compose_permutations`](docs/permutation.ja.md#compose_permutations) | function | q を適用してから p を適用する合成置換を返します。result[i] は p[q[i]] です。 |
| [`permutation_cycles`](docs/permutation.ja.md#permutation_cycles) | function | 置換を固定点も含めて巡回置換に分解します。 |
| [`permutation_power`](docs/permutation.ja.md#permutation_power) | function | 合成を演算としたときの置換の k 乗を返します。 |
| [`permutation_rank`](docs/permutation.ja.md#permutation_rank) | function | `range(n)` の順列が辞書順で何番目かを 0 始まりで返します。 |
| [`permutation_unrank`](docs/permutation.ja.md#permutation_unrank) | function | range(n) の順列のうち、指定した辞書順の順位（0 始まり）に対応するものを返します。 |

### [`rangelis.py`](docs/rangelis.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`StaticRangeLISQuery`](docs/rangelis.ja.md#staticrangelisquery) | class | 順列に対する静的区間 LIS クエリ。 |
| [`range_lis`](docs/rangelis.ja.md#range_lis) | function | 順列に対する静的な区間 LIS クエリに答えます。 |

### [`rangeoffline.py`](docs/rangeoffline.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`OfflineStaticRangeInversionsQuery`](docs/rangeoffline.ja.md#offlinestaticrangeinversionsquery) | class | 静的な区間転倒数クエリのオフライン処理。 |
| [`range_inversions`](docs/rangeoffline.ja.md#range_inversions) | function | 静的な区間転倒数クエリにオフラインで答えます。 |
| [`OfflineStaticRangeMexQuery`](docs/rangeoffline.ja.md#offlinestaticrangemexquery) | class | 固定された整数配列に対する区間 mex クエリをオフラインで処理します。 |
| [`range_mex`](docs/rangeoffline.ja.md#range_mex) | function | 固定された整数配列への区間 mex クエリをオフラインで処理します。 |
| [`OfflineStaticRangeXorBasisQuery`](docs/rangeoffline.ja.md#offlinestaticrangexorbasisquery) | class | 固定配列の半開区間について、部分集合の XOR に関するクエリに答えます。 |
| [`range_frequency_sums`](docs/rangeoffline.ja.md#range_frequency_sums) | function | Mo 法で各半開区間の値ごとの出現回数を求め、異なる値について f(出現回数) を合計します。 |

### [`rangestat.py`](docs/rangestat.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`StaticRangeOrderQuery`](docs/rangestat.ja.md#staticrangeorderquery) | class | 非負整数配列に対する静的な順序統計クエリ。 |
| [`StaticRangeCountDistinctQuery`](docs/rangestat.ja.md#staticrangecountdistinctquery) | class | 更新のない配列で、指定した区間に何種類の値が現れるかを調べます。 |
| [`range_distinct`](docs/rangestat.ja.md#range_distinct) | function | 更新のない配列で、区間ごとに異なる値の個数を求めます。 |
| [`StaticRangeMajorityQuery`](docs/rangestat.ja.md#staticrangemajorityquery) | class | 静的な区間内で出現回数が過半数を占める値を調べます。 |
| [`StaticRangeModeQuery`](docs/rangestat.ja.md#staticrangemodequery) | class | 平方分割による静的な区間最頻値クエリ。 |

### [`stack.py`](docs/stack.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`matched_interval_areas`](docs/stack.ja.md#matched_interval_areas) | function | 対応する文字が作る区間の面積を、入れ子の区間ごとにまとめて計算します。 |
| [`cartesian_parents`](docs/stack.ja.md#cartesian_parents) | function | 最小値を根とするデカルト木の各頂点の親の添字を返します。根の親は -1 とします。 |
| [`cartesian_tree`](docs/stack.ja.md#cartesian_tree) | function | 比較可能な要素の列からデカルト木を構築します。 |
| [`largest_rectangle_area`](docs/stack.ja.md#largest_rectangle_area) | function | ヒストグラム内で最大の長方形の面積を求めます。 |
| [`previous_smaller_indices`](docs/stack.ja.md#previous_smaller_indices) | function | 各位置の左側で、その位置の値より小さい最も近い要素を探します。 |
| [`previous_greater_indices`](docs/stack.ja.md#previous_greater_indices) | function | 各位置の左側で、その位置の値より大きい最も近い要素を探します。 |
| [`next_smaller_indices`](docs/stack.ja.md#next_smaller_indices) | function | 各位置の右側で、その位置の値より小さい最も近い要素を探します。 |
| [`next_greater_indices`](docs/stack.ja.md#next_greater_indices) | function | 各位置の右側で、その位置の値より大きい最も近い要素を探します。 |
| [`sum_subarray_minimums`](docs/stack.ja.md#sum_subarray_minimums) | function | 空でないすべての連続部分配列について、最小値の総和を求めます。 |
| [`sum_subarray_maximums`](docs/stack.ja.md#sum_subarray_maximums) | function | 空でないすべての連続部分配列について、最大値の総和を求めます。 |
| [`min_sums_by_length`](docs/stack.ja.md#min_sums_by_length) | function | 長さ 1 から n までの順に、各長さの区間における最小値の総和を返します。 |
| [`max_sums_by_length`](docs/stack.ja.md#max_sums_by_length) | function | 長さ 1 から n までの順に、各長さの区間における最大値の総和を返します。 |
| [`SuffixMinSum`](docs/stack.ja.md#suffixminsum) | class | 空でないすべての接尾辞の最小値の重み付き和を維持します。 |
| [`SuffixMaxSum`](docs/stack.ja.md#suffixmaxsum) | class | 空でないすべての接尾辞の最大値の重み付き和を維持します。 |

### [`subseq.py`](docs/subseq.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`lis_length`](docs/subseq.ja.md#lis_length) | function | 最長増加部分列の長さを返します。strict=False であれば最長非減少部分列の長さを返します。 |
| [`lis_lengths_ending_at`](docs/subseq.ja.md#lis_lengths_ending_at) | function | 各添字で終わる最長増加部分列の長さを返します。 |
| [`lis_lengths_starting_at`](docs/subseq.ja.md#lis_lengths_starting_at) | function | 各添字から始まる最長増加部分列の長さを返します。 |
| [`lis_membership`](docs/subseq.ja.md#lis_membership) | function | 配列全体の LIS のうち、少なくとも 1 つに含まれる添字に印を付けます。 |
| [`offline_prefix_lis`](docs/subseq.ja.md#offline_prefix_lis) | function | 接頭辞のうち指定した上限以下の値を使って作れる LIS の長さを求めます。 |
| [`lis`](docs/subseq.ja.md#lis) | function | 最長増加部分列を 1 つ返します。 |
| [`number_of_subsequences`](docs/subseq.ja.md#number_of_subsequences) | function | 異なる部分列の個数を ``mod`` で割った余りを求めます。 |
| [`bitonic_length`](docs/subseq.ja.md#bitonic_length) | function | 増加してから減少する最長の部分列の長さを返します。 |
| [`minimum_non_adjacent_sums`](docs/subseq.ja.md#minimum_non_adjacent_sums) | function | 隣接する要素を選ばない条件で、選べる個数ごとに和の最小値を求めます。 |
| [`maximum_non_adjacent_sums`](docs/subseq.ja.md#maximum_non_adjacent_sums) | function | 隣接する要素を選ばない条件で、選べる個数ごとに和の最大値を求めます。 |

### [`window.py`](docs/window.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`count_subarrays_with_sum`](docs/window.ja.md#count_subarrays_with_sum) | function | 和が ``target`` に等しい空でない連続部分配列の個数を求めます。 |
| [`count_sum_at_most`](docs/window.ja.md#count_sum_at_most) | function | 和が ``upper`` 以下の空でない連続部分配列の個数を求めます。 |
| [`shortest_sum_at_least`](docs/window.ja.md#shortest_sum_at_least) | function | 和が lower 以上の空でない連続部分配列の最短の長さを返します。存在しない場合は 0 を返します。 |
| [`min_cover_length`](docs/window.ja.md#min_cover_length) | function | 指定した多重集合の各値を必要な個数以上含む、最短の連続区間の長さを返します。 |
| [`sliding_argmin`](docs/window.ja.md#sliding_argmin) | function | 長さ k の各区間について、最小値を取る最も左の要素の元の配列での添字を返します。 |
| [`sliding_argmax`](docs/window.ja.md#sliding_argmax) | function | 長さ k の各区間について、最大値を取る最も左の要素の元の配列での添字を返します。 |
| [`sliding_minimum`](docs/window.ja.md#sliding_minimum) | function | 長さ k の各区間の最小値を、区間の開始位置が左のものから順に返します。 |
| [`sliding_maximum`](docs/window.ja.md#sliding_maximum) | function | 長さ k の各区間の最大値を、区間の開始位置が左のものから順に返します。 |
| [`max_subarray_sum`](docs/window.ja.md#max_subarray_sum) | function | 空でない連続部分配列の和の最大値を返します。 |
| [`max_circular_sum`](docs/window.ja.md#max_circular_sum) | function | 末尾から先頭に回り込むことを許し、空でない連続部分配列の和の最大値を返します。 |
| [`count_at_most_k_distinct`](docs/window.ja.md#count_at_most_k_distinct) | function | 含まれる値が k 種類以下の空でない連続部分配列の個数を求めます。 |
| [`longest_unique_window`](docs/window.ja.md#longest_unique_window) | function | 同じ値が 2 回以上現れない、最長の連続部分配列の長さを返します。 |
| [`sum_distinct_counts`](docs/window.ja.md#sum_distinct_counts) | function | 空でないすべての連続部分配列について、含まれる値の種類数の総和を求めます。 |
| [`SubarraySummary`](docs/window.ja.md#subarraysummary) | class | 区間和と、空でない接頭辞・接尾辞・連続部分列の和の最大値を保持します。 |
