from collections import Counter
from itertools import permutations, product
import random
import unittest

from cplib.mathematics.matrix import MatrixMod
from cplib.string import (
    AhoCorasick,
    AutomatonDP,
    EditableRollingHash,
    GeneralizedSuffixArray,
    RollingHashMersenneMod,
    SubsequenceAutomaton,
    SuffixAutomaton,
    Trie,
    bitap,
    count_avoiding,
    maximal_strings,
    shortest_common_superstring,
)


def strings(n: int) -> list[str]:
    return [''.join(w) for i in range(n + 1) for w in product('ab', repeat=i)]


class AdvancedStringTest(unittest.TestCase):
    def test_generalized_suffixes(self) -> None:
        rng = random.Random(106)
        inputs = [[], ['', ''], ['a', '', 'a'], ['\0😀', '😀\0😀', '\0😀'],
                  ['a' * 100, 'a' * 99, 'aa'], [''] * 120 + ['aba', 'aba']]
        inputs += [rng.choices(strings(4), k=rng.randrange(7)) for _ in range(130)]
        for words in inputs:
            index = GeneralizedSuffixArray(words)
            suffixes = sorted((s[i:], d, i) for d, s in enumerate(words) for i in range(len(s)))
            self.assertEqual(index.arr, [(d, i) for _, d, i in suffixes])
            for j, (d, i) in enumerate(index.arr):
                self.assertEqual(index.rnk[d][i], j)
            for j, length in enumerate(index.lcp):
                a, b = suffixes[j][0], suffixes[j + 1][0]
                self.assertEqual(length, next((i for i, (x, y) in enumerate(zip(a, b)) if x != y),
                                              min(len(a), len(b))))
            for p in ('', 'a', 'aba', '😀', '\0', 'c'):
                l, r = index.equal_range(p)
                self.assertEqual(index.arr[l:r], [(d, i) for s, d, i in suffixes if s.startswith(p)])
            counts: Counter[str] = Counter()
            for s in words:
                counts.update({s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)})
            for k in range(1, len(words) + 2):
                best = min((s for s in counts if counts[s] >= k), key=lambda s: (-len(s), s), default='')
                self.assertEqual(index.longest_common_substring(k), best)
            self.assertEqual(index.longest_common_substring(), index.longest_common_substring(max(1, len(words))))
            with self.assertRaises(ValueError):
                index.longest_common_substring(0)

    def test_superstrings(self) -> None:
        rng = random.Random(72)
        self.assertEqual(maximal_strings(['b', 'ab', 'b', 'ba', '']), ['ab', 'ba'])
        for words in [[], [''], ['abc', 'a', 'ab'], ['\0あ', 'あ😀', '😀\0']] + [
            rng.choices(strings(4), k=rng.randrange(1, 7)) for _ in range(65)
        ]:
            result = shortest_common_superstring(words)
            self.assertTrue(all(s in result for s in words))
            best = sum(map(len, words))
            for order in permutations(words):
                s = ''
                for t in order:
                    if t not in s:
                        k = max(i for i in range(len(t) + 1) if s.endswith(t[:i]))
                        s += t[k:]
                best = min(best, len(s))
            self.assertEqual(len(result), best)

    def test_subsequence_selection(self) -> None:
        for s in [*strings(7), '😀ab😀', 'ab\0b']:
            ac = SubsequenceAutomaton(s)
            words = sorted({''.join(c for j, c in enumerate(s) if mask >> j & 1)
                            for mask in range(1, 1 << len(s))})
            for limit in (0, 1, 8, 3):
                self.assertEqual(ac.count_distinct_subsequences(limit), min(limit, len(words)))
                for i, word in enumerate(words):
                    self.assertEqual(ac.subsequence_rank(word, limit), min(i, limit))
            self.assertEqual([ac.kth_subsequence(i) for i in range(len(words))], words)
            self.assertEqual(ac.count_distinct_subsequences(), len(words))
            for i, word in enumerate(words):
                self.assertEqual(ac.subsequence_rank(word), i)
            for i in (-1, len(words)):
                with self.assertRaises(IndexError):
                    ac.kth_subsequence(i)
            self.assertEqual(ac.subsequence_rank(''), -1)
            self.assertEqual(ac.subsequence_rank(s + 'c'), -1)
        ac = SubsequenceAutomaton('ab' * 5000)
        self.assertEqual(ac.count_distinct_subsequences(10**18), 10**18)
        self.assertEqual(ac.kth_subsequence(5), 'aaaaaa')

    def test_bitap(self) -> None:
        rng = random.Random(11)
        for n in (0, 1, 5, 64, 141, 300):
            for m in (0, 1, 3, n // 2, n, n + 1):
                s = ''.join(rng.choices('a?b😀', k=n))
                t = ''.join(rng.choices('a?b😀', k=m))
                for wildcard in (None, '?'):
                    distances = [sum(x != y and wildcard not in (x, y) for x, y in zip(s[i:i+m], t))
                                 for i in range(n - m + 1)]
                    for k in (0, 1, 2, m // 3, m):
                        self.assertEqual(bitap(s, t, k, wildcard=wildcard),
                                         [i for i, d in enumerate(distances) if d <= k])
        for k, wildcard in [(-1, '?'), (0, ''), (1, '**')]:
            with self.assertRaises(ValueError):
                bitap('a', 'a', k, wildcard=wildcard)

    def test_trie_order(self) -> None:
        rng = random.Random(81)
        trie = Trie()
        words: list[str] = []
        for _ in range(400):
            word = rng.choice(strings(4))
            if rng.randrange(2):
                words.append(word)
                words.sort()
                trie.insert(word)
            elif word in words:
                trie.erase(word)
                words.remove(word)
            else:
                trie.insert(word, 0)
            target = rng.choice(strings(5))
            self.assertEqual(trie.rank(target), sum(w < target for w in words))
            self.assertEqual(trie.lower_bound(target), next((w for w in words if w >= target), None))
            self.assertEqual(trie.prefix_lengths(target), sorted({len(w) for w in words if target.startswith(w)}))
            if words:
                k = rng.randrange(len(words))
                self.assertEqual(trie.kth(k), words[k])
            with self.assertRaises(IndexError):
                trie.kth(len(words))
        trie.insert('', 10**30)
        self.assertEqual(trie.kth(10**30 - 1), '')

    def test_automaton_walks(self) -> None:
        original = MatrixMod(0, 0).get_mod()
        rng = random.Random(213)
        for _ in range(60):
            length = rng.randrange(8)
            patterns = rng.choices(strings(3), k=rng.randrange(5))
            alphabet = rng.choice(['', 'a', 'ab'])
            words = [''.join(x) for x in product(alphabet, repeat=length)]
            avoid = sum(all(p not in w for p in patterns) for w in words)
            cover = sum(all(p in w for p in patterns) for w in words)
            ac = AhoCorasick()
            for p in patterns:
                ac.insert(p)
            ac.build()
            masks = [sum(1 << i for i in ac.match_ids(v)) for v in range(len(ac.trie))]
            dp = AutomatonDP([row[:len(alphabet)] for row in ac.trie])
            for mod in (1, 6, 998244353):
                self.assertEqual(dp.count_covering(length, masks, len(patterns), mod), cover % mod)
                self.assertEqual(dp.counts(length, mod), dp.counts(length, mod, power=True))
                for power in (False, True):
                    self.assertEqual(count_avoiding(length, patterns, alphabet, mod, power=power), avoid % mod)
        self.assertEqual(MatrixMod(0, 0).get_mod(), original)
        self.assertEqual(count_avoiding(10**18, [], 'ab', power=True), pow(2, 10**18, 998244353))
        with self.assertRaises(IndexError):
            AutomatonDP([[1]])
        with self.assertRaises(ValueError):
            count_avoiding(0, [], 'aa')

    def test_reverse_uses_current_subtree_lengths(self) -> None:
        s = 'abcdefghijklmnopqrstuvwxyz0123456789AB'
        rh = EditableRollingHash(s)
        rh.reverse(20, 38)
        expected = s[:20] + s[20:][::-1]
        self.assertEqual(str(rh), expected)
        self.assertEqual(rh.get_hash(0, 38), RollingHashMersenneMod(expected).get_hash(0, 38))

    def test_editable_hash(self) -> None:
        rng = random.Random(0)
        for base in (1, 911382323, RollingHashMersenneMod.mod - 1):
            for s in ('', 'aabcあ😀\0' * 5):
                rh = EditableRollingHash(s, base)
                for _ in range(450):
                    n = len(s)
                    l, r = sorted(rng.choices(range(n + 1), k=2))
                    c = rng.choice('ab😀\0')
                    op = rng.randrange(5)
                    if op == 0 or not n:
                        rh.insert(l, c)
                        s = s[:l] + c + s[l:]
                    elif op == 1:
                        i = rng.randrange(n)
                        rh.erase(i)
                        s = s[:i] + s[i+1:]
                    elif op == 2:
                        rh.reverse(l, r)
                        s = s[:l] + s[l:r][::-1] + s[r:]
                    elif op == 3:
                        dest = rng.randrange(n - r + l + 1)
                        rh.move(l, r, dest)
                        rest = s[:l] + s[r:]
                        s = rest[:dest] + s[l:r] + rest[dest:]
                    else:
                        i = rng.randrange(n)
                        rh.set_char(i, c)
                        s = s[:i] + c + s[i+1:]
                    self.assertEqual(len(rh), len(s))
                    static = RollingHashMersenneMod(s, base)
                    a, b = sorted(rng.choices(range(len(s) + 1), k=2))
                    self.assertEqual(rh.get_hash(a, b), static.get_hash(a, b))
                    self.assertEqual(rh.get_reverse_hash(a, b), static.get_reverse_hash(a, b))
                    self.assertEqual(rh.get_hash(0, len(s)), static.get_hash(0, len(s)))
                    if rng.randrange(7) == 0:
                        self.assertEqual(str(rh), s)
                with self.assertRaises(IndexError):
                    rh.move(0, len(s), 1)
                with self.assertRaises(ValueError):
                    rh.set_char(0, 'ab')
                self.assertEqual(str(rh), s)

    def test_suffix_automaton_frequencies(self) -> None:
        for word in [*strings(6), 'banana😀banana', 'abbbabab']:
            sam = SuffixAutomaton()
            for i in range(len(word) + 1):
                if i:
                    sam.extend(word[i-1])
                s = word[:i]
                counts = Counter(s[l:r] for l in range(i) for r in range(l + 1, i + 1))
                hist = Counter(counts.values())
                self.assertEqual(sam.frequency_histogram(), [hist[k] for k in range(i + 1)])
                for p in [*counts, '', 'x']:
                    expected = [j for j in range(i + 1) if s.startswith(p, j)]
                    self.assertEqual(sam.count_occurrences(p), len(expected))
                    self.assertEqual(sam.occurrences(p), expected)
                    self.assertEqual(sorted(sam.occurrences(p, ordered=False)), expected)
