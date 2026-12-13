from collections import Counter
from itertools import product
import random
import unittest

from cplib.mathematics.convolution import ConvolutionMod, set_convolution_mod
from cplib.string import (
    AhoCorasick,
    PalindromeQuery,
    SuffixArray,
    SuffixAutomaton,
    Trie,
    hamming_distances,
    knuth_morris_pratt,
    minimum_period,
    overlap_length,
    periods,
    prefix_function,
    prefix_match_lengths,
    wildcard_pattern_matching,
    z_algorithm,
)


def common_prefix(a: str, b: str) -> int:
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


class StringQueriesTest(unittest.TestCase):
    def test_borders_and_periods(self) -> None:
        for n in range(9):
            for s in product((0, -1), repeat=n):
                expected = [p for p in range(1, n + 1) if s[p:] == s[:-p]]
                self.assertEqual(periods(s), expected)
                self.assertEqual(minimum_period(s), min(expected, default=0))
                self.assertEqual(minimum_period(s, exact=True), next((p for p in expected if n % p == 0), 0))
                borders = [max(k for k in range(i) if s[:k] == s[i-k:i]) for i in range(1, n + 1)]
                self.assertEqual(prefix_function(s), borders)
                self.assertEqual(z_algorithm(s), [
                    max(k for k in range(n - i + 1) if s[:k] == s[i:i+k]) for i in range(n)
                ])

    def test_kmp_without_separator(self) -> None:
        # Unhashable elements, including the empty list.
        values = [[], [-1], [0]]
        rng = random.Random(11)
        for _ in range(500):
            text = rng.choices(values, k=rng.randrange(16))
            pattern = rng.choices(values, k=rng.randrange(8))
            lengths = [max(k for k in range(min(i, len(pattern)) + 1) if text[i-k:i] == pattern[:k])
                       for i in range(len(text) + 1)]
            self.assertEqual(prefix_match_lengths(text, pattern), lengths[1:])
            self.assertEqual(overlap_length(text, pattern), lengths[-1])
            self.assertEqual(knuth_morris_pratt(text, pattern),
                             [i - k for i, k in enumerate(lengths) if k == len(pattern)])

    def test_sliding_distances_and_wildcards(self) -> None:
        rng = random.Random(21)
        original = ConvolutionMod.get_mod()
        try:
            set_convolution_mod(17)
            for n in (0, 1, 5, 16, 75, 129, 200):
                for m in (0, 1, n // 2, n):
                    if m > n:
                        continue
                    s = ''.join(rng.choices('あ😀ab*', k=n))
                    t = ''.join(rng.choices('あ😀ab*', k=m))
                    expected = [sum(x != y for x, y in zip(s[i:i+m], t)) for i in range(n - m + 1)]
                    self.assertEqual(hamming_distances(s, t), expected)
                    matches = [all(x == y or '*' in (x, y) for x, y in zip(s[i:i+m], t))
                               for i in range(n - m + 1)]
                    self.assertEqual(wildcard_pattern_matching(s, t), matches)
                    self.assertEqual(ConvolutionMod.get_mod(), 17)
            # More symbols than fit into a single digit at this pattern length.
            s = ''.join(chr(1000 + i) for i in range(2048))
            self.assertEqual(wildcard_pattern_matching(s, '*' + s[1:-1]), [True, False])
            self.assertEqual(wildcard_pattern_matching(s, s[1:] + s[:1]), [False])
            for match in (hamming_distances, wildcard_pattern_matching):
                with self.assertRaises(ValueError):
                    match('a', 'bb')
        finally:
            set_convolution_mod(original)

    def test_automaton_counts_and_output_order(self) -> None:
        rng = random.Random(31)
        for _ in range(80):
            words = [''.join(rng.choices('ab', k=rng.randrange(5))) for _ in range(rng.randrange(15))]
            ac = AhoCorasick()
            for word in words:
                ac.insert(word)
            for text in ('', 'aaaaa', ''.join(rng.choices('ab', k=20))):
                expected = [sum(text.startswith(w, i) for i in range(len(text) + 1)) for w in words]
                self.assertEqual(ac.count_occurrences(text), expected)
                state = 0
                for i in range(len(text) + 1):
                    if i:
                        state = ac.transition(state, text[i - 1])
                    ids = [j for j, w in enumerate(words) if text[:i].endswith(w)]
                    ids.sort(key=lambda j: -len(words[j]))
                    self.assertEqual(list(ac.match_ids(state)), ids)
                    self.assertEqual(list(ac.output[state]), ids)
            with self.assertRaises(IndexError):
                list(ac.match_ids(-1))
            with self.assertRaises(IndexError):
                ac.transition(len(ac.trie), 'a')
            for invalid in ('', 'A', 'ab', 'あ'):
                with self.assertRaises(ValueError):
                    ac.transition(0, invalid)
            with self.assertRaises(ValueError):
                ac.count_occurrences('x!')

    def test_automaton_many_shared_outputs(self) -> None:
        ac = AhoCorasick()
        for _ in range(4000):
            ac.insert('a')
        ac.insert('a' * 4000)
        self.assertEqual(ac.count_occurrences('a' * 8000), [8000] * 4000 + [4001])
        self.assertIsNone(ac._output)

    def test_suffix_and_palindrome_queries(self) -> None:
        rng = random.Random(41)
        for n in (*range(16), 110):
            s = ''.join(rng.choices('aaab\0😀', k=n))
            sa = SuffixArray(s)
            query = PalindromeQuery(s)
            weights = [rng.randrange(-5, 6) for _ in s]
            matrix = [[common_prefix(s[i:], s[j:]) for j in range(n)] for i in range(n)]
            self.assertEqual(sa.lcp_sums(), list(map(sum, matrix)))
            self.assertEqual(sa.lcp_sums(weights), [sum(x * w for x, w in zip(row, weights)) for row in matrix])
            with self.assertRaises(ValueError):
                sa.lcp_sums([1] * (n + 1))
            for t in ('', 'z', '\0', '😀', *[s[i:i+3] for i in range(n)]):
                l, r = sa.equal_range(t)
                self.assertEqual(l, sum(s[i:] < t for i in sa.arr))
                self.assertEqual(sa.arr[l:r], [i for i in sa.arr if s.startswith(t, i)])
            self.assertIsNone(sa.rmq)
            for l in range(n + 1):
                for r in range(l, n + 1):
                    a, b = sorted(rng.choices(range(n + 1), k=2))
                    x, y = s[l:r], s[a:b]
                    self.assertEqual(sa.compare_substrings(l, r, a, b), (x > y) - (x < y))
                    self.assertEqual(query.is_palindrome(l, r), x == x[::-1])
            for l, r in [(-1, 0), (0, n + 1), (1, 0)]:
                with self.assertRaises(IndexError):
                    query.is_palindrome(l, r)
                with self.assertRaises(IndexError):
                    sa.compare_substrings(0, n, l, r)

    def test_online_distinct_counts(self) -> None:
        rng = random.Random(51)
        sam = SuffixAutomaton()
        seen = set()
        s = ''
        for _ in range(90):
            s += rng.choice('abc')
            sam.extend(s[-1])
            seen.update(s[i:] for i in range(len(s)))
            self.assertEqual(sam.count_distinct_substrings(), len(seen))

    def test_trie_multiset(self) -> None:
        trie = Trie()
        rng = random.Random(61)
        counts: Counter[str] = Counter()
        for _ in range(600):
            word = ''.join(rng.choices('ab', k=rng.randrange(6)))
            count = rng.choice([0, 1, 2, 10**20])
            if rng.randrange(2):
                trie.insert(word, count)
                counts[word] += count
            else:
                possible = counts[word] >= count
                self.assertEqual(trie.erase(word, count), possible)
                if possible:
                    counts[word] -= count
            self.assertEqual(trie.count(word), counts[word])
            self.assertEqual(trie.lcp_sum(word), sum(c * common_prefix(word, v) for v, c in counts.items()))
            self.assertEqual(trie.prefix_count(''), sum(counts.values()))
        with self.assertRaises(ValueError):
            trie.erase('a', -1)
        with self.assertRaises(ValueError):
            trie.lcp_sum('xA')
