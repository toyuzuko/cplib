<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.binarytrie

[English](binarytrie.md)

[パッケージガイド](../README.ja.md) · [ソース](../binarytrie.py)

[`BinaryTrie`](#binarytrie) · [`MergeableBinaryTrie`](#mergeablebinarytrie) · [`RangeSortRangeProd`](#rangesortrangeprod)

## `BinaryTrie`

[メソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L13) · [Library Checker · ordered_set.trie](../../../test/library_checker/ordered_set.trie.test.py) · [Library Checker · set_xor_min](../../../test/library_checker/set_xor_min.test.py)

整数集合操作用の二分トライ。

整数をビット列として保持し、挿入・削除・順序統計クエリと全要素への一括 XOR に対応するトライ。

```python
BinaryTrie(bitlen: int)
```

指定ビット長の BinaryTrie を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `bitlen` | `int` | トライに格納する整数のビット長。 |

**構築時間** — O(1)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | bitlen が負の場合。bitlen が 0 ならキー 0 だけを許します。 |

**使用例**

```python
from cplib.datastructure import BinaryTrie

trie = BinaryTrie(20)  # Support integers up to 2^20-1
trie.add(5)  # => True
trie.add(3)  # => True
trie.add(7)  # => True
trie[1]  # Get 2nd smallest element (0-indexed)  => 5
trie.all_xor(2)  # XOR all elements with 2
trie.min()  # Now minimum is 3^2 = 1
```

**注意点**

要素をソート順に保持し、部分木サイズに基づく順序統計量を効率的に処理します。

**空間計算量**

これまでに挿入された異なるビットパターン数を k として O(k * bitlen)。削除してもトライノードは解放されません。

### `BinaryTrie` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add`](#binarytrieadd) | トライに整数を追加します。 | O(bitlen) |
| [`discard`](#binarytriediscard) | 指定した値が存在する場合に削除します。 | O(bitlen). |
| [`remove`](#binarytrieremove) | 指定された値を削除します。 | O(bitlen). |
| [`all_xor`](#binarytrieall_xor) | トライ内の全要素に XOR を適用します。 | O(1) |
| [`min`](#binarytriemin) | トライの最小要素を取得します。 | O(bitlen) |
| [`max`](#binarytriemax) | トライの最大要素を取得します。 | O(bitlen) |
| [`index`](#binarytrieindex) | 要素を昇順に並べたとき、``x`` が最初に現れる位置の添字を返します。 | O(bitlen). |
| [`bisect_left`](#binarytriebisect_left) | ``x`` より厳密に小さい要素の数を返します。 | O(bitlen). |
| [`bisect_right`](#binarytriebisect_right) | ``x`` 以下の要素の数を返します。 | O(bitlen). |
| [`successor`](#binarytriesuccessor) | ``x`` 以上の最小の格納キーを返します。 | O(bitlen). |
| [`predecessor`](#binarytriepredecessor) | ``x`` 以下の最大の格納キーを返します。 | O(bitlen). |
| [`__contains__`](#binarytrie__contains__) | トライに整数が含まれるか確認します。 | O(bitlen) |
| [`__len__`](#binarytrie__len__) | トライの要素数を取得します。 | O(1) |
| [`__getitem__`](#binarytrie__getitem__) | トライ構造内で k 番目に小さい要素を取得します。 | O(bitlen) |

### `BinaryTrie.add`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L72)

```python
add(x: int) -> bool
```

トライに整数を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 追加する整数（[0, 2^bitlen) の範囲内）。 |

**戻り値** — 整数が追加された場合は True、すでに存在していた場合は False

| 例外 | 説明 |
| --- | --- |
| `ValueError` | x が [0, 2^bitlen) の範囲外の場合。 |

**使用例**

```python
from cplib.datastructure import BinaryTrie

trie = BinaryTrie(10)
trie.add(42)  # => True
trie.add(42)  # Already exists  => False
```

**時間計算量** — O(bitlen)

### `BinaryTrie.discard`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L116)

```python
discard(x: int) -> bool
```

指定した値が存在する場合に削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 削除する値。 |

**戻り値** — 削除した場合は True、そうでなければ False。

**注意点** — 格納範囲外の値や未登録の候補値は存在しないものとして扱います。

**時間計算量** — O(bitlen).

### `BinaryTrie.remove`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L152)

```python
remove(x: int) -> None
```

指定された値を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 削除する値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | 値が存在しない場合。 |

**注意点** — 格納範囲外の値や未登録の候補値は存在しないものとして扱います。

**時間計算量** — O(bitlen).

### `BinaryTrie.all_xor`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L221)

```python
all_xor(x: int) -> None
```

トライ内の全要素に XOR を適用します。

全要素への XOR をグローバル値として保持し、必要時に適用する遅延方式です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | すべての要素と XOR 演算を行う値 |

**使用例**

```python
from cplib.datastructure import BinaryTrie

trie = BinaryTrie(10)
trie.add(5)  # Binary: 101  => True
trie.add(3)  # Binary: 011  => True
trie.all_xor(6)  # XOR with 110
trie.min()  # 3^6 = 5, 5^6 = 3, so min is 3  => 3
```

**時間計算量** — O(1)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | x が [0, 2**bitlen) の範囲外の場合。トライは変更されません。 |

**戻り値** — なし。

### `BinaryTrie.min`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L254)

```python
min() -> int
```

トライの最小要素を取得します。

**戻り値** — 最小要素。

**時間計算量** — O(bitlen)

| 例外 | 説明 |
| --- | --- |
| `IndexError` | トライが空の場合。 |

### `BinaryTrie.max`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L269)

```python
max() -> int
```

トライの最大要素を取得します。

**戻り値** — 最大要素。

**時間計算量** — O(bitlen)

| 例外 | 説明 |
| --- | --- |
| `IndexError` | トライが空の場合。 |

### `BinaryTrie.index`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L336)

```python
index(x: int) -> int
```

要素を昇順に並べたとき、``x`` が最初に現れる位置の添字を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 検索値。 |

**戻り値** — 最初に出現する位置の添字（0 始まり）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 値が存在しない場合。 |

**使用例**

```pycon
>>> from cplib.datastructure import BinaryTrie
>>> trie = BinaryTrie(4)
>>> for value in (1, 3, 5, 7): _ = trie.add(value)
>>> trie.index(5)
2
>>> trie.index(4)
Traceback (most recent call last):
    ...
ValueError: given value is not contained
```

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(bitlen).

### `BinaryTrie.bisect_left`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L381)

```python
bisect_left(x: int) -> int
```

``x`` より厳密に小さい要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 検索値。 |

**戻り値** — ソート順での挿入位置（0 からサイズまで）。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**使用例**

```python
from cplib.datastructure import BinaryTrie

trie = BinaryTrie(4)
for value in (1, 3, 5, 7): _ = trie.add(value)
trie.bisect_left(5), trie.bisect_right(5)  # => (2, 3)
trie.bisect_left(-1), trie.bisect_right(100)  # => (0, 4)
```

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(bitlen).

### `BinaryTrie.bisect_right`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L425)

```python
bisect_right(x: int) -> int
```

``x`` 以下の要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 格納範囲外の値も含む検索値。 |

**戻り値** — 挿入位置は ``[0, len(self)]`` の範囲内です。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(bitlen).

### `BinaryTrie.successor`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L443)

```python
successor(x: int, inclusive: bool = True) -> int | None
```

``x`` 以上の最小の格納キーを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 検索キー。未登録の値や [0, 2**bitlen) の範囲外の値も指定できます。 |
| `inclusive` | `bool` | False の場合、x より厳密に大きいキーを必須とします。 |

**戻り値** — 一致する格納キー。なければ None。

**時間計算量** — O(bitlen).

**空間計算量** — O(1) の補助記憶領域。

### `BinaryTrie.predecessor`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L464)

```python
predecessor(x: int, inclusive: bool = True) -> int | None
```

``x`` 以下の最大の格納キーを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 検索キー。未登録の値や [0, 2**bitlen) の範囲外の値も指定できます。 |
| `inclusive` | `bool` | False の場合、x より厳密に小さいキーを必須とします。 |

**戻り値** — 一致する格納キー。なければ None。

**時間計算量** — O(bitlen).

**空間計算量** — O(1) の補助記憶領域。

### `BinaryTrie.__contains__`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L174)

```python
__contains__(x: int) -> bool
```

トライに整数が含まれるか確認します。

**時間計算量** — O(bitlen)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 存在を確認する整数。格納範囲外の値は存在しないものとして扱います。 |

**戻り値** — 整数がトライに存在する場合は True、それ以外の場合は False

**使用例**

```python
from cplib.datastructure import BinaryTrie

trie = BinaryTrie(10)
trie.add(42)  # => True
42 in trie  # => True
43 in trie  # => False
```

### `BinaryTrie.__len__`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L210)

```python
__len__() -> int
```

トライの要素数を取得します。

**時間計算量** — O(1)

**戻り値** — トライの要素数。

### `BinaryTrie.__getitem__`

[BinaryTrie のメソッド](#binarytrie-メソッド) · [ソース](../binarytrie.py#L284)

```python
__getitem__(k: int) -> int
```

トライ構造内で k 番目に小さい要素を取得します。

**時間計算量** — O(bitlen)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `int` | 取得する要素の添字（0 始まり）。 |

**戻り値** — k 番目に小さい要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | k が [0, len(trie)) の範囲外の場合。 |

**使用例**

```python
from cplib.datastructure import BinaryTrie

trie = BinaryTrie(10)
for x in [5, 3, 7, 1]: _ = trie.add(x)
trie[0]  # Smallest element  => 1
trie[2]  # 3rd smallest element  => 5
```

## `MergeableBinaryTrie`

[メソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L486) · [Library Checker · ordered_set.mergeable_trie](../../../test/library_checker/ordered_set.mergeable_trie.test.py) · [Library Checker · point_set_range_composite_large_array.trie](../../../test/library_checker/point_set_range_composite_large_array.trie.test.py)

結合的な演算に対応し、複数のトライを併合できる二分トライです。

複数の独立したトライを併合・分割できる二分トライです。各葉に ValueT 型の値を格納し、結合的な演算による部分木の積を保持します。非可換な演算に対応するため、順方向と逆方向の積を計算できます。

```python
MergeableBinaryTrie(
    bitlen: int,
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
    calc_reverse: bool = False,
)
```

指定されたパラメータで MergeableBinaryTrie を初期化します。

**構築時間** — O(1)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `bitlen` | `int` | 格納する整数のビット長（[0, 2^bitlen) の値を扱います）。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | ValueT 型の値に対する結合的二項演算。 |
| `e` | `ValueT` | 演算の単位元（op(e, x) = op(x, e) = x）。 |
| `calc_reverse` | `bool` | True の場合、キー降順の積も保持します。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | bitlen が負の場合。bitlen が 0 ならキー 0 だけを許します。 |

| 属性 | 説明 |
| --- | --- |
| `bitlen` | 整数の最大ビット長。格納できる値の範囲は [0, 2^bitlen)。 |
| `op` | ValueT 型の値に対する結合的二項演算。 |
| `e` | 演算の単位元。 |
| `calc_reverse` | 順方向の積に加え、逆方向の積も保持するかどうか。 |
| `ptr` | 全ノードの子ポインタと親ポインタを格納するリスト。 |
| `cnt_type` | 各ノードの個数情報と種類を表すフラグ（根・葉）を格納したリスト。 |
| `sum` | 全ノードの部分木積を格納するリスト（calc_reverse=True なら逆順の積も保持）。 |
| `free_nodes` | 削除後に再利用のためにマークされたノードの添字一覧 |

**時間計算量**

- `new_trie` は `O(1)`。
- `add`・`discard`・`contains` は `O(bitlen)`。
- `index`・`bisect_left` は `O(bitlen)`。
- `size` は `O(1)`。
- `__len__` は `O(P)`。P は割り当て済みのノード用スロットの数です。
- `get` は `O(bitlen)`。
- `prod` は `O(1)`。
- `merge` は `O(v)`。v は重なり合うノードの組の数です。
- `split` は `O(bitlen)`。

**使用例**

```python
from cplib.datastructure import MergeableBinaryTrie

trie = MergeableBinaryTrie(20, lambda x, y: x + y, 0, calc_reverse=True)
root1 = trie.new_trie()
trie.add(root1, 5, 10)  # key=5, value=10  => True
trie.add(root1, 3, 20)  # key=3, value=20  => True
trie.prod(root1)  # (forward_sum, reverse_sum)  => (30, 30)
root2 = trie.new_trie()
trie.add(root2, 7, 15)  # => True
merged = trie.merge(root1, root2)  # Merge tries
trie.size(merged)  # => 3
```

**注意点**

各トライはキー順に要素を保持し、効率よく併合・分割できます。順方向積はキー昇順です。逆方向積は calc_reverse=True の場合のみ保持し、それ以外では prod の第 2 成分は e です。

**空間計算量**

割り当て済みノードスロット数を P として O(P)。重複ノードは併合時に再利用しますが、discard では経路を解放しません。add または split はそれぞれ O(bitlen) 個のノードを割り当てる場合があります。

### `MergeableBinaryTrie` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`new_trie`](#mergeablebinarytrienew_trie) | 新しい空のトライを作成し、根の添字を返します。 | O(1) |
| [`add`](#mergeablebinarytrieadd) | 指定したトライに、関連する値を持つ整数を追加します。 | O(bitlen) |
| [`discard`](#mergeablebinarytriediscard) | 指定した値が存在する場合に削除します。 | 集約演算を O(1) として O(bitlen)。 |
| [`remove`](#mergeablebinarytrieremove) | 指定された値を削除します。 | 集約演算を O(1) として O(bitlen)。 |
| [`contains`](#mergeablebinarytriecontains) | 指定されたトライに整数が含まれているかどうかを確認します。 | O(bitlen) |
| [`index`](#mergeablebinarytrieindex) | 要素を昇順に並べたとき、``x`` が最初に現れる位置の添字を返します。 | O(bitlen). |
| [`bisect_left`](#mergeablebinarytriebisect_left) | ``x`` より厳密に小さい要素の数を返します。 | O(bitlen). |
| [`bisect_right`](#mergeablebinarytriebisect_right) | ``x`` 以下の要素の数を返します。 | O(bitlen). |
| [`successor`](#mergeablebinarytriesuccessor) | ``x`` 以上の最小の格納キーを返します。 | O(bitlen). |
| [`predecessor`](#mergeablebinarytriepredecessor) | ``x`` 以下の最大の格納キーを返します。 | O(bitlen). |
| [`size`](#mergeablebinarytriesize) | 指定されたトライ内の要素数を取得します。 | O(1) |
| [`merge`](#mergeablebinarytriemerge) | 2 つのトライを 1 つに併合します。 | 走査した重なり合うノードの組数を v として O(v)。組ごとに root2 のノードを 1 つ解放します。再利用も割り当てとして数えると、M 回の併合と A 回のノード割り当てにわたる併合の総計算量は O(A + M) です。 |
| [`split`](#mergeablebinarytriesplit) | トライを、[0, x) のキーを持つトライと [x, 2^bitlen) のキーを持つトライに分割します。 | O(bitlen) |
| [`get`](#mergeablebinarytrieget) | 指定したトライ内の k 番目に小さい要素とその値を取得します。 | O(bitlen) |
| [`prod`](#mergeablebinarytrieprod) | 指定されたトライ内のすべての値の積を求めます。 | O(1) |
| [`safe_split`](#mergeablebinarytriesafe_split) | x が未登録でも、任意の境界 x でトライを分割できます。 | O(bitlen) |
| [`__contains__`](#mergeablebinarytrie__contains__) | 整数がトライのいずれかに含まれているかどうかを確認します。 | O(P + R * bitlen)、ここで P は割り当てられたノードスロット数、R はアクティブな根数 |
| [`__len__`](#mergeablebinarytrie__len__) | すべてのトライに含まれる要素数を取得します。 | O(P)、ここで P は割り当てられたノードスロットの数を表す |

### `MergeableBinaryTrie.new_trie`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L629)

```python
new_trie() -> int
```

新しい空のトライを作成し、根の添字を返します。

**戻り値** — int: 新たに作成されたトライ構造の根の添字

**使用例**

```python
from cplib.datastructure import MergeableBinaryTrie

trie = MergeableBinaryTrie(10, lambda x, y: x + y, 0)
root = trie.new_trie()
trie.size(root)  # => 0
```

**時間計算量** — O(1)

### `MergeableBinaryTrie.add`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L651)

```python
add(root: int, x: int, val: ValueT, update: bool = False) -> bool
```

指定したトライに、関連する値を持つ整数を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 操作対象のトライの根の添字。 |
| `x` | `int` | 追加する整数キー（[0, 2^bitlen) の範囲内である必要があります） |
| `val` | `ValueT` | キーに関連付ける値 |
| `update` | `bool` | True の場合、キーがすでにあれば値を更新します。 |

**戻り値** — 新しいキーを追加した場合は True。値の更新を含め、既存キーの場合は False。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | x が範囲外の場合、または root が有効な根でない場合 |

**使用例**

```python
from cplib.datastructure import MergeableBinaryTrie

trie = MergeableBinaryTrie(10, lambda x, y: x + y, 0)
root = trie.new_trie()
trie.add(root, 42, 100)  # => True
trie.add(root, 42, 200)  # Already exists  => False
trie.add(root, 42, 300, update=True)  # Update value  => False
```

**時間計算量** — O(bitlen)

### `MergeableBinaryTrie.discard`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L714)

```python
discard(root: int, x: int) -> bool
```

指定した値が存在する場合に削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 操作対象のトライの有効な根。 |
| `x` | `int` | 削除する値。 |

**戻り値** — 削除した場合は True、そうでなければ False。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 根が無効な場合。 |

**注意点** — 格納範囲外の値や未登録の候補値は存在しないものとして扱います。

**時間計算量** — 集約演算を O(1) として O(bitlen)。

### `MergeableBinaryTrie.remove`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L766)

```python
remove(root: int, x: int) -> None
```

指定された値を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 操作対象のトライの有効な根。 |
| `x` | `int` | 削除する値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | 値が存在しない場合。 |
| `ValueError` | 根が無効な場合。 |

**注意点** — 格納範囲外の値や未登録の候補値は存在しないものとして扱います。

**時間計算量** — 集約演算を O(1) として O(bitlen)。

### `MergeableBinaryTrie.contains`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L790)

```python
contains(root: int, x: int) -> bool
```

指定されたトライに整数が含まれているかどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 操作対象のトライの根の添字。 |
| `x` | `int` | 検索する整数キー。格納範囲外の値は存在しないものとして扱います。 |

**戻り値** — bool: キーがトライに存在する場合は True、存在しない場合は False

| 例外 | 説明 |
| --- | --- |
| `ValueError` | root が有効な根でない場合。 |

**時間計算量** — O(bitlen)

### `MergeableBinaryTrie.index`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L851)

```python
index(root: int, x: int) -> int
```

要素を昇順に並べたとき、``x`` が最初に現れる位置の添字を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 操作対象のトライの有効な根。 |
| `x` | `int` | 検索値。 |

**戻り値** — 最初に出現する位置の添字（0 始まり）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 値が存在しない場合、または根が無効な場合。 |

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(bitlen).

### `MergeableBinaryTrie.bisect_left`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L891)

```python
bisect_left(root: int, x: int) -> int
```

``x`` より厳密に小さい要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 操作対象のトライの有効な根。 |
| `x` | `int` | 検索値。 |

**戻り値** — ソート順での挿入位置（0 からサイズまで）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 根が無効な場合。 |

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(bitlen).

### `MergeableBinaryTrie.bisect_right`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L935)

```python
bisect_right(root: int, x: int) -> int
```

``x`` 以下の要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 操作対象のトライの有効な根。 |
| `x` | `int` | 検索値。 |

**戻り値** — ソート順での挿入位置（0 からサイズまで）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 根が無効な場合。 |

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(bitlen).

### `MergeableBinaryTrie.successor`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L961)

```python
successor(root: int, x: int, inclusive: bool = True) -> int | None
```

``x`` 以上の最小の格納キーを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 操作対象のトライの有効な根。 |
| `x` | `int` | 検索キー。未登録の値や [0, 2**bitlen) の範囲外の値も指定できます。 |
| `inclusive` | `bool` | False の場合、x より厳密に大きいキーを必須とします。 |

**戻り値** — 一致する格納キー。なければ None。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 根が無効な場合。 |

**時間計算量** — O(bitlen).

**空間計算量** — O(1) の補助記憶領域。

### `MergeableBinaryTrie.predecessor`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L988)

```python
predecessor(root: int, x: int, inclusive: bool = True) -> int | None
```

``x`` 以下の最大の格納キーを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 操作対象のトライの有効な根。 |
| `x` | `int` | 検索キー。未登録の値や [0, 2**bitlen) の範囲外の値も指定できます。 |
| `inclusive` | `bool` | False の場合、x より厳密に小さいキーを必須とします。 |

**戻り値** — 一致する格納キー。なければ None。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 根が無効な場合。 |

**時間計算量** — O(bitlen).

**空間計算量** — O(1) の補助記憶領域。

### `MergeableBinaryTrie.size`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L1015)

```python
size(root: int) -> int
```

指定されたトライ内の要素数を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 操作対象のトライの根の添字。 |

**戻り値** — int: トライ構造内の要素数

| 例外 | 説明 |
| --- | --- |
| `ValueError` | root が有効な根でない場合。 |

**時間計算量** — O(1)

### `MergeableBinaryTrie.merge`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L1050)

```python
merge(root1: int, root2: int) -> int
```

2 つのトライを 1 つに併合します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root1` | `int` | 1 つ目のトライの根の添字（併合後の結果）。 |
| `root2` | `int` | 2 つ目のトライの根の添字（併合後は無効）。 |

**戻り値** — int: 併合されたトライの根の添字（root1 と同じ）

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの根が無効な場合、または両方の根が同じ場合。 |

**使用例**

```python
from cplib.datastructure import MergeableBinaryTrie

trie = MergeableBinaryTrie(10, lambda x, y: x + y, 0)
root1 = trie.new_trie()
root2 = trie.new_trie()
trie.add(root1, 3, 10)  # => True
trie.add(root2, 5, 20)  # => True
merged = trie.merge(root1, root2)
trie.size(merged)  # => 2
```

**時間計算量**

走査した重なり合うノードの組数を v として O(v)。組ごとに root2 のノードを 1 つ解放します。再利用も割り当てとして数えると、M 回の併合と A 回のノード割り当てにわたる併合の総計算量は O(A + M) です。

**注意点**

両トライに同じキーがある場合は root1 の値を残します。削除済みキーは存在しないため root2 の値を上書きしません。併合で消費された根は再使用できず、整数スロットは後で再利用される場合があります。

### `MergeableBinaryTrie.split`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L1135)

```python
split(root: int, x: int) -> tuple[int, int]
```

トライを、[0, x) のキーを持つトライと [x, 2^bitlen) のキーを持つトライに分割します。

警告: x がトライに存在せず、有効な分割境界でもない場合、動作は未定義です。任意の x で安全に分割するには safe_split() を使ってください。

この操作は破壊的です。入力の根はスナップショットとして残らないため、以降は返された根を使ってください。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 分割するトライの根の添字 |
| `x` | `int` | 分割ポイント（[0, 2^bitlen] の範囲内で指定する必要があります） |

**戻り値** — tuple[int, int]: (left_root, right_root)。左のトライは [0, x) のキー、右のトライは [x, 2^bitlen) のキーを含みます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | x が範囲外の場合、または root が有効な根でない場合 |

**使用例**

```python
from cplib.datastructure import MergeableBinaryTrie

trie = MergeableBinaryTrie(10, lambda x, y: x + y, 0)
root = trie.new_trie()
for i in [1, 3, 5, 7]: _ = trie.add(root, i, i * 10)
left, right = trie.split(root, 5)  # Split at an existing key
trie.size(left)  # Contains 1, 3  => 2
trie.size(right)  # Contains 5, 7  => 2
```

**注意点**

x がトライ内のキー、または自然な分割境界なら正しく動作します。任意の分割点には、すべてのケースを扱う safe_split() を使ってください。

**時間計算量** — O(bitlen)

### `MergeableBinaryTrie.get`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L1237)

```python
get(root: int, k: int) -> tuple[int, ValueT]
```

指定したトライ内の k 番目に小さい要素とその値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 操作対象のトライの根の添字。 |
| `k` | `int` | 取得する要素の添字（0 始まり）。 |

**戻り値** — tuple[int, ValueT]: k 番目に小さい要素の (key, value)。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | root が有効な根でない場合。 |
| `IndexError` | k が [0, size(root)) の範囲外の場合。 |

**使用例**

```python
from cplib.datastructure import MergeableBinaryTrie

trie = MergeableBinaryTrie(10, lambda x, y: x + y, 0)
root = trie.new_trie()
trie.add(root, 5, 50)  # => True
trie.add(root, 3, 30)  # => True
trie.get(root, 0)  # Smallest element  => (3, 30)
trie.get(root, 1)  # Second smallest  => (5, 50)
```

**時間計算量** — O(bitlen)

### `MergeableBinaryTrie.prod`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L1289)

```python
prod(root: int) -> tuple[ValueT, ValueT]
```

指定されたトライ内のすべての値の積を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 操作対象のトライの根の添字。 |

**戻り値**

tuple[ValueT, ValueT]: (forward_product, reverse_product)。前者はキー昇順、後者は calc_reverse=True なら降順で計算し、そうでなければ e。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | root が有効な根でない場合。 |

**使用例**

```python
from cplib.datastructure import MergeableBinaryTrie

trie = MergeableBinaryTrie(10, lambda x, y: x + y, 0)
root = trie.new_trie()
trie.add(root, 3, 10)  # => True
trie.add(root, 5, 20)  # => True
trie.prod(root)  # Sum of values: 10 + 20 = 30  => (30, 0)
```

**時間計算量** — O(1)

### `MergeableBinaryTrie.safe_split`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L1321)

```python
safe_split(root: int, x: int) -> tuple[int, int]
```

x が未登録でも、任意の境界 x でトライを分割できます。

split() を安全に呼ぶラッパーです。x がトライにない場合を含む境界条件を処理し、bisect_left で有効な分割位置を求めます。

この操作は分割と同様に破壊的です。後続の処理には返された根を使用してください。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | 分割するトライの根の添字 |
| `x` | `int` | 分割ポイント（[0, 2^bitlen] の範囲内で指定する必要があります） |

**戻り値**

tuple[int, int]: (left_root, right_root)。左は x 未満のキー、右は x 以上のキーを含みます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | x が範囲外の場合、または root が有効な根でない場合 |

**使用例**

```python
from cplib.datastructure import MergeableBinaryTrie

trie = MergeableBinaryTrie(10, lambda x, y: x + y, 0)
root = trie.new_trie()
for i in [0, 1, 5, 7]: _ = trie.add(root, i, i * 10)
left, right = trie.safe_split(root, 2)  # Split at 2 (doesn't exist)
trie.size(left)  # Contains 0, 1  => 2
trie.size(right)  # Contains 5, 7  => 2
root = trie.merge(left, right)  # Restore the full set before splitting again.
left2, right2 = trie.safe_split(root, 5)  # Split at 5 (exists)
trie.size(left2)  # Contains 0, 1  => 2
trie.size(right2)  # Contains 5, 7  => 2
```

**時間計算量** — O(bitlen)

### `MergeableBinaryTrie.__contains__`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L823)

```python
__contains__(x: int) -> bool
```

整数がトライのいずれかに含まれているかどうかを確認します。

**時間計算量** — O(P + R * bitlen)、ここで P は割り当てられたノードスロット数、R はアクティブな根数

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 存在を確認する整数キー（[0, 2^bitlen) の範囲内）。 |

**戻り値** — bool: キーがいずれかのトライに存在する場合は True、それ以外は False

**使用例**

```python
from cplib.datastructure import MergeableBinaryTrie

trie = MergeableBinaryTrie(10, lambda x, y: x + y, 0)
root = trie.new_trie()
trie.add(root, 42, 100)  # => True
42 in trie  # => True
43 in trie  # => False
```

### `MergeableBinaryTrie.__len__`

[MergeableBinaryTrie のメソッド](#mergeablebinarytrie-メソッド) · [ソース](../binarytrie.py#L1035)

```python
__len__() -> int
```

すべてのトライに含まれる要素数を取得します。

**時間計算量** — O(P)、ここで P は割り当てられたノードスロットの数を表す

**戻り値** — int: すべてのトライに含まれる要素の総数。

## `RangeSortRangeProd`

[メソッド](#rangesortrangeprod-メソッド) · [ソース](../binarytrie.py#L1382) · [Library Checker · point_set_range_sort_range_composite](../../../test/library_checker/point_set_range_sort_range_composite.test.py)

相異なる整数キーを持つ列の区間ソートと順序付き積。

区間ソートと区間積クエリに対応します。各位置にキーと値を持つ配列を保持し、効率よく区間ソートし、値の区間積を求めます。

```python
RangeSortRangeProd(
    n: int,
    keys: Sequence[int],
    vals: Sequence[ValueT],
    bitlen: int,
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
)
```

指定されたキーと値で RangeSortRangeProd を初期化します。

**構築時間** — O((n + 1) * (bitlen + 1))

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 列の長さ。 |
| `keys` | `Sequence[int]` | ちょうど n 個の異なるキー。各キーは [0, 2^bitlen) の範囲内。 |
| `vals` | `Sequence[ValueT]` | キーごとに 1 つずつ、ちょうど n 個の値。 |
| `bitlen` | `int` | キーの最大ビット長。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | ValueT 型の値に対する結合的二項演算。 |
| `e` | `ValueT` | 演算の単位元。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n または bitlen が負、長さが n と異なる、キーが許容範囲外、またはキーが重複している場合。 |

**使用例**

```python
from cplib.datastructure import RangeSortRangeProd

# Create a range sort range product structure
keys = [3, 1, 4, 2]
vals = [10, 20, 30, 40]
rsrp = RangeSortRangeProd(4, keys, vals, 10, lambda x, y: x + y, 0)
rsrp.prod(1, 3)  # Sum of values at positions 1-2  => 50
rsrp.sort(0, 4)  # Sort entire range by keys
rsrp.get(0)  # Now smallest key (1) is at position 0  => (1, 20)
rsrp.prod(0, 2)  # Sum of first 2 values after sorting  => 60
```

**注意点**

set 操作のたびにキーは全体で相異なる必要があります。計算量は O(1) のモノイド演算と固定サイズの値を前提とします。ソート時もキーと値の対応を保ちます。区間積はソート履歴にかかわらず、現在の指定範囲の値から計算します。

**空間計算量**

確保済みのトライのノードスロット数を P として O(n + P)。各 set や空でない区間へのクエリで、O(bitlen) 個のノードを確保することがあります。併合や置換で不要になったノードは再利用します。分割で削除された経路が確保されたまま残る場合があるため、現在のキー数だけからは P の上限を求められません。

### `RangeSortRangeProd` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set`](#rangesortrangeprodset) | 位置 i にキーと値を設定します。 | O(bitlen + log(n + 1) + v)。v はキー置換時に解放される古いトライノード数です。各解放ノードは過去の割り当てに対応付けて償却できます。値のみの更新なら v=0。 |
| [`get`](#rangesortrangeprodget) | 位置 i のキーと値を取得します。 | O(bitlen + log(n + 1)) |
| [`sort`](#rangesortrangeprodsort) | 範囲 [l, r) をキーでソートします。 | O(bitlen + (k + 1) * log(n + 1) + v)。k は併合するブロック数、v は走査した重なり合うトライのノード数です。ブロックの併合やノードの解放にかかるコストは、それらを作成した操作に割り当てて償却できます。q 回の更新・クエリ全体では O((n + q) * (bitlen + log(n + 1))) です。 |
| [`prod`](#rangesortrangeprodprod) | 範囲 [l, r) 内の値の積を求めます。 | O(bitlen + log(n + 1))。区間が空なら O(1)。 |
| [`all_prod`](#rangesortrangeprodall_prod) | この数列のすべての値の積を計算します。 | O(1) |

### `RangeSortRangeProd.set`

[RangeSortRangeProd のメソッド](#rangesortrangeprod-メソッド) · [ソース](../binarytrie.py#L1499)

```python
set(i: int, key: int, val: ValueT) -> None
```

位置 i にキーと値を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 更新する位置（[0, n) の範囲内で指定してください） |
| `key` | `int` | 新しいキー（[0, 2^bitlen) の範囲内で、他の位置では未使用のもの） |
| `val` | `ValueT` | 新しい値 |

**使用例**

```python
from cplib.datastructure import RangeSortRangeProd

rsrp = RangeSortRangeProd(3, [1, 2, 3], [10, 20, 30], 10, lambda x, y: x + y, 0)
rsrp.set(1, 5, 50)  # Set position 1 to key=5, value=50
rsrp.get(1)  # => (5, 50)
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= i < n`` が偽の場合。 |
| `ValueError` | key が範囲外、または別の位置ですでに使われている場合。構造を変更する前に検査します。 |

**時間計算量**

O(bitlen + log(n + 1) + v)。v はキー置換時に解放される古いトライノード数です。各解放ノードは過去の割り当てに対応付けて償却できます。値のみの更新なら v=0。

**注意点**

現在のキーは値だけの更新に再利用できます。置き換えたキーは後の set 操作で再利用できます。

**戻り値** — なし。

### `RangeSortRangeProd.get`

[RangeSortRangeProd のメソッド](#rangesortrangeprod-メソッド) · [ソース](../binarytrie.py#L1567)

```python
get(i: int) -> tuple[int, ValueT]
```

位置 i のキーと値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | クエリ位置（[0, n) の範囲内）。 |

**戻り値** — tuple[int, ValueT]: 添字 i の (key, value)。

**使用例**

```python
from cplib.datastructure import RangeSortRangeProd

rsrp = RangeSortRangeProd(3, [1, 2, 3], [10, 20, 30], 10, lambda x, y: x + y, 0)
rsrp.get(1)  # => (2, 20)
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= i < n`` が偽の場合。 |

**時間計算量** — O(bitlen + log(n + 1))

### `RangeSortRangeProd.sort`

[RangeSortRangeProd のメソッド](#rangesortrangeprod-メソッド) · [ソース](../binarytrie.py#L1595)

```python
sort(l: int, r: int, reverse: bool = False) -> None
```

範囲 [l, r) をキーでソートします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |
| `reverse` | `bool` | True の場合は降順、そうでなければ昇順にソートします。 |

**使用例**

```python
from cplib.datastructure import RangeSortRangeProd

rsrp = RangeSortRangeProd(4, [3, 1, 4, 2], [30, 10, 40, 20], 10, lambda x, y: x + y, 0)
rsrp.sort(0, 4)  # Sort entire array by keys
[rsrp.get(i)[0] for i in range(4)]  # Keys are now sorted  => [1, 2, 3, 4]
rsrp.sort(0, 4, reverse=True)  # Sort in descending order
[rsrp.get(i)[0] for i in range(4)]  # => [4, 3, 2, 1]
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` が偽である場合。 |

**時間計算量**

O(bitlen + (k + 1) * log(n + 1) + v)。k は併合するブロック数、v は走査した重なり合うトライのノード数です。ブロックの併合やノードの解放にかかるコストは、それらを作成した操作に割り当てて償却できます。q 回の更新・クエリ全体では O((n + q) * (bitlen + log(n + 1))) です。

**戻り値** — なし。

### `RangeSortRangeProd.prod`

[RangeSortRangeProd のメソッド](#rangesortrangeprod-メソッド) · [ソース](../binarytrie.py#L1644)

```python
prod(l: int, r: int) -> ValueT
```

範囲 [l, r) 内の値の積を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |

**戻り値** — ValueT: 指定された範囲内の値の積

**使用例**

```python
from cplib.datastructure import RangeSortRangeProd

rsrp = RangeSortRangeProd(4, [3, 1, 4, 2], [30, 10, 40, 20], 10, lambda x, y: x + y, 0)
rsrp.prod(1, 3)  # Sum of values at positions 1-2  => 50
rsrp.sort(0, 4)  # Sort by keys
rsrp.prod(0, 2)  # Sum of first 2 values after sorting  => 30
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` が偽である場合。 |

**時間計算量** — O(bitlen + log(n + 1))。区間が空なら O(1)。

### `RangeSortRangeProd.all_prod`

[RangeSortRangeProd のメソッド](#rangesortrangeprod-メソッド) · [ソース](../binarytrie.py#L1678)

```python
all_prod() -> ValueT
```

この数列のすべての値の積を計算します。

**戻り値** — ValueT: すべての値の積。

**使用例**

```python
from cplib.datastructure import RangeSortRangeProd

rsrp = RangeSortRangeProd(4, [3, 1, 4, 2], [30, 10, 40, 20], 10, lambda x, y: x + y, 0)
rsrp.all_prod()  # Sum of all values  => 100
```

**時間計算量** — O(1)
