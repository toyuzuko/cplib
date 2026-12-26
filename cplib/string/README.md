# cplib.string

[日本語](README.ja.md)

`cplib.string` provides string matching, indexing and repetition algorithms.
Import directly from `cplib.string`. Positions are zero-based and ranges are
half-open. Each public function, class and method has a runnable example.

Start with [matching](docs/matching.md) for a single pattern, [automata](docs/automaton.md) for many patterns or [suffix arrays](docs/suffix.md) for repeated queries on a fixed text.
See the [API reference](#api-reference) for signatures, examples and operation costs.

`automaton` now contains `AhoCorasick`, `prefix_function` and the dense
automata. `suffixautomaton` contains both suffix automata and
`count_distinct_substrings`. Previous imports from `matching` and `suffix`
continue to work.

## Matching and periods

```python
from cplib.string import knuth_morris_pratt, minimum_period, overlap_length, prefix_match_lengths

assert knuth_morris_pratt([2, 1, 2, 1, 2], [2, 1, 2]) == [0, 2]
assert prefix_match_lengths("ababa", "aba") == [1, 2, 3, 2, 3]
assert overlap_length("banana", "nanas") == 4
assert minimum_period("ababa") == 2
assert minimum_period("ababa", exact=True) == 5
```

- Z, KMP, prefix and period functions work on arbitrary sequences with
  constant-time indexing and equality. `z_algorithm(s)[i]` starts at i.
  `prefix_match_lengths(text, pattern)[i]` ends at i and allows a full match.
  `prefix_function(s)[i]` gives the longest proper border of `s[:i+1]`.
- `periods(s)` includes partial final copies. `enumerate_runs(s)` lists
  maximal repetitions as sorted triples (least period, left, right).
- `cyclic_shift_order(s)` sorts all rotation starts, breaking ties by
  smaller index. `cyclic_shift_ranks(s)` gives equal rotations the same
  dense rank. For just the smallest rotation use `minimum_representation`.
- `hamming_distances(text, pattern)` counts literal mismatches for each
  alignment and works best on small alphabets. `wildcard_pattern_matching`
  treats `*` on either side as one arbitrary character. Both use exact
  convolution with a private modulus. For a nonempty pattern of length m
  and text of length n, require m <= n and n + m - 1 <= 2**23.
- For short patterns, `bitap(text, pattern, max_mismatches, wildcard='?')`
  returns match starts, allowing substitutions and wildcards on both sides.
  The default is exact matching with every character taken literally.

## Many patterns and prefix queries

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

- Use `KMPAutomaton(pattern)` in DP for a single required or forbidden
  substring. Start at 0, apply `transition(state, c)` and record a match
  whenever the result equals the pattern length. Continuing preserves overlaps.
- For noncontiguous matches, `SubsequenceAutomaton(text).contains(word, l, r)`
  tests a subsequence of `text[l:r]`. The state is the next unused index,
  and a failed transition returns -1. Both dense automata use O(nσ) entries
  for n input characters and σ distinct letters, with O(1) expected transitions.
  Use them for small alphabets.
- `SubsequenceAutomaton.kth_subsequence(k)` selects the zero-based kth
  distinct nonempty subsequence and caps counts at k+1. Its inverse is
  `subsequence_rank(word)`. For long texts, pass `limit` to rank and
  `count_distinct_subsequences` to avoid caching n unbounded integers
  that may use a quadratic number of bits in total.
- With all patterns known, use `AhoCorasick` for lowercase ASCII.
  `insert` returns a terminal node. Pattern IDs follow insertion order
  including duplicates. Call `build()` before reading the transition table
  `trie[v][0:26]`. Queries build automatically and close insertion.
  For DP, use `transition(v, c)` and `match_ids(v)`. The legacy `output`
  table copies inherited IDs only when explicitly accessed.
- `count_occurrences` takes O(n + V + P) after construction for V states
  and P patterns, even with many overlaps. Empty patterns match n + 1 times.
  Use `search_ids` when positions are needed.
- For a fixed Unicode text, `SuffixArray.equal_range` gives ranks in
  O((m + 1) log(n + 1)). It indexes nonempty suffixes, so an empty pattern
  gives [0, n). `lcp_sums(weights)` computes weighted sums for every suffix
  in O(n) without the sparse table. `get_lcp` and `compare_substrings`
  take O(1) after lazy O(n log n) preprocessing.
- For an append-only string, `SuffixAutomaton.count_distinct_substrings()`
  takes O(1) after each extension. `count_occurrences`, `occurrences` and
  `frequency_histogram` share an O(n) index rebuilt on demand after edits.
  Use `ordered=False` for linear output time. `CompactSuffixAutomaton`
  stores edges in arrays and scans outgoing edges on lookup.
- `Trie` stores a lowercase ASCII multiset. `lcp_sum(word)` weights matches
  by multiplicity. `erase` keeps node IDs valid even when counts reach zero.
  `rank(word)` counts strictly smaller copies. `kth(k)` selects a zero-based
  copy. `lower_bound(word)` returns the first word >= word or None.
  `prefix_lengths(word)` lists each stored prefix length once.

## Counting strings with automata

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

`AutomatonDP(rows)` groups repeated destinations in each row and discards
-1 transitions. `counts(length, mod)` gives the number of walks ending at
each state. For long walks and small state sets, `power=True` uses matrix
exponentiation. `transition_matrix()` uses [destination][source] order.
`count_covering` includes the starting mask and uses 2^bits entries per state.
`count_avoiding` constructs only reachable safe states for the DP.

Use `count_total(length, mod, power=True)` for the sum over all states.
When the modulus matches the current prime FPS modulus, long walks use
a recurrence of order at most the number of states. Other moduli use
the same computation as `counts`.

## Multiple input strings

```python
from cplib.string import GeneralizedSuffixArray, shortest_common_superstring

index = GeneralizedSuffixArray(["banana", "band", "ananas"])
assert index.longest_common_substring(2) == "anana"
assert index.longest_common_substring() == "an"
assert shortest_common_superstring(["abc", "bcd", "bc"]) == "abcd"
```

`GeneralizedSuffixArray.arr` stores (document, offset) pairs. Use
`equal_range` to find pattern occurrences or `longest_common_substring(k)`
for the longest substring in at least k different documents. The default
requires every document. Empty documents are retained.

`maximal_strings` drops duplicates and contained words before
`shortest_common_superstring` uses subset DP to reconstruct an optimum.
Use small sets. For n remaining words the table has n × 2^n entries,
about 80 MiB at n = 20 with 32-bit scores.

## Distinct substrings and LCP intervals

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

Distinct nonempty substrings are numbered from zero. Rank and selection
share a lazy O(n) table. `kth_substring_range(k)` locates an occurrence in
O(log n) without copying the substring. `substring_rank` returns -1 for
missing or empty patterns. `longest_repeated_substring(k)` allows overlaps
and returns the lexicographically first longest answer in O(n).

`LCPIntervalTree(sa)` uses O(n) time and space. Node 0 is the root.
`leaf[i]` identifies the suffix starting at text position i.
Each edge from parent p to child v introduces `depth[v] - depth[p]`
distinct substrings, each occurring `right[v] - left[v]` times.
An edge may have length zero when a suffix ends at an internal node.
Use `tree.postorder` for bottom-up DP and its reverse for top-down DP.
Child lists in suffix order are allocated only on access to `tree.children`.

## Palindromes and hashes

`PalindromeQuery(s).is_palindrome(l, r)` tests a slice exactly in O(1)
after O(n) construction. For online suffixes and counts of distinct
palindromes, use `PalindromicTree`. Its `series_link` skips suffixes with
the same length difference. `palindrome_partition_lengths(s)[i]` gives the
fewest palindromic pieces for `s[:i]`. `palindrome_partition(s)` returns
one optimal partition as ranges. Both use O(n log n) expected time.

```python
from cplib.string import DynamicRollingHashMersenneMod, RollingHashMersenneMod

rh = DynamicRollingHashMersenneMod("abc")
rh.set_char(2, "a")
assert rh.is_palindrome(0, 3)
assert rh.lcp(0, 1, RollingHashMersenneMod("cab")) == 2
assert rh.lcs(1, 3) == 1
```

Both rolling hashes support `get_reverse_hash(l, r)` and
`concat(left_hash, right_hash, left_length)`. Use equal bases for comparisons.
`lcp(i, j)` compares from two starts. `lcs(i, j)` compares backwards from
exclusive ends. Pass `other` for a different string and `limit` to cap the
length. Each takes O(log n) on static hashes or O(log² n) with updates.
Dynamic updates and palindrome tests take O(log n). Hash comparisons can
collide. Compare lengths too and use `search_substring` for exact search.

Use `EditableRollingHash` when the length or order changes. Single-character
`insert`, `erase`, `set_char`, range `reverse`, `move` and range hashes take
expected O(log n) time. In `move(l, r, dest)`, dest is a position in the
shortened string after cutting [l, r). `str(rh)` extracts the current text
in O(n). The hash convention matches the fixed-size classes.

## Hashing sequences with XOR updates

`RollingHashBinaryField64` uses Unicode code points or the low 64 bits of
integers. For equal lengths and a common base, elementwise XOR of two
sequences gives the XOR of their hashes. The default base is shared in one
process. Pass a fixed `base` to reproduce results across runs. Compare
lengths as well as hashes and allow for possible collisions.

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

Both versions support `concat`, reverse hashes, palindrome tests, `lcp` and
`lcs`. Static range hashes take O(1). Dynamic range hashes, point assignment
and range XOR take O(log n). The dynamic tree stores the sum of powers of
the base for each length, so it can update a whole segment at once.

[ABC150 F](../../test/atcoder/abc150f/xor_hash.py) updates a polynomial
hash as the sequence rotates and computes the effect of a common XOR mask.
[ABC331 F](../../test/atcoder/abc331f/binary_field_hash.py) combines
`BinaryField64` with two XOR Fenwick trees for dynamic palindrome queries.
Both examples use randomized hashes.

<!-- Edit the guide above. Regenerate the index and docs/ from the repository root with
     python3 scripts/generate_readmes.py --package string
     Append --check to check for outdated files without writing. -->
<!-- BEGIN GENERATED API -->

## API reference

### [`automaton.py`](docs/automaton.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`prefix_function`](docs/automaton.md#prefix_function) | function | Return KMP border lengths for all nonempty prefixes. |
| [`AhoCorasick`](docs/automaton.md#ahocorasick) | class | Aho-Corasick automaton for multi-pattern matching on lowercase ASCII. |
| [`KMPAutomaton`](docs/automaton.md#kmpautomaton) | class | Match a single pattern with constant-time transitions, including overlaps. |
| [`SubsequenceAutomaton`](docs/automaton.md#subsequenceautomaton) | class | Index a fixed string for subsequence queries over a small alphabet. |

### [`automaton_dp.py`](docs/automaton_dp.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`AutomatonDP`](docs/automaton_dp.md#automatondp) | class | Group letters with the same destination for counting accepted strings. |
| [`count_avoiding`](docs/automaton_dp.md#count_avoiding) | function | Count strings avoiding all given lowercase ASCII patterns modulo mod. |

### [`hashing.py`](docs/hashing.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`RollingHashMersenneMod`](docs/hashing.md#rollinghashmersennemod) | class | A class implementing rolling hash with Mersenne prime modulo (2^61 - 1). |
| [`DynamicRollingHashMersenneMod`](docs/hashing.md#dynamicrollinghashmersennemod) | class | A class implementing dynamic rolling hash with Mersenne prime modulo (2^61 - 1). |
| [`find_2d_pattern`](docs/hashing.md#find_2d_pattern) | function | Find all top-left positions where a 2D character pattern appears. |
| [`EditableRollingHash`](docs/hashing.md#editablerollinghash) | class | Bidirectional hash of an editable string using an implicit treap. |
| [`RollingHashBinaryField64`](docs/hashing.md#rollinghashbinaryfield64) | class | Bidirectional polynomial hashes of strings or integer sequences over GF(2^64). |
| [`DynamicRollingHashBinaryField64`](docs/hashing.md#dynamicrollinghashbinaryfield64) | class | Bidirectional GF(2^64) hashes with point assignment and range XOR. |

### [`matching.py`](docs/matching.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`z_algorithm`](docs/matching.md#z_algorithm) | function | Compute Z-array using Z-algorithm. |
| [`prefix_match_lengths`](docs/matching.md#prefix_match_lengths) | function | Return lengths of pattern prefixes ending at each text position. |
| [`overlap_length`](docs/matching.md#overlap_length) | function | Return the longest suffix length of left matching a prefix of right. |
| [`knuth_morris_pratt`](docs/matching.md#knuth_morris_pratt) | function | Find all occurrences of pattern in text using KMP algorithm. |
| [`hamming_distances`](docs/matching.md#hamming_distances) | function | Count mismatches at every full alignment, treating all characters literally. |
| [`wildcard_pattern_matching`](docs/matching.md#wildcard_pattern_matching) | function | Find all positions where pattern matches text with wildcard support. |
| [`bitap`](docs/matching.md#bitap) | function | Find overlapping fixed-length matches with at most k substitutions. |

### [`palindrome.py`](docs/palindrome.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`manacher`](docs/palindrome.md#manacher) | function | Compute longest palindrome lengths using Manacher's algorithm. |
| [`PalindromeQuery`](docs/palindrome.md#palindromequery) | class | Test arbitrary substrings of a fixed string using Manacher's algorithm. |
| [`PalindromicTree`](docs/palindrome.md#palindromictree) | class | Palindromic tree for distinct palindromic substrings. |
| [`count_distinct_palindromes`](docs/palindrome.md#count_distinct_palindromes) | function | Count distinct palindromic substrings of a string. |
| [`palindrome_partition_lengths`](docs/palindrome.md#palindrome_partition_lengths) | function | Return the minimum number of palindromic factors for every prefix s[:i]. |
| [`palindrome_partition`](docs/palindrome.md#palindrome_partition) | function | Split s into the fewest nonempty palindromes, returning half-open ranges. |

### [`period.py`](docs/period.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`periods`](docs/period.md#periods) | function | Return all positive periods up to len(s), in increasing order. |
| [`minimum_period`](docs/period.md#minimum_period) | function | Return the shortest period, or zero for an empty sequence. |
| [`duval`](docs/period.md#duval) | function | Compute the Lyndon factorization of a string. |
| [`lyndon_factorization`](docs/period.md#lyndon_factorization) | function | Return the Lyndon factorization as substrings. |
| [`minimum_representation`](docs/period.md#minimum_representation) | function | Return the index of the lexicographically minimum cyclic rotation. |
| [`cyclic_shift_order`](docs/period.md#cyclic_shift_order) | function | Sort starts i by s[i:] + s[:i], breaking ties by smaller i. |
| [`cyclic_shift_ranks`](docs/period.md#cyclic_shift_ranks) | function | Return dense zero-based lexical ranks, equal for identical rotations. |
| [`enumerate_runs`](docs/period.md#enumerate_runs) | function | Enumerate all maximal runs (tandem repeats) in a string. |

### [`suffix.py`](docs/suffix.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`SuffixArray`](docs/suffix.md#suffixarray) | class | A class implementing suffix array with SA-IS algorithm. |
| [`LCPIntervalTree`](docs/suffix.md#lcpintervaltree) | class | Build a compact suffix tree from an existing suffix array. |
| [`count_distinct_substrings_by_sa`](docs/suffix.md#count_distinct_substrings_by_sa) | function | Calculate the number of distinct substrings in a given string using suffix array. |
| [`longest_common_substring`](docs/suffix.md#longest_common_substring) | function | Find the longest common substring between two strings. |
| [`GeneralizedSuffixArray`](docs/suffix.md#generalizedsuffixarray) | class | Index the nonempty suffixes of several Unicode strings. |

### [`suffixautomaton.py`](docs/suffixautomaton.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`SuffixAutomaton`](docs/suffixautomaton.md#suffixautomaton) | class | A class implementing suffix automaton for a single string. |
| [`count_distinct_substrings`](docs/suffixautomaton.md#count_distinct_substrings) | function | Calculate the number of distinct substrings in a given string. |
| [`CompactSuffixAutomaton`](docs/suffixautomaton.md#compactsuffixautomaton) | class | Memory-efficient suffix automaton for substring queries. |

### [`superstring.py`](docs/superstring.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`maximal_strings`](docs/superstring.md#maximal_strings) | function | Remove duplicates and strings contained in another string, in input order. |
| [`shortest_common_superstring`](docs/superstring.md#shortest_common_superstring) | function | Return one shortest string containing every input as a substring. |

### [`trie.py`](docs/trie.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`Trie`](docs/trie.md#trie) | class | Trie for lowercase ASCII strings. |

<!-- END GENERATED API -->
