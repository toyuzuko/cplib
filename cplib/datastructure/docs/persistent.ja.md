<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.persistent

[English](persistent.md)

[パッケージガイド](../README.ja.md) · [ソース](../persistent.py)

[`PartiallyPersistentArray`](#partiallypersistentarray) · [`FullyPersistentArray`](#fullypersistentarray) · [`FullyPersistentDSU`](#fullypersistentdsu) · [`FullyPersistentSegmentTree`](#fullypersistentsegmenttree) · [`FullyPersistentLazySegmentTree`](#fullypersistentlazysegmenttree)

## `PartiallyPersistentArray`

[メソッド](#partiallypersistentarray-メソッド) · [ソース](../persistent.py#L11)

効率的なバージョン管理に対応した部分永続配列。

配列の過去バージョンを保持し、以前の状態をクエリできるデータ構造です。更新で新しいバージョンが作られますが、変更できるのは最新バージョンだけです（部分永続性）。

```python
PartiallyPersistentArray(n: int, auto_update: bool = True, init_val: T | None = None)
```

PartiallyPersistentArray を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 配列のサイズ。 |
| `auto_update` | `bool` | タイムスタンプを自動的に更新するかどうか。既定値は True です。 |
| `init_val` | `T \| None` | 全要素の初期値。指定すると `build` を呼び出します。既定値は None。 |

**構築時間** — O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**注意点**

init_val=None を指定すると配列は構築されません。None を値として保存するには、明示的に build メソッドを呼び出し、None を含む列を渡す必要があります。

**時間計算量**

- `set` は償却 `O(1)`。
- `get` は `O(log k)`。k は位置 `i` の更新回数です。
- `update` は `O(1)`。
- `build` は `O(n)`。

**使用例**

```python
from cplib.datastructure import PartiallyPersistentArray

arr = PartiallyPersistentArray(5)
arr.build([1, 2, 3, 4, 5])
arr.set(2, 10)  # Write version 0, then advance the active timestamp to 1.  => 1
arr.get(2, 0)   # Get position 2 at version 0  => 10
arr.set(2, 20)  # Write version 1, then advance to 2.  => 2
arr.get(2, 1)   # Get position 2 at version 1  => 20
arr.get(2, 0)   # Still can access version 0  => 10
```

**注意点**

バージョン -1 は初期状態です。build の直後は last=0 が書き込み先のタイムスタンプです。auto_update=True なら、set は現在のタイムスタンプに書き込んで次のタイムスタンプを返します。確定したばかりの状態は、その 1 つ前のタイムスタンプで取得できます。

**空間計算量** — n を入力サイズ、q を記録された点更新数として O(n + q)。

**値の所有権** — 保存された値はディープコピーされません。バージョン間で共有される値を変更しないでください。

### `PartiallyPersistentArray` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#partiallypersistentarraybuild) | 指定された列から部分永続配列を構築します。 | O(n) |
| [`set`](#partiallypersistentarrayset) | 指定された添字位置に値を設定します。 | 償却 O(1) 時間。 |
| [`get`](#partiallypersistentarrayget) | 指定された配列バージョンから、指定された添字位置の値を取得します。 | 添字 i への記録済み更新数を k として O(log(k + 1))。 |
| [`update`](#partiallypersistentarrayupdate) | 配列のバージョン（タイムスタンプ）を更新します。 | O(1) |

### `PartiallyPersistentArray.build`

[PartiallyPersistentArray のメソッド](#partiallypersistentarray-メソッド) · [ソース](../persistent.py#L87)

```python
build(arr: Sequence[T]) -> None
```

指定された列から部分永続配列を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[T]` | 配列を構築する初期列。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 配列がすでに構築済みの場合、または指定された列が指定サイズと一致しない場合。 |

**時間計算量** — O(n)

**戻り値** — なし。

### `PartiallyPersistentArray.set`

[PartiallyPersistentArray のメソッド](#partiallypersistentarray-メソッド) · [ソース](../persistent.py#L109)

```python
set(i: int, x: T) -> int
```

指定された添字位置に値を設定します。

`auto_update` が True なら配列の新しいバージョンを作成します。False ならタイムスタンプは変わりません。同じタイムスタンプの同じ位置への再書き込みは、保留中の値を置き換えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 値を設定する添字位置。 |
| `x` | `T` | 設定する値。 |

**戻り値**

int: 呼び出し後のアクティブなタイムスタンプ。auto_update=True なら、返されたタイムスタンプより 1 つ前に更新が記録されます。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 未構築の場合、または i が [0, n) の範囲外の場合。 |

**時間計算量** — 償却 O(1) 時間。

### `PartiallyPersistentArray.get`

[PartiallyPersistentArray のメソッド](#partiallypersistentarray-メソッド) · [ソース](../persistent.py#L141)

```python
get(i: int, t: int) -> T
```

指定された配列バージョンから、指定された添字位置の値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 値を取得する添字。 |
| `t` | `int` | 値を取得する配列のバージョン（タイムスタンプ）。 |

**戻り値** — T: 指定されたバージョンから指定された添字位置の値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 配列が未構築、i が [0, n) の範囲外、または t が [-1, last] の範囲外の場合。 |

**時間計算量** — 添字 i への記録済み更新数を k として O(log(k + 1))。

### `PartiallyPersistentArray.update`

[PartiallyPersistentArray のメソッド](#partiallypersistentarray-メソッド) · [ソース](../persistent.py#L169)

```python
update() -> int
```

配列のバージョン（タイムスタンプ）を更新します。

**戻り値** — int: 更新後のバージョン（タイムスタンプ）。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 配列が構築されていない場合。 |

**時間計算量** — O(1)

## `FullyPersistentArray`

[メソッド](#fullypersistentarray-メソッド) · [ソース](../persistent.py#L187)

任意のバージョンを更新できる完全永続配列。

過去の任意のバージョンに対するクエリと更新に対応し、バージョン木を分岐させる永続データ構造。効率化にパスコピーを使います。

```python
FullyPersistentArray(
    n: int,
    child_num: int = 64,
    auto_update: bool = True,
    init_val: T | None = None,
)
```

FullyPersistentArray を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 配列のサイズ。 |
| `child_num` | `int` | 内部の木でノードが持つ子の最大数。既定値は 64。 |
| `auto_update` | `bool` | タイムスタンプを自動的に更新するかどうか。既定値は True です。 |
| `init_val` | `T \| None` | 全要素の初期値。指定すると `build` を呼び出します。既定値は None。 |

**構築時間**

init_val なしでは O(1 + log_B(n + 1))（B=child_num）。初期化ありでは O(P)、P=B**ceil(log_B(max(1, n)))。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |
| `ValueError` | child_num が 2 未満の場合。 |

**注意点**

init_val=None を指定すると配列は構築されません。None を値として保存するには、明示的に build メソッドを呼び出し、None を含む列を渡す必要があります。

**時間計算量**

- `set` は `O(log n)`。
- `get` は `O(log n)`。
- `update` は `O(1)`。
- `build` は `O(n)`。

**使用例**

```python
from cplib.datastructure import FullyPersistentArray

arr = FullyPersistentArray(5)
arr.build([1, 2, 3, 4, 5])
arr.set(2, 10, -1)  # Write version 0, then return the next active timestamp.  => 1
arr.set(3, 15, -1)  # Write version 1, branching from the initial state.  => 2
arr.get(2, 0)      # Version 0 has modified position 2  => 10
arr.get(3, 0)      # But position 3 unchanged in version 0  => 4
arr.get(3, 1)      # Version 1 has modified position 3  => 15
```

**注意点**

任意のバージョンから分岐して更新できます。バージョン -1 は初期状態です。更新の書き込み先は作業中のバージョン last です。自動で時刻を進める場合は、次の作業用タイムスタンプを返します。

**空間計算量**

O(P + q * B * (1 + log_B(n + 1)) + v)。B=child_num、P=B**ceil(log_B(max(1, n)))、q は一点更新数、v はタイムスタンプ更新数です。B を固定すると O(n + q * (1 + log(n + 1)) + v + 1)。

**値の所有権** — 保存された値はディープコピーされません。バージョン間で共有される値を変更しないでください。

**バージョンの規約**

バージョン -1 は初期状態で、last は書き換え可能な作業用バージョンです。更新は明示的に指定したバージョンを基に last を置き換えます。update は last の内容を確定し、同じ内容を持つ次の作業用バージョンを作ります。自動で時刻を進める場合は次の作業用タイムスタンプを返します。参照や更新の基準には -1 から last までを指定できます。

### `FullyPersistentArray` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#fullypersistentarraybuild) | 指定された列から完全永続配列を構築します。 | P = child_num**ceil(log_{child_num}(max(1, n))) として O(P)。 |
| [`get`](#fullypersistentarrayget) | 指定された配列バージョンから、指定された添字位置の値を取得します。 | O(1 + log_{child_num}(n + 1)) |
| [`set`](#fullypersistentarrayset) | 指定されたバージョンの指定された添字位置に値を設定します。 | 子配列のコピーに O(child_num * log_{child_num}(n + 1))。 |
| [`update`](#fullypersistentarrayupdate) | 配列のバージョン（タイムスタンプ）を更新します。 | 償却 O(1) 時間 |

### `FullyPersistentArray.build`

[FullyPersistentArray のメソッド](#fullypersistentarray-メソッド) · [ソース](../persistent.py#L287)

```python
build(arr: Sequence[T]) -> None
```

指定された列から完全永続配列を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[T]` | 配列を構築する初期列。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 配列がすでに構築済みの場合、または指定された列が指定サイズと一致しない場合。 |

**時間計算量** — P = child_num**ceil(log_{child_num}(max(1, n))) として O(P)。

**戻り値** — なし。

### `FullyPersistentArray.get`

[FullyPersistentArray のメソッド](#fullypersistentarray-メソッド) · [ソース](../persistent.py#L316)

```python
get(i: int, t: int) -> T
```

指定された配列バージョンから、指定された添字位置の値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 値を取得する添字。 |
| `t` | `int` | 値を取得する配列のバージョン（タイムスタンプ）。 |

**戻り値** — T: 指定されたバージョンから指定された添字位置の値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 配列が未構築、または添字・時刻が範囲外の場合。 |

**時間計算量** — O(1 + log_{child_num}(n + 1))

### `FullyPersistentArray.set`

[FullyPersistentArray のメソッド](#fullypersistentarray-メソッド) · [ソース](../persistent.py#L348)

```python
set(i: int, x: T, t: int) -> int
```

指定されたバージョンの指定された添字位置に値を設定します。

`auto_update` が True の場合、配列の新しいバージョンが作成されます。それ以外の場合、アクティブなタイムスタンプは変更されません。各呼び出し時に、アクティブなブランチがバージョン t の修正済みコピーに置き換えられます。`t=last` を指定すると、アクティブなブランチに複数の編集内容を累積的に追加できます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 値を設定する添字位置。 |
| `x` | `T` | 設定する値。 |
| `t` | `int` | 値を設定するバージョン（タイムスタンプ）。 |

**戻り値**

int: 呼び出し後のアクティブなタイムスタンプ。auto_update=True なら、新たに凍結された版は返されたタイムスタンプより 1 つ前です。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 配列が未構築、または添字・時刻が範囲外の場合。 |

**時間計算量** — 子配列のコピーに O(child_num * log_{child_num}(n + 1))。

### `FullyPersistentArray.update`

[FullyPersistentArray のメソッド](#fullypersistentarray-メソッド) · [ソース](../persistent.py#L398)

```python
update() -> int
```

配列のバージョン（タイムスタンプ）を更新します。

**戻り値** — int: 更新後のバージョン（タイムスタンプ）。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 配列が構築されていない場合。 |

**時間計算量** — 償却 O(1) 時間

## `FullyPersistentDSU`

[メソッド](#fullypersistentdsu-メソッド) · [ソース](../persistent.py#L416) · [Library Checker · persistent_unionfind](../../../test/library_checker/persistent_unionfind.test.py)

完全永続素集合データ構造（Union-Find）。

併合可能な素集合を管理し、任意の過去バージョンへのクエリと更新に対応します。効率化のためサイズによる併合を使います。

```python
FullyPersistentDSU(n: int, auto_update: bool = True)
```

完全永続 DSU を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 要素数。 |
| `auto_update` | `bool` | True の場合、各 merge 後に DSU の新バージョンを自動作成します。既定値は True。 |

**構築時間** — O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**時間計算量**

- `leader` は `O(log^2 n)`。
- `merge` は `O(log^2 n)`。
- `update` は `O(1)`。

**使用例**

```python
from cplib.datastructure import FullyPersistentDSU

dsu = FullyPersistentDSU(5)
dsu.merge(0, 1, -1)  # Merge 0 and 1 at version -1  => (True, 1)
dsu.merge(2, 3, 0)   # Merge 2 and 3 at version 0  => (True, 2)
dsu.leader(1, 0)     # Find leader of 1 at version 0  => 0
dsu.leader(2, 0)     # 2 not merged yet at version 0
dsu.leader(2, 1)     # 2 is merged at version 1
dsu.merge(0, 2, 1)   # Connect components  => (True, 3)
```

**注意点**

自動進行が有効な場合は (success, next_timestamp) を返します。新たに凍結されたバージョンは next_timestamp - 1 です。指定バージョンですでに同じ集合なら success は False。

**空間計算量**

O(n + q * (1 + log(n + 1)) + v + 1)。q は併合試行数、v は明示的な更新呼び出しを含むタイムスタンプ更新数です。

**値の所有権** — 保存された値はディープコピーされません。バージョン間で共有される値を変更しないでください。

**バージョンの規約**

バージョン -1 は初期状態で、last は書き換え可能な作業用バージョンです。更新は明示的に指定したバージョンを基に last を置き換えます。update は last の内容を確定し、同じ内容を持つ次の作業用バージョンを作ります。自動で時刻を進める場合は次の作業用タイムスタンプを返します。参照や更新の基準には -1 から last までを指定できます。

### `FullyPersistentDSU` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`leader`](#fullypersistentdsuleader) | バージョン t における要素 x の代表元を求めます。 | O(log^2 n) |
| [`merge`](#fullypersistentdsumerge) | 要素 x と y が属する集合を併合します。 | O(log^2 n) |
| [`update`](#fullypersistentdsuupdate) | DSU の新しいバージョンを作成します。 | 償却 O(1) 時間 |

### `FullyPersistentDSU.leader`

[FullyPersistentDSU のメソッド](#fullypersistentdsu-メソッド) · [ソース](../persistent.py#L490)

```python
leader(x: int, t: int) -> int
```

バージョン t における要素 x の代表元を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 根を求める対象の要素。 |
| `t` | `int` | チェックするバージョン。 |

**戻り値** — int: バージョン t における要素 x の代表元。

**時間計算量** — O(log^2 n)

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 要素またはタイムスタンプが有効範囲外の場合。 |

### `FullyPersistentDSU.merge`

[FullyPersistentDSU のメソッド](#fullypersistentdsu-メソッド) · [ソース](../persistent.py#L512)

```python
merge(x: int, y: int, t: int) -> tuple[bool, int]
```

要素 x と y が属する集合を併合します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 1 つの要素。 |
| `y` | `int` | 別の要素。 |
| `t` | `int` | 併合するバージョン。 |

**戻り値**

tuple[bool, int]: 次の値を含むタプル：
                  - 併合に成功した場合（x と y が別集合だった場合）は True、そうでなければ False。
                  - 呼び出し後の作業用タイムスタンプ。auto_update=True の場合は success が False でも、併合結果をこの 1 つ前のタイムスタンプに保存します。

**時間計算量** — O(log^2 n)

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 要素またはタイムスタンプが有効範囲外の場合。 |

**注意点**

要素がすでに連結済みでも、作業ブランチは直前の作業ブランチではなく t を基準にします。

### `FullyPersistentDSU.update`

[FullyPersistentDSU のメソッド](#fullypersistentdsu-メソッド) · [ソース](../persistent.py#L556)

```python
update() -> int
```

DSU の新しいバージョンを作成します。

**戻り値** — int: 新しいバージョン番号。

**時間計算量** — 償却 O(1) 時間

## `FullyPersistentSegmentTree`

[メソッド](#fullypersistentsegmenttree-メソッド) · [ソース](../persistent.py#L569)

遅延伝播なしの完全永続セグメント木。

任意の過去バージョンへの一点更新と区間クエリをサポートする永続データ構造。区間更新が不要なら遅延伝播版より簡潔で高速です。

```python
FullyPersistentSegmentTree(
    n: int,
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
    auto_update: bool = True,
)
```

空の完全永続セグメント木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 要素数。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 区間積を求める結合的演算。 |
| `e` | `ValueT` | ``op`` の単位元。 |
| `auto_update` | `bool` | True の場合、更新後にタイムスタンプを自動で進めます。 |

**構築時間** — O(1)。build は木を確保します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**時間計算量**

- `build` は `O(n)`。
- `set` は `O(log n)`。
- `get` は `O(log n)`。
- `prod` は `O(log n)`。
- `update` は `O(1)`。

**使用例**

```python
from cplib.datastructure import FullyPersistentSegmentTree

# Range sum example
seg = FullyPersistentSegmentTree(5, lambda x, y: x + y, 0)
seg.build([1, 2, 3, 4, 5])
seg.prod(1, 4, -1)    # Sum of [2,3,4] at initial version  => 9
seg.set(2, 10, -1)    # Write version 0 and advance to timestamp 1.  => 1
seg.prod(1, 4, 0)     # Sum after update  => 16
seg.get(2, -1)        # Original value  => 3
seg.get(2, 0)         # Updated value  => 10
```

**注意点**

バージョン -1 は build() 直後の初期状態です。更新は作業用バージョン last に書き込みます。auto_update=True の場合、戻り値は確定したバージョン番号より 1 大きくなります。このクラスは一点更新に対応します。区間更新には FullyPersistentLazySegmentTree を使ってください。

**空間計算量**

O(n + q * (1 + log(n + 1)) + v + 1)。q は一点更新数、v は明示的な更新呼び出しを含むタイムスタンプ更新数です。

**値の所有権** — 保存された値はディープコピーされません。バージョン間で共有される値を変更しないでください。

**バージョンの規約**

バージョン -1 は初期状態で、last は書き換え可能な作業用バージョンです。更新は明示的に指定したバージョンを基に last を置き換えます。update は last の内容を確定し、同じ内容を持つ次の作業用バージョンを作ります。自動で時刻を進める場合は次の作業用タイムスタンプを返します。参照や更新の基準には -1 から last までを指定できます。

**コールバックの要件**

op は単位元 e を持つ結合演算である必要があり、可換である必要はありません。op は引数を変更してはいけません。計算量はコールバック O(1)、値サイズ一定を前提とします。

### `FullyPersistentSegmentTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#fullypersistentsegmenttreebuild) | 列から完全永続セグメント木を構築します。 | O(n) |
| [`set`](#fullypersistentsegmenttreeset) | 時刻 t に位置 p の値を x に設定します。 | O(log n) |
| [`get`](#fullypersistentsegmenttreeget) | 時刻 t における位置 p の値を返します。 | O(log n) |
| [`prod`](#fullypersistentsegmenttreeprod) | 時刻 t における範囲 [l, r) の積を返します。 | O(log n) |
| [`update`](#fullypersistentsegmenttreeupdate) | 木のバージョン（タイムスタンプ）を更新します。 | 償却 O(1) 時間 |

### `FullyPersistentSegmentTree.build`

[FullyPersistentSegmentTree のメソッド](#fullypersistentsegmenttree-メソッド) · [ソース](../persistent.py#L678)

```python
build(arr: Sequence[ValueT]) -> None
```

列から完全永続セグメント木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[ValueT]` | 木を構築する初期列。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 構築済みの場合、または len(arr) が n と異なる場合。 |

**時間計算量** — O(n)

**戻り値** — なし。

### `FullyPersistentSegmentTree.set`

[FullyPersistentSegmentTree のメソッド](#fullypersistentsegmenttree-メソッド) · [ソース](../persistent.py#L706)

```python
set(p: int, x: ValueT, t: int) -> int
```

時刻 t に位置 p の値を x に設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 更新位置（0 始まり）。 |
| `x` | `ValueT` | 新しい値。 |
| `t` | `int` | 更新の基準にするバージョン。 |

**戻り値**

int: 呼び出し後のアクティブなタイムスタンプ。auto_update=True なら、新たに凍結された版は返されたタイムスタンプより 1 つ前です。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | build が未呼び出し、または ``0 <= p < n`` か ``-1 <= t <= last`` を満たさない場合。 |

**時間計算量** — O(log n)

### `FullyPersistentSegmentTree.get`

[FullyPersistentSegmentTree のメソッド](#fullypersistentsegmenttree-メソッド) · [ソース](../persistent.py#L755)

```python
get(p: int, t: int) -> ValueT
```

時刻 t における位置 p の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | クエリ位置（0 始まり）。 |
| `t` | `int` | クエリ対象のバージョン。 |

**戻り値** — ValueT: バージョン t における位置 p の値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | build が未呼び出し、または ``0 <= p < n`` か ``-1 <= t <= last`` を満たさない場合。 |

**時間計算量** — O(log n)

### `FullyPersistentSegmentTree.prod`

[FullyPersistentSegmentTree のメソッド](#fullypersistentsegmenttree-メソッド) · [ソース](../persistent.py#L789)

```python
prod(l: int, r: int, t: int) -> ValueT
```

時刻 t における範囲 [l, r) の積を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（排他）。 |
| `t` | `int` | クエリ対象のバージョン。 |

**戻り値** — ValueT: 区間内で二項演算した結果。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | build が未呼び出し、または ``0 <= l <= r <= n`` か ``-1 <= t <= last`` を満たさない場合。 |

**時間計算量** — O(log n)

### `FullyPersistentSegmentTree.update`

[FullyPersistentSegmentTree のメソッド](#fullypersistentsegmenttree-メソッド) · [ソース](../persistent.py#L827)

```python
update() -> int
```

木のバージョン（タイムスタンプ）を更新します。

**戻り値** — int: 更新後のバージョン（タイムスタンプ）。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | build が呼び出されていない場合。 |

**時間計算量** — 償却 O(1) 時間

## `FullyPersistentLazySegmentTree`

[メソッド](#fullypersistentlazysegmenttree-メソッド) · [ソース](../persistent.py#L845) · [Library Checker · persistent_range_affine_range_sum](../../../test/library_checker/persistent_range_affine_range_sum.test.py)

遅延伝播付きの完全永続セグメント木。

任意の過去バージョンをもとに区間更新でき、そのバージョンへの区間クエリにも対応します。パスコピーによってセグメント木の効率を保ちながら完全永続性を実現します。

```python
FullyPersistentLazySegmentTree(
    n: int,
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
    mapping: Callable[[ActionT, ValueT], ValueT],
    composition: Callable[[ActionT, ActionT], ActionT],
    id: ActionT,
    auto_update: bool = True,
)
```

完全永続遅延伝播セグメント木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | セグメント木内の要素数。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 要素を結合する二項演算。 |
| `e` | `ValueT` | 二項演算 `op` の単位元。 |
| `mapping` | `Callable[[ActionT, ValueT], ValueT]` | 更新を適用する写像関数。 |
| `composition` | `Callable[[ActionT, ActionT], ActionT]` | 複数の更新を合成する関数。 |
| `id` | `ActionT` | 更新の単位元。 |
| `auto_update` | `bool` | タイムスタンプを自動的に更新するかどうか。既定値は True です。 |

**構築時間** — O(1)。build は木を確保します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**時間計算量**

- `build` は `O(n)`。
- `range_apply` は `O(log n)`。
- `prod` は `O(log n)`。
- `range_copy` は `O(log n)`。
- `update` は `O(1)`。

**使用例**

```python
from cplib.datastructure import FullyPersistentLazySegmentTree

# Range sum with range add
# Each aggregate stores (sum, length), so mapping scales the addition.
def op(x, y): return (x[0] + y[0], x[1] + y[1])
def mapping(f, x): return (x[0] + f * x[1], x[1])
def composition(f, g): return f + g
seg = FullyPersistentLazySegmentTree(5, op, (0, 0), mapping, composition, 0)
seg.build([(x, 1) for x in [1, 2, 3, 4, 5]])
seg.prod(1, 4, -1)[0]    # Sum of [2,3,4] at version -1  => 9
seg.range_apply(1, 4, 10, -1)  # Write version 0, then advance.  => 1
seg.prod(1, 4, 0)[0]     # Sum after update  => 39
seg.range_copy(2, 4, 0, -1)  # Write version 1, restoring positions 2 and 3.  => 2
seg.prod(1, 4, 1)[0]     # Mixed state  => 19
```

**注意点**

バージョン -1 は初期状態です。更新は作業用バージョン last に書き込み、自動で時刻を進める場合は次のタイムスタンプを返します。mapping は集約値にも作用し、op に対して分配的である必要があります。composition(f, g) は g を先に、f を後に適用する合成を表します。

**空間計算量**

O(n + q * (1 + log(n + 1)) + v + 1)。q は区間更新・コピー数、v はタイムスタンプ更新数です。クエリは木ノードを割り当てず、変更もしません。

**値の所有権** — 保存された値はディープコピーされません。バージョン間で共有される値を変更しないでください。

**バージョンの規約**

バージョン -1 は初期状態で、last は書き換え可能な作業用バージョンです。更新は明示的に指定したバージョンを基に last を置き換えます。update は last の内容を確定し、同じ内容を持つ次の作業用バージョンを作ります。自動で時刻を進める場合は次の作業用タイムスタンプを返します。参照や更新の基準には -1 から last までを指定できます。

**コールバックの要件**

op は単位元 e を持つ結合演算である必要があり、可換である必要はありません。mapping(f, e) は e と一致し、mapping は op に分配します。composition(f, g) は g を先に、f を後に適用します。id の適用で値は変わりません。コールバックは入力を変更してはいけません。計算量は O(1) のコールバックと固定サイズの値を前提とします。

### `FullyPersistentLazySegmentTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#fullypersistentlazysegmenttreebuild) | 列から完全永続遅延伝播セグメント木を構築します。 | O(n) |
| [`range_apply`](#fullypersistentlazysegmenttreerange_apply) | 時刻 t のバージョンを基に、区間 [l, r) に更新を適用します。 | O(log n) |
| [`prod`](#fullypersistentlazysegmenttreeprod) | 時刻 t における範囲 [l, r) の積を返します。 | O(log n) |
| [`range_copy`](#fullypersistentlazysegmenttreerange_copy) | バージョン k を基にしたブランチを作成し、バージョン s から [l, r) の範囲をコピーします。 | 集約とタグ操作が O(1) として O(log(n + 1))。 |
| [`update`](#fullypersistentlazysegmenttreeupdate) | 木のバージョン（タイムスタンプ）を更新します。 | 償却 O(1) 時間 |

### `FullyPersistentLazySegmentTree.build`

[FullyPersistentLazySegmentTree のメソッド](#fullypersistentlazysegmenttree-メソッド) · [ソース](../persistent.py#L991)

```python
build(arr: Sequence[ValueT]) -> None
```

列から完全永続遅延伝播セグメント木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[ValueT]` | 木を構築する初期列。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 構築済みの場合、または len(arr) が n と異なる場合。 |

**時間計算量** — O(n)

**戻り値** — なし。

### `FullyPersistentLazySegmentTree.range_apply`

[FullyPersistentLazySegmentTree のメソッド](#fullypersistentlazysegmenttree-メソッド) · [ソース](../persistent.py#L1019)

```python
range_apply(l: int, r: int, f: ActionT, t: int) -> int
```

時刻 t のバージョンを基に、区間 [l, r) に更新を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（排他）。 |
| `f` | `ActionT` | 適用する更新。 |
| `t` | `int` | 更新を適用するバージョン。 |

**戻り値**

int: 呼び出し後のアクティブなタイムスタンプ。auto_update=True なら、新たに凍結された版は返されたタイムスタンプより 1 つ前です。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | build が未呼び出し、または ``0 <= l <= r <= n`` か ``-1 <= t <= last`` を満たさない場合。 |

**時間計算量** — O(log n)

### `FullyPersistentLazySegmentTree.prod`

[FullyPersistentLazySegmentTree のメソッド](#fullypersistentlazysegmenttree-メソッド) · [ソース](../persistent.py#L1072)

```python
prod(l: int, r: int, t: int) -> ValueT
```

時刻 t における範囲 [l, r) の積を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（排他）。 |
| `t` | `int` | クエリ対象のバージョン。 |

**戻り値** — ValueT: 区間内で二項演算した結果。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | build が未呼び出し、または ``0 <= l <= r <= n`` か ``-1 <= t <= last`` を満たさない場合。 |

**時間計算量** — O(log n)

**空間計算量** — 補助スタック領域は O(log(n + 1))。木ノードは割り当てません。

### `FullyPersistentLazySegmentTree.range_copy`

[FullyPersistentLazySegmentTree のメソッド](#fullypersistentlazysegmenttree-メソッド) · [ソース](../persistent.py#L1114)

```python
range_copy(l: int, r: int, k: int, s: int) -> int
```

バージョン k を基にしたブランチを作成し、バージョン s から [l, r) の範囲をコピーします。

結果は作業用タイムスタンプ last に書き込みます。確定済みのバージョン k と s は変更しません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（排他）。 |
| `k` | `int` | 対象のバージョン。 |
| `s` | `int` | 元のバージョン。 |

**戻り値**

int: 呼び出し後のアクティブなタイムスタンプ。auto_update=True なら、新たに凍結された版は返されたタイムスタンプより 1 つ前です。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | build が未呼び出し、または ``0 <= l <= r <= n``、``-1 <= k <= last``、``-1 <= s <= last`` のいずれかを満たさない場合。 |

**時間計算量** — 集約とタグ操作が O(1) として O(log(n + 1))。

### `FullyPersistentLazySegmentTree.update`

[FullyPersistentLazySegmentTree のメソッド](#fullypersistentlazysegmenttree-メソッド) · [ソース](../persistent.py#L1173)

```python
update() -> int
```

木のバージョン（タイムスタンプ）を更新します。

**戻り値** — int: 更新後のバージョン（タイムスタンプ）。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | build が呼び出されていない場合。 |

**時間計算量** — 償却 O(1) 時間
