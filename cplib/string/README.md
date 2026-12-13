# cplib.string

`cplib.string` provides string matching, indexing and repetition algorithms.
Import directly from `cplib.string`. Positions are zero-based and ranges are
half-open. Each public function, class and method has a runnable example.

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

## Modules

### `automaton.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `prefix_function` | function | `prefix_function(pattern: Sequence[object]) -> list[int]` | Return KMP border lengths for all nonempty prefixes. | Time: O(m) |
| `AhoCorasick` | class | `AhoCorasick()` | Aho-Corasick automaton for multi-pattern matching on lowercase ASCII. | Space: ``O(L + V * A + P)``. |
| `KMPAutomaton` | class | `KMPAutomaton(pattern: str)` | Match a single pattern with constant-time transitions, including overlaps. | Space: O(m * (sigma + 1)) |
| `SubsequenceAutomaton` | class | `SubsequenceAutomaton(text: str)` | Index a fixed string for subsequence queries over a small alphabet. | Space: O(n * sigma + 1) entries, plus O(n) optional integer counts that may each have O(n) bits without a limit |

### `automaton_dp.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `AutomatonDP` | class | `AutomatonDP(transitions: Sequence[Iterable[int]])` | Group letters with the same destination for counting accepted strings. | Space: O(V + E) for V states and E grouped transitions |
| `count_avoiding` | function | `count_avoiding(length: int, patterns: Iterable[str], alphabet: str, mod: int = 998244353, *, po…` | Count strings avoiding all given lowercase ASCII patterns modulo mod. | Time: O(L + length * (V + E)) or O(L + V³ log(length + 1) + V²) with power, for total pattern size L and V safe states with E grouped edges |

### `hashing.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `RollingHashMersenneMod` | class | `RollingHashMersenneMod(string: str, base: int = 911382323)` | A class implementing rolling hash with Mersenne prime modulo (2^61 - 1). | Space: O(n) in the constructor input size or configured capacity |
| `DynamicRollingHashMersenneMod` | class | `DynamicRollingHashMersenneMod(string: str, base: int = 911382323)` | A class implementing dynamic rolling hash with Mersenne prime modulo (2^61 - 1). | Space: O(n) in the constructor input size or configured capacity |
| `find_2d_pattern` | function | `find_2d_pattern(grid: Sequence[str], pattern: Sequence[str], row_base: int = 972663749, col_bas…` | Find all top-left positions where a 2D character pattern appears. | Time: O(HW + RC + K_h * C + K_v * R), where H * W is the grid size, R * C is the pattern size, and K_h and K_v are the numbers of horizontal and vertical hash candidates checked, respectively. |
| `EditableRollingHash` | class | `EditableRollingHash(string: str = '', base: int = 911382323)` | Bidirectional hash of an editable string using an implicit treap. | Space: O(maximum length reached) |

### `matching.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `z_algorithm` | function | `z_algorithm(input_string: Sequence[object]) -> list[int]` | Compute Z-array using Z-algorithm. | Time: O(n) |
| `prefix_match_lengths` | function | `prefix_match_lengths(text: Sequence[object], pattern: Sequence[object]) -> list[int]` | Return lengths of pattern prefixes ending at each text position. | Time: O(n + m) |
| `overlap_length` | function | `overlap_length(left: Sequence[object], right: Sequence[object]) -> int` | Return the longest suffix length of left matching a prefix of right. | Time: O(len(right)) |
| `knuth_morris_pratt` | function | `knuth_morris_pratt(text: Sequence[object], pattern: Sequence[object]) -> list[int]` | Find all occurrences of pattern in text using KMP algorithm. | Time: O(n + m), where n is ``len(text)`` and m is ``len(pattern)`` |
| `hamming_distances` | function | `hamming_distances(text: str, pattern: str) -> list[int]` | Count mismatches at every full alignment, treating all characters literally. | Time: O(n + sigma * n log(n + 1)) for sigma common characters |
| `wildcard_pattern_matching` | function | `wildcard_pattern_matching(text: str, pattern: str) -> list[bool]` | Find all positions where pattern matches text with wildcard support. | Time: O(n log(n + 1)) for the fixed Unicode alphabet. |
| `bitap` | function | `bitap(text: str, pattern: str, max_mismatches: int = 0, *, wildcard: str \| None = None) -> list…` | Find overlapping fixed-length matches with at most k substitutions. | Time: O((n * (k + 1) + m) * ceil(m / w)) word operations for m > 0 |

