<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.algorithm.mo

[English](mo.md)

[パッケージガイド](../README.ja.md) · [ソース](../mo.py)

[`hilbert_order`](#hilbert_order) · [`Mo`](#mo) · [`HilbertMo`](#hilbertmo) · [`RollbackMo`](#rollbackmo)

## `hilbert_order`

[ソース](../mo.py#L23)

正方形グリッド内の点のヒルベルト曲線添字を返します。

```python
hilbert_order(x: int, y: int, power: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 最初の座標。範囲は ``0 <= x < 2**power`` です。 |
| `y` | `int` | 2 つ目の座標。``0 <= y < 2**power`` を満たす値。 |
| `power` | `int` | 座標のビット数（非負）。比較する点には同じ power を使ってください。 |

**戻り値**

範囲は ``[0, 2**(2 * power))`` です。``power == 0`` の場合、唯一の有効な点は ``(0, 0)`` であり、その添字は 0 です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | power が負、またはいずれかの座標が範囲外の場合。 |

**時間計算量** — O(power) 回の整数演算。

**空間計算量** — 補助変数として O(1) 個の整数を使います。

**使用例**

```python
from cplib.algorithm import hilbert_order

[hilbert_order(x, y, 1) for x, y in [(0, 0), (1, 0), (1, 1), (0, 1)]]  # => [0, 1, 2, 3]
```

## `Mo`

[メソッド](#mo-メソッド) · [ソース](../mo.py#L75) · [Library Checker · static_range_inversions_query.mo](../../../test/library_checker/static_range_inversions_query.mo.test.py)

半開区間のクエリを Mo のアルゴリズムに従って並べ替えます。

半開区間 ``[l, r)`` のクエリをまとめて保存し、連続するクエリ間で左右の端点の移動が少なくなるように並べ替えます。次の操作ができるデータ構造に適しています。

- 左端に要素を 1 つ追加する
- 右端に要素を 1 つ追加する
- 左端から要素を 1 つ削除する
- 右端から要素を 1 つ削除する

```python
Mo(n: int, block_size: int | None = None)
```

区間クエリを管理する空のスケジューラを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 基となる配列の非負の長さ。 |
| `block_size` | `int \| None` | 左端を分類するブロックの大きさ（正の整数）。None なら処理順を求めるときに n とクエリ数から決めます。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の値、または block_size が正でない場合。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `n` | 基となる配列の長さ。 |
| `block_size` | 左端を分類するブロックの大きさ（省略可）。 |
| `_queries` | 保存済みクエリの半開区間。 |

**空間計算量**

- ``O(q)``

**使用例**

```python
from cplib.algorithm import Mo

values = [1, 2, 3, 4]
mo = Mo[int](len(values))
mo.add_query(1, 3), mo.add_query(0, 4)  # => (0, 1)
total = 0
def add(i):
    global total
    total += values[i]
def remove(i):
    global total
    total -= values[i]
mo.run(add, add, remove, remove, lambda _: total)  # => [5, 10]
```

### `Mo` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`queries`](#moqueries) | 保存されたクエリを ``(l, r)`` ペアとして返します。 | ``O(q)`` |
| [`add_query`](#moadd_query) | 半開区間クエリ ``[l, r)`` を保存します。 | ``O(1)`` |
| [`order`](#moorder) | Mo 順でクエリの添字を返します。 | ``O(q log q)`` |
| [`run`](#morun) | Mo の順序ですべてのクエリを処理します。 | コールバックの実行コストとクエリの処理順に依存します。通常、コールバックの呼び出し回数は ``O((n + q) sqrt(n))`` です。 |
| [`__len__`](#mo__len__) | 保存されたクエリの数を返します。 | ``O(1)`` |

### `Mo.queries`

[Mo のメソッド](#mo-メソッド) · [ソース](../mo.py#L149)

```python
queries: list[tuple[int, int]]
```

保存されたクエリを ``(l, r)`` ペアとして返します。

**戻り値** — 内部クエリリストのコピー。

**時間計算量**

- ``O(q)``

### `Mo.add_query`

[Mo のメソッド](#mo-メソッド) · [ソース](../mo.py#L161)

```python
add_query(l: int, r: int) -> int
```

半開区間クエリ ``[l, r)`` を保存します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端点。 |
| `r` | `int` | 右端点。 |

**戻り値** — 挿入されたクエリに割り当てられた添字。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 区間が ``[0, n]`` の範囲外の場合、または ``l > r`` の場合。 |

**時間計算量**

- ``O(1)``

### `Mo.order`

[Mo のメソッド](#mo-メソッド) · [ソース](../mo.py#L189)

```python
order() -> list[int]
```

Mo 順でクエリの添字を返します。

**戻り値** — 標準的な Mo のアルゴリズムで処理する順に並べたクエリの添字。

**時間計算量**

- ``O(q log q)``

### `Mo.run`

[Mo のメソッド](#mo-メソッド) · [ソース](../mo.py#L211)

```python
run(
    add_left: Callable[[int], None],
    add_right: Callable[[int], None],
    remove_left: Callable[[int], None],
    remove_right: Callable[[int], None],
    answer: Callable[[int], ValueT],
) -> list[ValueT]
```

Mo の順序ですべてのクエリを処理します。

コールバックには配列の添字が渡されます。``answer(query_index)`` が呼ばれた時点で、処理中の区間は対応するクエリの区間と一致します。

呼び出し時にコールバックが管理する状態は空区間を表している必要があります。終了時には最後に処理した区間を表す状態が残るため、再度呼び出す前に空区間の状態に戻してください。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `add_left` | `Callable[[int], None]` | 左境界を ``i`` まで拡張する際に添字 ``i`` を追加します。 |
| `add_right` | `Callable[[int], None]` | 右端境界を拡張して ``i`` を含める場合、添字 ``i`` を追加します。 |
| `remove_left` | `Callable[[int], None]` | 左端境界をこの添字を超えて移動する際に、添字 ``i`` を削除します。 |
| `remove_right` | `Callable[[int], None]` | 右端を縮めて ``i`` が範囲外になるとき、添字 ``i`` を取り除きます。 |
| `answer` | `Callable[[int], ValueT]` | 現在のクエリに対する結果を生成します。 |

**戻り値** — 元のクエリ順に並べた結果。

**時間計算量**

- コールバックの実行コストとクエリの処理順に依存します。通常、コールバックの呼び出し回数は ``O((n + q) sqrt(n))`` です。

**使用例**

```python
from cplib.algorithm import Mo

from collections import deque
text, window = 'abcd', deque()
mo = Mo[str](len(text))
mo.add_query(1, 4), mo.add_query(0, 2)  # => (0, 1)
mo.run(
    lambda i: window.appendleft(text[i]), lambda i: window.append(text[i]),
    lambda i: window.popleft(), lambda i: window.pop(),
    lambda _: ''.join(window),
)  # => ['bcd', 'ab']
```

### `Mo.__len__`

[Mo のメソッド](#mo-メソッド) · [ソース](../mo.py#L136)

```python
__len__() -> int
```

保存されたクエリの数を返します。

**戻り値** — 保存されたクエリの数。

**時間計算量**

- ``O(1)``

## `HilbertMo`

[メソッド](#hilbertmo-メソッド) · [ソース](../mo.py#L279) · [Library Checker · static_range_inversions_query.hilbert_mo](../../../test/library_checker/static_range_inversions_query.hilbert_mo.test.py)

ヒルベルト順にクエリを並べ替える Mo のアルゴリズムの一種です。

データ構造の性能がキャッシュの局所性に左右される場合、ヒルベルト順にすると定数倍が改善することがあります。時間計算量は標準的な Mo のアルゴリズムとほぼ同じですが、端点の移動回数は異なることがあります。

```python
HilbertMo(n: int)
```

ヒルベルト順を用いて空のスケジューラを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 基となる配列の非負の長さ。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `n` | 基となる配列の長さ。 |
| `block_size` | `Mo` から継承した固定ブロックサイズのプレースホルダー。 |
| `_queries` | 保存済みクエリの半開区間。 |

**空間計算量**

- ``O(q)``

**使用例**

```python
from cplib.algorithm import HilbertMo

mo = HilbertMo[int](5)
mo.add_query(1, 4)  # => 0
mo.add_query(0, 3)  # => 1
mo.add_query(2, 5)  # => 2
# The order of query indices may differ from insertion order due to Hilbert sorting.
mo.order()  # => [1, 2, 0]
```

### `HilbertMo` メソッド

[`Mo`](#mo) のメソッドを継承します。

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`order`](#hilbertmoorder) | ヒルベルト順でクエリ添字を返します。 | ``O(q log q)`` |

### `HilbertMo.order`

[HilbertMo のメソッド](#hilbertmo-メソッド) · [ソース](../mo.py#L325)

```python
order() -> list[int]
```

ヒルベルト順でクエリ添字を返します。

**戻り値** — ``(l, r)`` のヒルベルト順に並べたクエリの添字。

**時間計算量**

- ``O(q log q)``

## `RollbackMo`

[メソッド](#rollbackmo-メソッド) · [ソース](../mo.py#L347) · [Library Checker · static_range_count_distinct.rollback_mo](../../../test/library_checker/static_range_count_distinct.rollback_mo.test.py)

削除操作のないデータ構造向けにロールバックを使う Mo のアルゴリズムです。

次の操作ができるデータ構造に適しています。

- 現在の集合に添字を 1 つ追加する
- スナップショットを取得する
- 以前のスナップショットに戻す

クエリを左端が属するブロックごとにまとめます。1 つのブロックに収まる区間は個別に処理します。それ以外は右端を伸ばしながら、クエリごとに必要な要素を左端に一時的に追加します。

```python
RollbackMo(n: int, block_size: int | None = None)
```

ロールバックを使う区間クエリのスケジューラを空の状態で初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 基となる配列の長さ。 |
| `block_size` | `int \| None` | 左端を分類するブロックの大きさ（省略可）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が負の場合、または ``block_size`` が正でない場合。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `n` | 基となる配列の長さ。 |
| `block_size` | 左端を分類するブロックの大きさ（省略可）。 |
| `_queries` | 保存済みクエリの半開区間。 |

**空間計算量**

- ロールバック用のデータ構造に加えて ``O(q)`` の領域が必要です。

**使用例**

```python
from cplib.algorithm import RollbackMo

a = [3, 1, 4, 1, 5, 9, 2]
mo = RollbackMo[int, int](len(a))
mo.add_query(0, 3)  # => 0
mo.add_query(2, 6)  # => 1
mo.add_query(4, 7)  # => 2
class RangeMaximum:
    def __init__(self) -> None:
        self.value = 0
        self.history = []
    def add(self, i: int) -> None:
        self.history.append(self.value)
        self.value = max(self.value, a[i])
    def snapshot(self) -> int:
        return len(self.history)
    def rollback(self, snap: int) -> None:
        while len(self.history) > snap:
            self.value = self.history.pop()
    def answer(self, _: int) -> int:
        return self.value
ds = RangeMaximum()
mo.run(ds.add, ds.snapshot, ds.rollback, ds.answer)  # => [4, 9, 9]
```

### `RollbackMo` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`queries`](#rollbackmoqueries) | 保存されたクエリを ``(l, r)`` ペアとして返します。 | ``O(q)`` |
| [`add_query`](#rollbackmoadd_query) | 半開区間クエリ ``[l, r)`` を保存します。 | ``O(1)`` |
| [`order`](#rollbackmoorder) | ロールバック付き Mo のアルゴリズムで処理するためにグループ分けしたクエリの添字を返します。 | ``O(q log q)`` |
| [`run`](#rollbackmorun) | ロールバック Mo を使用してすべてのクエリを処理します。 | 通常の場合：``O((n + q) sqrt(n))`` 回の追加とロールバック処理 |
| [`__len__`](#rollbackmo__len__) | 保存されたクエリの数を返します。 | ``O(1)`` |

### `RollbackMo.queries`

[RollbackMo のメソッド](#rollbackmo-メソッド) · [ソース](../mo.py#L435)

```python
queries: list[tuple[int, int]]
```

保存されたクエリを ``(l, r)`` ペアとして返します。

**戻り値** — 保存されたクエリのコピー。

**時間計算量**

- ``O(q)``

### `RollbackMo.add_query`

[RollbackMo のメソッド](#rollbackmo-メソッド) · [ソース](../mo.py#L447)

```python
add_query(l: int, r: int) -> int
```

半開区間クエリ ``[l, r)`` を保存します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端点。 |
| `r` | `int` | 右端点。 |

**戻り値** — 挿入されたクエリに割り当てられた添字。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 区間が ``[0, n]`` の範囲外の場合、または ``l > r`` の場合。 |

**時間計算量**

- ``O(1)``

### `RollbackMo.order`

[RollbackMo のメソッド](#rollbackmo-メソッド) · [ソース](../mo.py#L474)

```python
order() -> list[int]
```

ロールバック付き Mo のアルゴリズムで処理するためにグループ分けしたクエリの添字を返します。

**戻り値** — 左端のブロック、次に右端の順でソートしたクエリの添字。

**時間計算量**

- ``O(q log q)``

### `RollbackMo.run`

[RollbackMo のメソッド](#rollbackmo-メソッド) · [ソース](../mo.py#L489)

```python
run(
    add: Callable[[int], None],
    snapshot: Callable[[], SnapshotT],
    rollback: Callable[[SnapshotT], None],
    answer: Callable[[int], ValueT],
) -> list[ValueT]
```

ロールバック Mo を使用してすべてのクエリを処理します。

添字 ``i`` が対象区間に入ると ``add(i)`` が呼ばれます。データ構造から要素を直接削除する必要はありません。一時的な追加は ``rollback(snapshot())`` で取り消します。

呼び出し時にコールバックが管理する状態は空集合を表している必要があります。正常終了時にはその状態に戻ります。クエリの答えは対象の添字を追加した順序に依存してはいけません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `add` | `Callable[[int], None]` | 処理対象の集合に添字を 1 つ追加します。 |
| `snapshot` | `Callable[[], SnapshotT]` | 現在のロールバック状態を記録します。 |
| `rollback` | `Callable[[SnapshotT], None]` | 以前のスナップショットを復元します。 |
| `answer` | `Callable[[int], ValueT]` | 現在のクエリに対する結果を生成します。 |

**戻り値** — 元のクエリ順に並べた結果。

**時間計算量**

- 通常の場合：``O((n + q) sqrt(n))`` 回の追加とロールバック処理

**空間計算量**

- 実際に使うブロックの大きさを ``B`` として ``O(q + n / B + 1)``。コールバックで使うデータ構造とロールバック履歴を除きます。

**使用例**

```python
from cplib.algorithm import RollbackMo

a = [3, 1, 4, 1, 5, 9, 2]
mo = RollbackMo[int, int](len(a))
mo.add_query(0, 3)  # => 0
mo.add_query(2, 6)  # => 1
mo.add_query(4, 7)  # => 2
class RangeMaximum:
    def __init__(self) -> None:
        self.value = 0
        self.history = []
    def add(self, i: int) -> None:
        self.history.append(self.value)
        self.value = max(self.value, a[i])
    def snapshot(self) -> int:
        return len(self.history)
    def rollback(self, snap: int) -> None:
        while len(self.history) > snap:
            self.value = self.history.pop()
    def answer(self, _: int) -> int:
        return self.value
ds = RangeMaximum()
mo.run(ds.add, ds.snapshot, ds.rollback, ds.answer)  # => [4, 9, 9]
```

### `RollbackMo.__len__`

[RollbackMo のメソッド](#rollbackmo-メソッド) · [ソース](../mo.py#L422)

```python
__len__() -> int
```

保存されたクエリの数を返します。

**戻り値** — 保存されたクエリの数。

**時間計算量**

- ``O(1)``
