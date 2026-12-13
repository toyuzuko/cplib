from collections import Counter
from itertools import product
import random
import unittest

from cplib.string import (
    DynamicRollingHashMersenneMod,
    KMPAutomaton,
    LCPIntervalTree,
    PalindromicTree,
    RollingHashMersenneMod,
    SubsequenceAutomaton,
    SuffixArray,
    cyclic_shift_order,
    cyclic_shift_ranks,
    palindrome_partition,
    palindrome_partition_lengths,
)


def binary_strings(max_length: int):
    for n in range(max_length + 1):
        for chars in product('ab', repeat=n):
            yield ''.join(chars)


class StringExtensionsTest(unittest.TestCase):
    def test_automaton_transitions(self) -> None:
        for s in [*binary_strings(6), 'あ\0あ😀']:
            kmp = KMPAutomaton(s)
            subseq = SubsequenceAutomaton(s)
            for i in range(len(s) + 1):
                for c in 'ab😀\0あ':
                    t = s[:i] + c
                    expected = max(j for j in range(len(s) + 1) if t.endswith(s[:j]))
                    self.assertEqual(kmp.transition(i, c), expected)
                    pos = s.find(c, i)
                    self.assertEqual(subseq.transition(i, c), pos + 1 if pos >= 0 else -1)
            for ac in (kmp, subseq):
                for i in (-1, len(s) + 1):
                    with self.assertRaises(IndexError):
                        ac.transition(i, 'a')
                for c in ('', 'ab'):
                    with self.assertRaises(ValueError):
                        ac.transition(0, c)
            with self.assertRaises(IndexError):
                subseq.contains('', 0, len(s) + 1)

    def test_subsequence_ranges(self) -> None:
        rng = random.Random(52)
        for _ in range(1000):
            s = ''.join(rng.choices('aaab😀', k=rng.randrange(15)))
            word = ''.join(rng.choices('ab😀', k=rng.randrange(5)))
            l, r = sorted(rng.choices(range(len(s) + 1), k=2))
            chars = iter(s[l:r])
            self.assertEqual(SubsequenceAutomaton(s).contains(word, l, r), all(c in chars for c in word))

    def test_substring_selection_and_repetition(self) -> None:
        for s in [*binary_strings(7), 'あ\0あ😀', 'mississippi', 'abcabca']:
            sa = SuffixArray(s)
            counts = Counter(s[l:r] for l in range(len(s)) for r in range(l + 1, len(s) + 1))
            words = sorted(counts)
            self.assertEqual(sa.count_distinct_substrings(), len(words))
            for k, word in enumerate(words):
                l, r = sa.kth_substring_range(k)
                self.assertEqual(s[l:r], word)
                self.assertEqual(sa.kth_substring(k), word)
                self.assertEqual(sa.substring_rank(word), k)
            for k in (-1, len(words)):
                with self.assertRaises(IndexError):
                    sa.kth_substring(k)
            for word in ('', s + 'a'):
                self.assertEqual(sa.substring_rank(word), -1)
            for k in range(1, len(s) + 2):
                expected = max((w for w in words if counts[w] >= k), key=len, default='')
                self.assertEqual(sa.longest_repeated_substring(k), expected)
            with self.assertRaises(ValueError):
                sa.longest_repeated_substring(0)
            self.assertIsNone(sa.rmq)

    def test_lcp_interval_tree(self) -> None:
        for s in [*binary_strings(7), 'mississippi', '😀\0😀😀', 'abacaba' * 20]:
            sa = SuffixArray(s)
            tree = LCPIntervalTree(sa)
            self.assertEqual(tree.parent[0], -1)
            self.assertEqual(tree.depth[0], 0)
            self.assertEqual((tree.left[0], tree.right[0]), (0, len(s)))
            self.assertEqual(sorted(tree.postorder), list(range(len(tree))))
            seen: set[int] = set()
            for v in tree.postorder:
                l, r = tree.left[v], tree.right[v]
                if v and not tree.children[v]:
                    self.assertEqual(r - l, 1)
                    self.assertEqual(tree.leaf[sa.arr[l]], v)
                    self.assertEqual(tree.depth[v], len(s) - sa.arr[l])
                else:
                    if v:
                        self.assertGreaterEqual(len(tree.children[v]), 2)
                        self.assertEqual(tree.depth[v], min(sa.lcp[l:r - 1]))
                        self.assertGreater(tree.depth[v], tree.depth[tree.parent[v]])
                    pos = l
                    for child in tree.children[v]:
                        self.assertIn(child, seen)
                        self.assertEqual(tree.parent[child], v)
                        self.assertEqual(tree.left[child], pos)
                        pos = tree.right[child]
                    self.assertEqual(pos, r)
                seen.add(v)
            edges = sum(tree.depth[v] - tree.depth[tree.parent[v]] for v in range(1, len(tree)))
            self.assertEqual(edges, sa.count_distinct_substrings())
            self.assertIsNone(sa.rmq)

    def test_rotation_ties(self) -> None:
        for s in [*binary_strings(8), 'あ😀\0' * 4, 'banana', 'ab' * 100 + 'b']:
            rotations = [s[i:] + s[:i] for i in range(len(s))]
            ranks = {w: i for i, w in enumerate(sorted(set(rotations)))}
            self.assertEqual(cyclic_shift_order(s), sorted(range(len(s)), key=rotations.__getitem__))
            self.assertEqual(cyclic_shift_ranks(s), [ranks[w] for w in rotations])

    def test_series_and_partition(self) -> None:
        rng = random.Random(24)
        texts = [''.join(rng.choices('abc😀', k=70)) for _ in range(50)]
        for s in [*binary_strings(9), *texts, 'abacaba' * 15]:
            tree = PalindromicTree()
            dp = [0]
            for i, c in enumerate(s, 1):
                v = tree.extend(c)
                parts = [j for j in range(i) if s[j:i] == s[j:i][::-1]]
                dp.append(1 + min(dp[j] for j in parts))
                lengths: list[int] = []
                while v > 1:
                    jump = tree.series_link[v]
                    self.assertNotEqual(tree.diff[v], tree.diff[jump])
                    lengths.extend(range(tree.length[v], tree.length[jump], -tree.diff[v]))
                    v = jump
                self.assertEqual(lengths, [i - j for j in parts])
            self.assertEqual(palindrome_partition_lengths(s), dp)
            ranges = palindrome_partition(s)
            self.assertEqual(len(ranges), dp[-1])
            end = 0
            for l, r in ranges:
                self.assertEqual(end, l)
                self.assertLess(l, r)
                self.assertEqual(s[l:r], s[l:r][::-1])
                end = r
            self.assertEqual(end, len(s))
        self.assertEqual(palindrome_partition('x' * 10000), [(0, 10000)])

    def test_bidirectional_hash_and_updates(self) -> None:
        rng = random.Random(32)
        for base in (1, 3, 911382323, RollingHashMersenneMod.mod - 1):
            chars = list('abb😀\0あabc')
            dynamic = DynamicRollingHashMersenneMod(''.join(chars), base)
            for _ in range(24):
                i = rng.randrange(len(chars))
                chars[i] = rng.choice('aab\0😀あ')
                dynamic.set_char(i, chars[i])
                static = RollingHashMersenneMod(''.join(chars), base)
                for l in range(len(chars) + 1):
                    for r in range(l, len(chars) + 1):
                        mid = (l + r) // 2
                        expected = sum(ord(c) * base**j for j, c in enumerate(chars[l:r][::-1])) % static.mod
                        for rh in (static, dynamic):
                            self.assertEqual(rh.get_reverse_hash(l, r), expected)
                            self.assertEqual(rh.concat(rh.get_hash(l, mid), rh.get_hash(mid, r), mid - l),
                                             static.get_hash(l, r))
                            if base == 911382323:
                                self.assertEqual(rh.is_palindrome(l, r), chars[l:r] == chars[l:r][::-1])

    def test_hash_common_lengths(self) -> None:
        rng = random.Random(62)
        for _ in range(150):
            s, t = [''.join(rng.choices('aaab😀', k=rng.randrange(22))) for _ in range(2)]
            a = RollingHashMersenneMod(s)
            b = DynamicRollingHashMersenneMod(t)
            if t:
                t = 'a' + t[1:]
                b.set_char(0, 'a')
            for _ in range(8):
                i, j = rng.randrange(len(s) + 1), rng.randrange(len(t) + 1)
                cap = rng.randrange(12)
                prefix = max(k for k in range(min(len(s) - i, len(t) - j) + 1) if s[i:i+k] == t[j:j+k])
                suffix = max(k for k in range(min(i, j) + 1) if s[i-k:i] == t[j-k:j])
                self.assertEqual(a.lcp(i, j, b), prefix)
                self.assertEqual(b.lcs(j, i, a), suffix)
                self.assertEqual(b.lcp(j, i, a, cap), min(prefix, cap))
                self.assertEqual(a.lcs(i, j, b, cap), min(suffix, cap))
            with self.assertRaises(ValueError):
                a.lcs(0, 0, RollingHashMersenneMod(t, 5))
            with self.assertRaises(ValueError):
                a.lcp(0, 0, limit=-1)
            with self.assertRaises(IndexError):
                a.lcs(-1, 0)