### `palindrome.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `manacher` | function | `manacher(input_string: str) -> list[int]` | Compute longest palindrome lengths using Manacher's algorithm. | Time: O(n) |
| `PalindromeQuery` | class | `PalindromeQuery(string: str)` | Test arbitrary substrings of a fixed string using Manacher's algorithm. | Space: O(n) |
| `PalindromicTree` | class | `PalindromicTree(string: str = '')` | Palindromic tree for distinct palindromic substrings. | Space: ``O(n)`` |
| `count_distinct_palindromes` | function | `count_distinct_palindromes(input_string: str) -> int` | Count distinct palindromic substrings of a string. | Time: ``O(len(input_string))`` amortized |
| `palindrome_partition_lengths` | function | `palindrome_partition_lengths(s: str) -> list[int]` | Return the minimum number of palindromic factors for every prefix s[:i]. | Time: O(n log(n + 1)) expected |
| `palindrome_partition` | function | `palindrome_partition(s: str) -> list[tuple[int, int]]` | Split s into the fewest nonempty palindromes, returning half-open ranges. | Time: O(n log(n + 1)) expected |

### `period.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `periods` | function | `periods(s: Sequence[object]) -> list[int]` | Return all positive periods up to len(s), in increasing order. | Time: O(n) |
| `minimum_period` | function | `minimum_period(s: Sequence[object], *, exact: bool = False) -> int` | Return the shortest period, or zero for an empty sequence. | Time: O(n) |
| `duval` | function | `duval(input_string: str) -> list[tuple[int, int]]` | Compute the Lyndon factorization of a string. | Time: ``O(n)`` |
| `lyndon_factorization` | function | `lyndon_factorization(input_string: str) -> list[str]` | Return the Lyndon factorization as substrings. | Time: ``O(n)`` |
| `minimum_representation` | function | `minimum_representation(input_string: str) -> int` | Return the index of the lexicographically minimum cyclic rotation. | Time: ``O(n)`` |
| `cyclic_shift_order` | function | `cyclic_shift_order(s: str) -> list[int]` | Sort starts i by s[i:] + s[:i], breaking ties by smaller i. | Time: O(n + sigma log sigma) for sigma distinct characters |
| `cyclic_shift_ranks` | function | `cyclic_shift_ranks(s: str) -> list[int]` | Return dense zero-based lexical ranks, equal for identical rotations. | Time: O(n + sigma log sigma) for sigma distinct characters |
| `enumerate_runs` | function | `enumerate_runs(input_string: str) -> list[tuple[int, int, int]]` | Enumerate all maximal runs (tandem repeats) in a string. | Time: O(n log n), including suffix-array construction and LCP preprocessing. |

### `suffix.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `SuffixArray` | class | `SuffixArray(string: str)` | A class implementing suffix array with SA-IS algorithm. | Space: O(n) after construction; O(n log n) after an LCP query builds the sparse table. |
| `LCPIntervalTree` | class | `LCPIntervalTree(sa: SuffixArray)` | Build a compact suffix tree from an existing suffix array. | Space: O(n) |
| `count_distinct_substrings_by_sa` | function | `count_distinct_substrings_by_sa(input_string: str) -> int` | Calculate the number of distinct substrings in a given string using suffix array. | Time: O(n) for byte-range characters; O(n + sigma log sigma) otherwise, where sigma is the number of distinct characters. |
| `longest_common_substring` | function | `longest_common_substring(input_string_0: str, input_string_1: str) -> tuple[str, int, int, int,…` | Find the longest common substring between two strings. | Time: O(n + m + sigma log sigma), where n and m are the input lengths and sigma is the number of distinct characters. Byte-range input takes O(n + m). |
| `GeneralizedSuffixArray` | class | `GeneralizedSuffixArray(strings: Sequence[str])` | Index the nonempty suffixes of several Unicode strings. | Space: O(N) |

### `suffixautomaton.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `SuffixAutomaton` | class | `SuffixAutomaton(string: str = '')` | A class implementing suffix automaton for a single string. | Space: O(n) |
| `count_distinct_substrings` | function | `count_distinct_substrings(input_string: str) -> int` | Calculate the number of distinct substrings in a given string. | Time: O(len(input_string)) amortized |
| `CompactSuffixAutomaton` | class | `CompactSuffixAutomaton(string: str = '')` | Memory-efficient suffix automaton for substring queries. | Space: O(number of states + number of transitions). |

### `superstring.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `maximal_strings` | function | `maximal_strings(strings: Sequence[str]) -> list[str]` | Remove duplicates and strings contained in another string, in input order. | Time: O(n²) substring tests for n distinct strings |
| `shortest_common_superstring` | function | `shortest_common_superstring(strings: Sequence[str]) -> str` | Return one shortest string containing every input as a substring. | Time: O(nL + n² 2^n) after removing contained strings |

### `trie.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `Trie` | class | `Trie()` | Trie for lowercase ASCII strings. | Space: ``O(V * A)``. |
