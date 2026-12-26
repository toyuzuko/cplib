<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.string

[English](README.md)

`cplib.string` には、文字列の検索、索引の構築、繰り返しの検出に関するアルゴリズムがあります。`cplib.string` から直接インポートしてください。位置は 0 始まりで、区間は半開区間です。すべての公開関数・クラス・メソッドの docstring には、実行可能な例があります。

1 つのパターンを検索するには [`matching`](docs/matching.ja.md)、複数のパターンをまとめて検索するには [`automaton`](docs/automaton.ja.md)、同じテキストを繰り返し検索するには [`suffix`](docs/suffix.ja.md) を使います。シグネチャ、使用例、計算量については [API リファレンス](#api-リファレンス) を参照してください。

`automaton` には `AhoCorasick`、`prefix_function`、および密な遷移表を持つオートマトンがあります。`suffixautomaton` には接尾辞オートマトンと `count_distinct_substrings` があります。以前の `matching` と `suffix` からのインポートも引き続き使えます。

## マッチングと周期

```python
from cplib.string import knuth_morris_pratt, minimum_period, overlap_length, prefix_match_lengths

assert knuth_morris_pratt([2, 1, 2, 1, 2], [2, 1, 2]) == [0, 2]
assert prefix_match_lengths("ababa", "aba") == [1, 2, 3, 2, 3]
assert overlap_length("banana", "nanas") == 4
assert minimum_period("ababa") == 2
assert minimum_period("ababa", exact=True) == 5
```

- Z アルゴリズム、KMP 法、接頭辞や周期を求める関数は、添字による参照と等値比較が定数時間でできる任意の列に使えます。`z_algorithm(s)[i]` は `s` と `s[i:]` の最長共通接頭辞の長さです。`prefix_match_lengths(text, pattern)[i]` は、位置 `i` で終わる部分文字列と一致する `pattern` の接頭辞の最大長です。パターン全体が一致する場合も含みます。`prefix_function(s)[i]` は、`s[:i+1]` 自体を除き、その接頭辞でも接尾辞でもある最長の列の長さです。
- `periods(s)` は、最後の繰り返しが途中で途切れる場合も周期として認めます。`enumerate_runs(s)` は、同じ周期のまま左右どちらにも延ばせない反復区間を `(最小周期, 左端, 右端)` の組で表し、辞書順に列挙します。
- `cyclic_shift_order(s)` は巡回シフト後の文字列を辞書順に並べ、その開始位置を返します。同じ文字列になる場合は添字の小さい順です。`cyclic_shift_ranks(s)` は、同じ文字列に同じ順位を付け、次の順位を飛ばさずに番号を振ります。辞書順最小の巡回シフトだけが必要なら `minimum_representation` を使います。
- `hamming_distances(text, pattern)` はテキストの各開始位置でパターンと異なる文字の個数を数え、文字種が少ない場合に適しています。`wildcard_pattern_matching` はどちら側の `*` も任意の 1 文字として扱います。どちらも専用の法による厳密な畳み込みを使います。長さ m の空でないパターンと長さ n のテキストでは、`m <= n` かつ `n + m - 1 <= 2**23` が必要です。
- 短いパターンには `bitap` が使えます。既定では完全一致する開始位置を返します。`bitap(text, pattern, max_mismatches, wildcard='?')` とすると、最大 `max_mismatches` 文字の置換を許し、テキストとパターンのどちらに現れる `?` も任意の 1 文字に一致します。

## 複数パターンと接頭辞クエリ

```python
from cplib.string import AhoCorasick, SuffixArray

ac = AhoCorasick()
for word in ("a", "ana", "na"):
    ac.insert(word)
assert ac.count_occurrences("banana") == [3, 2, 2]

sa = SuffixArray("banana")
l, r = sa.equal_range("ana")
assert sa.arr[l:r] == [3, 1]
assert sa.compare_substrings(1, 4, 3, 6) == 0
```

- 特定のパターンを必ず含む、または一度も含まない文字列を扱う DP には `KMPAutomaton(pattern)` を使ってください。状態 0 から開始して `transition(state, c)` を呼び、戻り値がパターン長と等しければ一致です。そのまま遷移を続けても重なって出現するパターンも検出できます。
- 途中の文字を飛ばしてよい場合は `SubsequenceAutomaton(text).contains(word, l, r)` を使い、`text[l:r]` に `word` が部分列として含まれるか調べます。状態は次の文字を探し始める位置で、遷移に失敗すると -1 を返します。どちらの密なオートマトンも n 個の入力文字と σ 種類の異なる文字に対して O(nσ) 個の要素を使い、遷移は期待 O(1) 時間です。文字種が少ない場合に使ってください。
- `SubsequenceAutomaton.kth_subsequence(k)` は、空でない部分列を重複なく辞書順に並べたときの k 番目（0 始まり）を返します。内部では個数を k+1 で打ち切ります。逆に `word` の順位を求めるには `subsequence_rank(word)` を使います。長いテキストでは `subsequence_rank` と `count_distinct_subsequences` に `limit` を指定すると、結果とキャッシュする個数に上限を設けられます。上限がない場合、キャッシュする n 個の整数に合計で O(n²) ビット必要になることがあります。
- パターンがすべて分かっている場合は、小文字 ASCII 向けの `AhoCorasick` を使ってください。`insert` は終端ノードを返します。パターン ID は重複を含めて挿入順です。遷移表 `trie[v][0:26]` を読む前に `build()` を呼び出してください。クエリ時には自動で構築され、その後の挿入はできなくなります。DP には `transition(v, c)` と `match_ids(v)` を使います。従来の `output` 表は、明示的にアクセスした場合に限り、継承した ID をコピーします。
- `count_occurrences` は、構築後、状態数 V・パターン数 P に対して、重なりが多数あっても O(n + V + P) 時間です。空パターンは n + 1 回一致します。位置が必要な場合は `search_ids` を使ってください。
- 同じ Unicode 文字列を繰り返し検索する場合、`SuffixArray.equal_range` は O((m + 1) log(n + 1)) 時間でパターンに一致する接尾辞の順位の範囲を返します。空でない接尾辞だけを索引付けするため、空パターンの範囲は [0, n) です。`lcp_sums(weights)` はスパーステーブルを使わず、すべての接尾辞について重み付き総和を O(n) 時間で計算します。`get_lcp` と `compare_substrings` は、初回に O(n log n) の前処理を行い、以降は O(1) 時間で動作します。
- 末尾への追加だけを行う場合、`SuffixAutomaton.count_distinct_substrings()` は追加のたびに O(1) 時間で異なる部分文字列の個数を返します。`count_occurrences`、`occurrences`、`frequency_histogram` は O(n) の索引を共有し、編集後は必要に応じて索引を再構築します。出現位置の列挙を出力件数に比例する時間で行うには `ordered=False` を指定します。`CompactSuffixAutomaton` は辺を配列に格納し、検索時に出辺を走査します。
- `Trie` は英小文字からなる文字列の多重集合を管理します。`lcp_sum(word)` は、登録した各文字列と `word` の最長共通接頭辞の長さを、重複も含めて合計します。`erase` で登録数が 0 になってもノード ID は有効です。`rank(word)` は辞書順で `word` より小さい文字列の個数を、`kth(k)` は辞書順で k 番目（0 始まり）の文字列を返します。どちらも重複を含めて数えます。`lower_bound(word)` は `word` 以上で辞書順最小の文字列を返し、該当するものがなければ `None` を返します。`prefix_lengths(word)` は `word` の接頭辞のうち、登録されているものの長さを重複なく列挙します。

## オートマトンで文字列を数える

```python
from cplib.string import AhoCorasick, AutomatonDP, count_avoiding

assert count_avoiding(4, ["aa"], "ab", power=True) == 8
assert AutomatonDP([[0, 1], [0, -1]]).count_total(4, power=True) == 8
ac = AhoCorasick()
for word in ("ab", "ba"):
    ac.insert(word)
ac.build()
hits = [sum(1 << j for j in ac.match_ids(v)) for v in range(len(ac.trie))]
dp = AutomatonDP([row[:2] for row in ac.trie])  # alphabet a, b
assert dp.count_covering(3, hits, 2) == 2  # aba, bab
```

`AutomatonDP(rows)` は各行で同じ遷移先をまとめ、-1 の遷移を除きます。`counts(length, mod)` は指定した回数だけ遷移して各状態に到達する方法の数を返します。遷移回数が多く状態数が少ない場合は、`power=True` で行列累乗を使います。`transition_matrix()` の添字は [destination][source]（遷移先、遷移元）の順です。`count_covering` は開始時のマスクも含め、状態ごとに 2^bits 個の要素を使います。`count_avoiding` は禁止パターンに一致せずに到達できる状態だけを DP に使います。

全状態の合計には `count_total(length, mod, power=True)` を使います。歩数が大きく、指定した法が形式的冪級数（FPS）に設定された素数と一致する場合は、次数が状態数以下の線形漸化式を使います。その他の法では `counts` と同じ方法で計算します。

## 複数の入力文字列

```python
from cplib.string import GeneralizedSuffixArray, shortest_common_superstring

index = GeneralizedSuffixArray(["banana", "band", "ananas"])
assert index.longest_common_substring(2) == "anana"
assert index.longest_common_substring() == "an"
assert shortest_common_superstring(["abc", "bcd", "bc"]) == "abcd"
```

`GeneralizedSuffixArray.arr` は (文書番号、オフセット) の組を格納します。パターンの出現位置を探すには `equal_range`、少なくとも k 個の異なる文書に含まれる最長部分文字列には `longest_common_substring(k)` を使ってください。既定ではすべての文書に共通する部分文字列を求めます。空文書も保持されます。

`maximal_strings` で重複する文字列と他の文字列に含まれる文字列を取り除き、`shortest_common_superstring` で部分集合 DP で最適解を復元します。小さな集合に使ってください。残る語が n 個なら表の要素数は n × 2^n で、n = 20 の場合、32 ビットスコアで約 80 MiB です。

## 異なる部分文字列と LCP 区間

```python
from cplib.string import LCPIntervalTree, SuffixArray

sa = SuffixArray("banana")
assert sa.kth_substring(2) == "ana"
assert sa.substring_rank("ana") == 2
assert sa.longest_repeated_substring(3) == "a"
tree = LCPIntervalTree(sa)
v = tree.parent[tree.leaf[3]]
assert sa.arr[tree.left[v]:tree.right[v]] == [3, 1]
```

空でない部分文字列を重複なく辞書順に並べ、0 から順に番号を付けます。順位を求める操作と順位から部分文字列を選ぶ操作は、初回に構築する O(n) の表を共有します。`kth_substring_range(k)` は部分文字列をコピーせず、O(log n) 時間で出現範囲を返します。`substring_rank` は存在しないパターンまたは空パターンに対して -1 を返します。`longest_repeated_substring(k)` は重なりを許し、最長の答えが複数ある場合は辞書順最小のものを O(n) 時間で返します。

`LCPIntervalTree(sa)` の構築には O(n) 時間と領域が必要です。ノード 0 が根です。`leaf[i]` はテキスト位置 i から始まる接尾辞を表します。親 p から子 v への辺は `depth[v] - depth[p]` 個の異なる部分文字列を新たに表し、各部分文字列は `right[v] - left[v]` 回出現します。接尾辞が内部ノードで終わると、辺の長さが 0 になる場合があります。ボトムアップ DP には `tree.postorder`、トップダウン DP にはその逆順を使ってください。接尾辞順の子リストは `tree.children` にアクセスしたときだけ確保されます。

## 回文とハッシュ

`PalindromeQuery(s).is_palindrome(l, r)` は、O(n) 時間で構築した後、区間が回文かどうかを O(1) 時間で厳密に判定します。オンラインで接尾辞や異なる回文の個数を扱うには `PalindromicTree` を使ってください。`series_link` は、長さの差が同じ接尾辞をまとめて飛ばします。`palindrome_partition_lengths(s)[i]` は `s[:i]` を回文に分割する最小個数です。`palindrome_partition(s)` は範囲の列として最適な分割を 1 つ返します。どちらも期待 O(n log n) 時間です。

```python
from cplib.string import DynamicRollingHashMersenneMod, RollingHashMersenneMod

rh = DynamicRollingHashMersenneMod("abc")
rh.set_char(2, "a")
assert rh.is_palindrome(0, 3)
assert rh.lcp(0, 1, RollingHashMersenneMod("cab")) == 2
assert rh.lcs(1, 3) == 1
```

どちらのローリングハッシュも `get_reverse_hash(l, r)` と `concat(left_hash, right_hash, left_length)` をサポートします。比較するハッシュには同じ基数を使ってください。`lcp(i, j)` は 2 つの位置から前方を比較し、`lcs(i, j)` は終端位置（含まない）から後方を比較します。別の文字列を比較するには `other` を渡し、長さを制限するには `limit` を指定してください。静的ハッシュでは O(log n)、更新可能なハッシュでは O(log² n) 時間です。更新と回文判定は O(log n) 時間です。ハッシュが衝突する可能性があります。長さも比較し、厳密な検索には `search_substring` を使ってください。

文字列の長さや順序も変わる場合は `EditableRollingHash` を使ってください。1 文字の `insert`、`erase`、`set_char`、範囲の `reverse`、`move`、区間ハッシュの計算は、期待 O(log n) 時間です。`move(l, r, dest)` の dest は、[l, r) を切り取った後の短縮文字列における位置です。`str(rh)` は現在のテキストを O(n) 時間で取り出します。ハッシュ規約は固定長クラスと同じです。

## 区間 XOR 更新に対応する列のハッシュ

`RollingHashBinaryField64` は文字の Unicode コードポイントまたは整数の下位 64 ビットを使います。同じ長さ、同じ基数の 2 つの列では、要素ごとに XOR を取った列のハッシュは、元のハッシュ同士の XOR と一致します。既定の基数は同じプロセス内で共有します。実行ごとに同じ結果を得たいときは `base` を固定します。ハッシュと併せて長さも比較し、衝突の可能性に注意してください。

```python
from cplib.string import DynamicRollingHashBinaryField64, RollingHashBinaryField64

h = DynamicRollingHashBinaryField64([3, 5, 8])
mask = RollingHashBinaryField64([7, 7, 0])
expected = h.get_hash(0, 3) ^ mask.get_hash(0, 3)
h.range_xor(0, 2, 7)
assert h.get_hash(0, 3) == expected
h.set(2, 4)
assert h.is_palindrome(0, 3)
```

どちらも `concat`、逆順ハッシュ、回文判定、`lcp`、`lcs` に対応します。静的な区間ハッシュの取得は O(1) です。動的な区間ハッシュの取得、一点代入、区間 XOR 更新は O(log n) です。動的版は長さごとに基数の冪の和を保持し、区間全体のハッシュをまとめて更新します。

[ABC150 F](../../test/atcoder/abc150f/xor_hash.py) では列を巡回シフトしながら多項式ハッシュを更新し、全要素に同じ値を XOR したときの変化を計算します。[ABC331 F](../../test/atcoder/abc331f/binary_field_hash.py) では、`BinaryField64` と XOR を集計する 2 本の Fenwick 木を組み合わせて、文字の更新と回文判定を処理します。どちらも基数をランダムに選ぶハッシュを使います。

## API リファレンス

### [`automaton.py`](docs/automaton.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`prefix_function`](docs/automaton.ja.md#prefix_function) | function | 空でない各接頭辞について、それ自身を除き、接頭辞と接尾辞が一致する最大の長さを返します。 |
| [`AhoCorasick`](docs/automaton.ja.md#ahocorasick) | class | 小文字の ASCII 文字を対象とした複数パターン検索用の Aho-Corasick オートマトン。 |
| [`KMPAutomaton`](docs/automaton.ja.md#kmpautomaton) | class | 1 回の遷移を定数時間で処理し、重なりも含めて単一パターンの出現を検出します。 |
| [`SubsequenceAutomaton`](docs/automaton.ja.md#subsequenceautomaton) | class | 文字種が少ない固定文字列を、部分列クエリのために索引付けします。 |

### [`automaton_dp.py`](docs/automaton_dp.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`AutomatonDP`](docs/automaton_dp.ja.md#automatondp) | class | 受理される文字列を数えるため、遷移先が同じ文字をまとめます。 |
| [`count_avoiding`](docs/automaton_dp.ja.md#count_avoiding) | function | 指定した英小文字のパターンをどれも含まない文字列の個数を mod を法として求めます。 |

### [`hashing.py`](docs/hashing.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`RollingHashMersenneMod`](docs/hashing.ja.md#rollinghashmersennemod) | class | メルセンヌ素数を法とするローリングハッシュを実装したクラスです（法は 2^61 - 1）。 |
| [`DynamicRollingHashMersenneMod`](docs/hashing.ja.md#dynamicrollinghashmersennemod) | class | メルセンヌ素数 2^61 - 1 を法とする動的ローリングハッシュを実装したクラスです。 |
| [`find_2d_pattern`](docs/hashing.ja.md#find_2d_pattern) | function | 2D 文字パターンが現れるすべての左上位置を求めます。 |
| [`EditableRollingHash`](docs/hashing.ja.md#editablerollinghash) | class | 暗黙的 Treap を使い、編集可能な文字列の順方向と逆方向のハッシュを管理します。 |
| [`RollingHashBinaryField64`](docs/hashing.ja.md#rollinghashbinaryfield64) | class | 文字列や整数列を対象とする GF(2^64) 上の双方向多項式ハッシュです。 |
| [`DynamicRollingHashBinaryField64`](docs/hashing.ja.md#dynamicrollinghashbinaryfield64) | class | 一点代入と区間 XOR 更新ができる GF(2^64) 上の双方向ハッシュです。 |

### [`matching.py`](docs/matching.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`z_algorithm`](docs/matching.ja.md#z_algorithm) | function | Z-アルゴリズムを使用して Z 配列を計算します。 |
| [`prefix_match_lengths`](docs/matching.ja.md#prefix_match_lengths) | function | テキストの各位置を終点として、一致するパターンの最長接頭辞の長さを返します。 |
| [`overlap_length`](docs/matching.ja.md#overlap_length) | function | 右文字列の接頭辞に一致する左文字列の最長接尾辞長を返します。 |
| [`knuth_morris_pratt`](docs/matching.ja.md#knuth_morris_pratt) | function | KMP アルゴリズムを使用して、テキスト内のパターンのすべての出現箇所を検索します。 |
| [`hamming_distances`](docs/matching.ja.md#hamming_distances) | function | パターン全体を重ねられる各位置で、すべての文字を通常の文字として扱い、不一致の数を求めます。 |
| [`wildcard_pattern_matching`](docs/matching.ja.md#wildcard_pattern_matching) | function | ワイルドカード対応のパターンマッチングで、テキスト内のすべての一致位置を検索します。 |
| [`bitap`](docs/matching.ja.md#bitap) | function | 長さを固定し、置換を最大 k 回許して一致箇所をすべて探します。一致箇所同士が重なっていても構いません。 |

### [`palindrome.py`](docs/palindrome.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`manacher`](docs/palindrome.ja.md#manacher) | function | Manacher 法で、各中心に対する最長回文の長さを求めます。 |
| [`PalindromeQuery`](docs/palindrome.ja.md#palindromequery) | class | Manacher 法を使い、固定した文字列の任意の部分文字列が回文かどうかを判定します。 |
| [`PalindromicTree`](docs/palindrome.ja.md#palindromictree) | class | 異なる回文部分文字列のための回文木構造。 |
| [`count_distinct_palindromes`](docs/palindrome.ja.md#count_distinct_palindromes) | function | 文字列に含まれる異なる回文部分文字列の個数を求めます。 |
| [`palindrome_partition_lengths`](docs/palindrome.ja.md#palindrome_partition_lengths) | function | 各接頭辞 s[:i] を回文に分割するときの最小個数を返します。 |
| [`palindrome_partition`](docs/palindrome.ja.md#palindrome_partition) | function | s をできるだけ少ない個数の空でない回文に分割し、各回文の位置を半開区間で返します。 |

### [`period.py`](docs/period.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`periods`](docs/period.ja.md#periods) | function | len(s) までのすべての正の周期を、増加順に返します。 |
| [`minimum_period`](docs/period.ja.md#minimum_period) | function | 最短周期を返します。空の列の場合は 0 を返します。 |
| [`duval`](docs/period.ja.md#duval) | function | 文字列の Lyndon 分解を計算します。 |
| [`lyndon_factorization`](docs/period.ja.md#lyndon_factorization) | function | Lyndon 分解の各因子を部分文字列として返します。 |
| [`minimum_representation`](docs/period.ja.md#minimum_representation) | function | 辞書順最小の巡回シフトの開始位置を返します。 |
| [`cyclic_shift_order`](docs/period.ja.md#cyclic_shift_order) | function | 開始位置 i を s[i:] + s[:i] の辞書順に並べます。同じ文字列になる場合は i が小さいものを先にします。 |
| [`cyclic_shift_ranks`](docs/period.ja.md#cyclic_shift_ranks) | function | 巡回シフトの辞書順の順位を 0 始まりで、同順位の後に番号を飛ばさず返します。同じ文字列には同じ順位を付けます。 |
| [`enumerate_runs`](docs/period.ja.md#enumerate_runs) | function | 文字列中のすべての極大な反復（ラン）を列挙します。 |

### [`suffix.py`](docs/suffix.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`SuffixArray`](docs/suffix.ja.md#suffixarray) | class | SA-IS アルゴリズムを実装した接尾辞配列クラスです。 |
| [`LCPIntervalTree`](docs/suffix.ja.md#lcpintervaltree) | class | 既存の接尾辞配列から圧縮接尾辞木を構築します。 |
| [`count_distinct_substrings_by_sa`](docs/suffix.ja.md#count_distinct_substrings_by_sa) | function | 接尾辞配列を使用して、指定された文字列内の異なる部分文字列の数を計算します。 |
| [`longest_common_substring`](docs/suffix.ja.md#longest_common_substring) | function | 2 つの文字列間で最長共通部分文字列を求めます。 |
| [`GeneralizedSuffixArray`](docs/suffix.ja.md#generalizedsuffixarray) | class | 複数の Unicode 文字列の非空接尾辞を索引化します。 |

### [`suffixautomaton.py`](docs/suffixautomaton.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`SuffixAutomaton`](docs/suffixautomaton.ja.md#suffixautomaton) | class | 単一の文字列に対する接尾辞オートマトンを実装したクラスです。 |
| [`count_distinct_substrings`](docs/suffixautomaton.ja.md#count_distinct_substrings) | function | 与えられた文字列内の異なる部分文字列の数を計算します。 |
| [`CompactSuffixAutomaton`](docs/suffixautomaton.ja.md#compactsuffixautomaton) | class | 部分文字列の検索に使える省メモリな接尾辞オートマトン。 |

### [`superstring.py`](docs/superstring.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`maximal_strings`](docs/superstring.ja.md#maximal_strings) | function | 入力順に従って、重複する文字列と別の文字列に含まれる文字列を削除します。 |
| [`shortest_common_superstring`](docs/superstring.ja.md#shortest_common_superstring) | function | すべての入力を部分文字列として含む最短の文字列を 1 つ返します。 |

### [`trie.py`](docs/trie.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Trie`](docs/trie.ja.md#trie) | class | 小文字の ASCII 文字列用トライ構造。 |
