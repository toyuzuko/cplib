<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.string.trie

[English](trie.md)

[パッケージガイド](../README.ja.md) · [ソース](../trie.py)

[`Trie`](#trie)

## `Trie`

[メソッド](#trie-メソッド) · [ソース](../trie.py#L7) · [AOJ · ALDS1_4_C](../../../test/aoj/ALDS1_4_C.test.py)

小文字の ASCII 文字列用トライ構造。

接頭辞クエリや木 DP に使えるように、トライの辺と各ノードの情報を明示的に保持します。挿入や検索に使う文字列には ``'a'`` から ``'z'`` までの英小文字だけを指定できます。

``L`` を挿入された単語の総文字数、``V`` をトライのノードの数、``A`` をアルファベットのサイズとします。

```python
Trie()
```

空のトライを初期化します。

**構築時間** — ``O(A)``.

**構築時の空間計算量** — ``O(A)``.

**空間計算量** — ``O(V * A)``.

**使用例**

```python
from cplib.string import Trie

trie = Trie()
_ = trie.insert('abc', 2)
trie.prefix_count('ab')  # => 2
```

### `Trie` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`new_node`](#trienew_node) | 親ノードの情報を保持するトライのノードを確保します。 | ``O(A)``. |
| [`insert`](#trieinsert) | トライに単語を挿入します。 | ``O(len(word))``. |
| [`erase`](#trieerase) | 同じ文字列を count 個だけ削除します。確保済みのノードと ID は保持します。 | O(len(word) + 1) |
| [`lcp_sum`](#trielcp_sum) | 登録済みの各単語との最長共通接頭辞の長さを、重複も含めて合計します。 | O(len(word) + 1) |
| [`node`](#trienode) | 単語または接頭辞によって到達したノードを返します。 | ``O(len(word))``. |
| [`count`](#triecount) | 指定した単語の登録数を返します。 | ``O(len(word))``. |
| [`contains`](#triecontains) | 指定した単語が登録されているかどうかを返します。 | ``O(len(word))``. |
| [`starts_with`](#triestarts_with) | 指定した接頭辞で始まる単語が登録されているかどうかを返します。 | ``O(len(prefix))``. |
| [`prefix_count`](#trieprefix_count) | 指定した接頭辞で始まる単語の登録数を返します。 | ``O(len(prefix))``. |
| [`children`](#triechildren) | 指定したノードの子を順に返します。 | ``O(A)``. |
| [`dfs_order`](#triedfs_order) | 深さ優先探索の行きがけ順でノードを返します。 | ``O(V * A)``. |
| [`postorder`](#triepostorder) | 帰りがけ順でノードを返します。 | ``O(V * A)``. |
| [`restore`](#trierestore) | ノードによって表される文字列を復元します。 | ``O(depth(node))``. |
| [`rank`](#trierank) | 指定した単語より辞書順で小さい単語を重複も含めて数えます。指定した単語は未登録でも構いません。 | O(26 * len(word) + 1) |
| [`kth`](#triekth) | 登録された単語を重複も含めて辞書順に並べ、指定した順位（0 始まり）の単語を返します。順位が範囲外の場合は `IndexError` が発生します。 | O(26 * 出力長 + 1) |
| [`lower_bound`](#trielower_bound) | word 以上の登録済みの単語のうち辞書順で最小のものを返します。存在しなければ None を返します。 | O(26 * (入力長 + 出力長) + 1) |
| [`prefix_lengths`](#trieprefix_lengths) | 単語の接頭辞のうち登録済みのものの長さを、重複なく短い順に列挙します。 | O(len(word) + 1) |
| [`__len__`](#trie__len__) | トライのノード数を返します。 | ``O(1)``. |

### `Trie.new_node`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L78)

```python
new_node(parent: int, char_id: int) -> int
```

親ノードの情報を保持するトライのノードを確保します。

この操作では、親から子への辺を張ったり、単語の登録数を増やしたりしません。通常の単語の登録には `insert` を使ってください。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `parent` | `int` | 親ノードの添字。 |
| `char_id` | `int` | 親からの辺のラベルを表す ``[0, A)`` の整数。 |

**戻り値** — 新しいノードの添字。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 親ノードまたは char_id が有効な範囲外にある場合。 |

**時間計算量** — ``O(A)``.

**使用例**

```python
from cplib.string import Trie

trie = Trie()
v = trie.new_node(0, 1)
trie.restore(v)  # => 'b'
```

### `Trie.insert`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L113)

```python
insert(word: str, count: int = 1) -> int
```

トライに単語を挿入します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `word` | `str` | 挿入する単語。 |
| `count` | `int` | 追加する個数（非負整数）。0 を指定すると、単語を登録せずに経路だけを作ります。 |

**戻り値** — ``word`` の終端ノード。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | count が負、または word が小文字 ASCII 文字列でない場合。 |

**時間計算量** — ``O(len(word))``.

**使用例**

```python
from cplib.string import Trie

trie = Trie()
v = trie.insert('abc', 0)
trie.restore(v), trie.count('abc')  # => ('abc', 0)
```

### `Trie.erase`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L152)

```python
erase(word: str, count: int = 1) -> bool
```

同じ文字列を count 個だけ削除します。確保済みのノードと ID は保持します。

削除する個数が登録数を超える場合は、何も変更せずに `False` を返します。負の個数を指定すると `ValueError` が発生します。0 個の削除は常に成功します。

**時間計算量** — O(len(word) + 1)

**使用例**

```python
from cplib.string import Trie

trie = Trie()
v = trie.insert('abc', 2)
trie.erase('abc', 3), trie.erase('abc', 2)  # => (False, True)
trie.node('abc') == v and not trie.starts_with('a')  # => True
```

### `Trie.lcp_sum`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L182)

```python
lcp_sum(word: str) -> int
```

登録済みの各単語との最長共通接頭辞の長さを、重複も含めて合計します。

空でない各接頭辞について、その部分木の登録数を加算します。

**時間計算量** — O(len(word) + 1)

**使用例**

```python
from cplib.string import Trie

trie = Trie()
_ = trie.insert('abc', 2)
_ = trie.insert('a')
trie.lcp_sum('abd')  # => 5
```

### `Trie.node`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L206)

```python
node(word: str) -> int
```

単語または接頭辞によって到達したノードを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `word` | `str` | 根からたどる文字列。 |

**戻り値** — ノードの添字。経路が存在しない場合は ``-1``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | word が英小文字のみからなる文字列でない場合。 |

**時間計算量** — ``O(len(word))``.

**使用例**

```python
from cplib.string import Trie

trie = Trie()
v = trie.insert('ab')
trie.node('ab') == v  # => True
```

### `Trie.count`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L235)

```python
count(word: str) -> int
```

指定した単語の登録数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `word` | `str` | カウントする単語。 |

**戻り値** — ``word`` の登録数。

**時間計算量** — ``O(len(word))``.

**使用例**

```python
from cplib.string import Trie

trie = Trie()
_ = trie.insert('a', 3)
trie.count('a')  # => 3
```

### `Trie.contains`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L256)

```python
contains(word: str) -> bool
```

指定した単語が登録されているかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `word` | `str` | チェックする単語。 |

**戻り値** — ``word`` の登録数が正なら True。

**時間計算量** — ``O(len(word))``.

**使用例**

```python
from cplib.string import Trie

trie = Trie()
_ = trie.insert('abc')
trie.contains('ab')  # => False
```

### `Trie.starts_with`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L276)

```python
starts_with(prefix: str) -> bool
```

指定した接頭辞で始まる単語が登録されているかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `prefix` | `str` | チェックする接頭辞。 |

**戻り値** — 指定した接頭辞に対応する経路が存在し、それに続く部分木に終端ノードがあれば True。

**時間計算量** — ``O(len(prefix))``.

**使用例**

```python
from cplib.string import Trie

trie = Trie()
_ = trie.insert('abc')
trie.starts_with('ab')  # => True
```

### `Trie.prefix_count`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L297)

```python
prefix_count(prefix: str) -> int
```

指定した接頭辞で始まる単語の登録数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `prefix` | `str` | 登録数を数える対象の接頭辞。 |

**戻り値** — ``prefix`` で始まる登録済みの単語の個数。重複登録も数えます。

**時間計算量** — ``O(len(prefix))``.

**使用例**

```python
from cplib.string import Trie

trie = Trie()
_ = [trie.insert(w) for w in ('abc', 'ab', 'b')]
trie.prefix_count('ab')  # => 2
```

### `Trie.children`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L318)

```python
children(node: int) -> Iterator[tuple[int, int]]
```

指定したノードの子を順に返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `node` | `int` | 遷移元のノード。 |

**生成する値** — ペア ``(char_id, child_node)``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ノードが割り当てられたノード範囲外にある場合。 |

**時間計算量** — ``O(A)``.

**使用例**

```python
from cplib.string import Trie

trie = Trie()
_ = trie.insert('b')
list(trie.children(0))  # => [(1, 1)]
```

### `Trie.dfs_order`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L345)

```python
dfs_order() -> list[int]
```

深さ優先探索の行きがけ順でノードを返します。

**戻り値** — ノードの添字のリスト。

**時間計算量** — ``O(V * A)``.

**空間計算量** — ``O(V)``.

**使用例**

```python
from cplib.string import Trie

trie = Trie()
_ = trie.insert('ab')
trie.dfs_order()  # => [0, 1, 2]
```

### `Trie.postorder`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L372)

```python
postorder() -> list[int]
```

帰りがけ順でノードを返します。

**戻り値** — 子ノードが親ノードより先に現れる順に並べたノード添字のリスト。

**時間計算量** — ``O(V * A)``.

**空間計算量** — ``O(V)``.

**使用例**

```python
from cplib.string import Trie

trie = Trie()
_ = trie.insert('ab')
trie.postorder()  # => [2, 1, 0]
```

### `Trie.restore`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L392)

```python
restore(node: int) -> str
```

ノードによって表される文字列を復元します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `node` | `int` | トライのノードの添字。 |

**戻り値** — 根から ``node`` までのパスが表す文字列。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ノードが割り当てられたノード範囲外にある場合。 |

**時間計算量** — ``O(depth(node))``.

**使用例**

```python
from cplib.string import Trie

trie = Trie()
trie.restore(trie.insert('abc'))  # => 'abc'
```

### `Trie.rank`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L420)

```python
rank(word: str) -> int
```

指定した単語より辞書順で小さい単語を重複も含めて数えます。指定した単語は未登録でも構いません。

**時間計算量** — O(26 * len(word) + 1)

**使用例**

```python
from cplib.string import Trie

t = Trie()
_ = [t.insert(w) for w in ('a', 'a', 'abc', 'b')]
t.rank('ab'), t.rank('b')  # => (2, 3)
```

### `Trie.kth`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L445)

```python
kth(k: int) -> str
```

登録された単語を重複も含めて辞書順に並べ、指定した順位（0 始まり）の単語を返します。順位が範囲外の場合は `IndexError` が発生します。

**時間計算量** — O(26 * 出力長 + 1)

**使用例**

```python
from cplib.string import Trie

t = Trie()
_ = [t.insert(w) for w in ('ab', '', 'a', 'a')]
[t.kth(i) for i in range(4)]  # => ['', 'a', 'a', 'ab']
```

### `Trie.lower_bound`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L471)

```python
lower_bound(word: str) -> str | None
```

word 以上の登録済みの単語のうち辞書順で最小のものを返します。存在しなければ None を返します。

**時間計算量** — O(26 * (入力長 + 出力長) + 1)

**使用例**

```python
from cplib.string import Trie

t = Trie()
_ = t.insert('abc')
t.lower_bound('ab')  # => 'abc'
```

### `Trie.prefix_lengths`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L486)

```python
prefix_lengths(word: str) -> list[int]
```

単語の接頭辞のうち登録済みのものの長さを、重複なく短い順に列挙します。

**時間計算量** — O(len(word) + 1)

**使用例**

```python
from cplib.string import Trie

t = Trie()
_ = [t.insert(w) for w in ('', 'ab', 'abc', 'abc')]
t.prefix_lengths('abcd')  # => [0, 2, 3]
```

### `Trie.__len__`

[Trie のメソッド](#trie-メソッド) · [ソース](../trie.py#L67)

```python
__len__() -> int
```

トライのノード数を返します。

**戻り値** — ノード数。

**時間計算量** — ``O(1)``.
