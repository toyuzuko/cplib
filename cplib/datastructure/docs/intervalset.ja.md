<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.intervalset

[English](intervalset.md)

[パッケージガイド](../README.ja.md) · [ソース](../intervalset.py)

[`IntervalSet`](#intervalset)

## `IntervalSet`

[メソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L8)

追加・削除と点クエリに対応する互いに素な区間集合。

整数上の互いに素な半開区間 [l, r) を管理します。挿入時に区間を併合し、削除時には分割することがあります。

```python
IntervalSet()
```

空の区間集合を初期化します。

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `covered` | 被覆区間の合計長。 |

**使用例**

```python
from cplib.datastructure import IntervalSet

s = IntervalSet()
s.add(2, 5)
s.add(7, 9)
s.contains(3)  # => True
s.remove(3, 8)
s.get(0)  # => (2, 3)
s.mex(2)  # => 3
```

**空間計算量**

現在までに保持した区間数の最大値を m として O(m)。内部 Treap は削除ノードを再利用し、端点マップには有効区間のみを保持します。

### `IntervalSet` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`covered_count`](#intervalsetcovered_count) | すべての区間が覆う長さの合計を返します。 | O(1) |
| [`get`](#intervalsetget) | ソート順で i 番目の区間を返します。 | 現在格納されている区間数を n として期待 O(log(n + 1))。 |
| [`find_point`](#intervalsetfind_point) | p を含む区間の添字。なければ -1。 | 現在格納されている区間数を n として期待 O(log(n + 1))。 |
| [`contains`](#intervalsetcontains) | いずれかの区間が p を覆うか確認します。 | 現在格納されている区間数を n として期待 O(log(n + 1))。 |
| [`add`](#intervalsetadd) | 区間 [l, r) を追加します。重なり合う区間や端点で接する区間は併合します。 | 影響を受ける区間が k 個なら期待 O((k + 1) log(n + 1))。追加・削除を通じた期待償却計算量は O(log(n + 1)) です。n は同時に格納されている区間数の最大値です。 |
| [`remove`](#intervalsetremove) | 区間 [l, r) を削除します。必要に応じて重なった区間を分割します。 | 影響を受ける区間が k 個なら期待 O((k + 1) log(n + 1))。追加・削除を通じた期待償却計算量は O(log(n + 1)) です。n は同時に格納されている区間数の最大値です。 |
| [`is_disjoint`](#intervalsetis_disjoint) | [l, r) が保存済み区間すべてと交差しないか判定します。 | 現在格納されている区間数を n として期待 O(log(n + 1))。 |
| [`mex`](#intervalsetmex) | 覆われていない最小の x >= p を返します。 | 現在格納されている区間数を n として期待 O(log(n + 1))。 |
| [`__len__`](#intervalset__len__) | 格納されている区間の数を返します。 | O(1) |

### `IntervalSet.covered_count`

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L63)

```python
covered_count() -> int
```

すべての区間が覆う長さの合計を返します。

**戻り値** — 被覆区間の合計長。

**時間計算量** — O(1)

### `IntervalSet.get`

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L75)

```python
get(i: int) -> tuple[int, int] | None
```

ソート順で i 番目の区間を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 区間の 0 始まりの添字 |

**戻り値** — 区間が存在する場合は ``(l, r)``、存在しない場合は ``None``。

**時間計算量** — 現在格納されている区間数を n として期待 O(log(n + 1))。

### `IntervalSet.find_point`

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L93)

```python
find_point(p: int) -> int
```

p を含む区間の添字。なければ -1。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | クエリ対象の点 |

**戻り値** — p が覆われている場合はソート順の添字、そうでなければ -1。

**時間計算量** — 現在格納されている区間数を n として期待 O(log(n + 1))。

### `IntervalSet.contains`

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L115)

```python
contains(p: int) -> bool
```

いずれかの区間が p を覆うか確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | クエリ対象の整数点。 |

**戻り値** — ``p`` が何らかの保存済み区間に属しているかどうか。

**時間計算量** — 現在格納されている区間数を n として期待 O(log(n + 1))。

### `IntervalSet.add`

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L130)

```python
add(l: int, r: int) -> None
```

区間 [l, r) を追加します。重なり合う区間や端点で接する区間は併合します。

**時間計算量**

影響を受ける区間が k 個なら期待 O((k + 1) log(n + 1))。追加・削除を通じた期待償却計算量は O(log(n + 1)) です。n は同時に格納されている区間数の最大値です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端点（含む）。 |
| `r` | `int` | 右端点（含まない）。l >= r なら何もしません。 |

**戻り値** — なし。

### `IntervalSet.remove`

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L175)

```python
remove(l: int, r: int) -> None
```

区間 [l, r) を削除します。必要に応じて重なった区間を分割します。

**時間計算量**

影響を受ける区間が k 個なら期待 O((k + 1) log(n + 1))。追加・削除を通じた期待償却計算量は O(log(n + 1)) です。n は同時に格納されている区間数の最大値です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端点（含む）。 |
| `r` | `int` | 右端点（含まない）。l >= r なら何もしません。 |

**戻り値** — なし。

### `IntervalSet.is_disjoint`

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L220)

```python
is_disjoint(l: int, r: int) -> bool
```

[l, r) が保存済み区間すべてと交差しないか判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |

**戻り値** — 範囲が保存済みのどの区間とも交差しない場合は ``True``。

**時間計算量** — 現在格納されている区間数を n として期待 O(log(n + 1))。

### `IntervalSet.mex`

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L247)

```python
mex(p: int) -> int
```

覆われていない最小の x >= p を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | クエリ対象の整数点。 |

**戻り値** — 集合に覆われていない最小の整数 ``x >= p``。

**時間計算量** — 現在格納されている区間数を n として期待 O(log(n + 1))。

### `IntervalSet.__len__`

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L51)

```python
__len__() -> int
```

格納されている区間の数を返します。

**戻り値** — 保存されている非重複区間の数。

**時間計算量** — O(1)
