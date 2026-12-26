<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.intervalset

[English](intervalset.md)

[パッケージガイド](../README.ja.md) · [ソース](../intervalset.py)

[`IntervalSet`](#intervalset) · [`IntervalMap`](#intervalmap)

## `IntervalSet`

[メソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L12)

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

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L67)

```python
covered_count() -> int
```

すべての区間が覆う長さの合計を返します。

**戻り値** — 被覆区間の合計長。

**時間計算量** — O(1)

### `IntervalSet.get`

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L79)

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

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L97)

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

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L119)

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

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L134)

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

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L179)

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

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L224)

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

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L251)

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

[IntervalSet のメソッド](#intervalset-メソッド) · [ソース](../intervalset.py#L55)

```python
__len__() -> int
```

格納されている区間の数を返します。

**戻り値** — 保存されている非重複区間の数。

**時間計算量** — O(1)

## `IntervalMap`

[メソッド](#intervalmap-メソッド) · [ソース](../intervalset.py#L284)

固定の半開整数区間を、同じ値が続く極大区間に分けて管理します。

更新時は、更新範囲に切り詰めた変更前の区間を左から順に返します。同じ値の隣接区間は併合します。値は参照で保持するため、格納中に等値判定の結果が変わらないようにします。m は同時に保持する区間数の最大値、k は操作対象の区間数です。

```python
IntervalMap(left: int, right: int, initial: ValueT)
```

[left, right) の全要素を initial にします。空の範囲も指定できます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | left が right より大きい場合。 |

**構築時間** — O(1)

**空間計算量** — O(m)

**使用例**

```python
from cplib.datastructure import IntervalMap

a = IntervalMap(0, 8, initial=2)
a.assign(4, 8, 5)  # => [(4, 8, 2)]
a.assign(2, 6, 9)  # => [(2, 4, 2), (4, 6, 5)]
```

### `IntervalMap` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#intervalmapbuild) | 管理範囲全体を、左端から順に与えられた値で置き換えます。 | 入力の要素数を n として O(n)。 |
| [`get`](#intervalmapget) | 整数座標 p の値を返します。 | 期待 O(log(m + 1))。 |
| [`intervals`](#intervalmapintervals) | [l, r) と交わる区間を範囲内に切り詰め、(始点, 終点, 値) の組として列挙します。 | 期待 O(log(m + 1) + k)。 |
| [`assign`](#intervalmapassign) | [l, r) に value を代入し、更新範囲に切り詰めた変更前の区間を返します。 | 期待 O((k + 1) log(m + 1))。区間代入だけを繰り返す場合は期待償却 O(log(m + 1))。 |
| [`apply`](#intervalmapapply) | [l, r) 内の各区間の値に f を適用し、更新範囲に切り詰めた変更前の区間を返します。 | 期待 O((k + 1) log(m + 1)) に加えて f を k 回呼び出します。 |
| [`__len__`](#intervalmap__len__) | 同じ値が続く極大区間の個数を返します。 | O(1) |

### `IntervalMap.build`

[IntervalMap のメソッド](#intervalmap-メソッド) · [ソース](../intervalset.py#L333)

```python
build(values: Sequence[ValueT]) -> None
```

管理範囲全体を、左端から順に与えられた値で置き換えます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 列の長さが管理範囲の長さと異なる場合。 |

**時間計算量** — 入力の要素数を n として O(n)。

**使用例**

```python
from cplib.datastructure import IntervalMap

a = IntervalMap(-2, 2, 0)
a.build([1, 1, 3, 3])
a.intervals(-2, 2)  # => [(-2, 0, 1), (0, 2, 3)]
```

### `IntervalMap.get`

[IntervalMap のメソッド](#intervalmap-メソッド) · [ソース](../intervalset.py#L357)

```python
get(p: int) -> ValueT
```

整数座標 p の値を返します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | p が管理範囲外の場合。 |

**時間計算量** — 期待 O(log(m + 1))。

**使用例**

```python
from cplib.datastructure import IntervalMap

IntervalMap(-3, 2, 'red').get(-1)  # => 'red'
```

### `IntervalMap.intervals`

[IntervalMap のメソッド](#intervalmap-メソッド) · [ソース](../intervalset.py#L376)

```python
intervals(l: int, r: int) -> list[tuple[int, int, ValueT]]
```

[l, r) と交わる区間を範囲内に切り詰め、(始点, 終点, 値) の組として列挙します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 区間の左右が逆、または管理範囲外の場合。 |

**時間計算量** — 期待 O(log(m + 1) + k)。

**使用例**

```python
from cplib.datastructure import IntervalMap

IntervalMap(0, 8, 7).intervals(1, 5)  # => [(1, 5, 7)]
```

### `IntervalMap.assign`

[IntervalMap のメソッド](#intervalmap-メソッド) · [ソース](../intervalset.py#L410)

```python
assign(l: int, r: int, value: ValueT) -> list[tuple[int, int, ValueT]]
```

[l, r) に value を代入し、更新範囲に切り詰めた変更前の区間を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 区間の左右が逆、または管理範囲外の場合。 |

**時間計算量** — 期待 O((k + 1) log(m + 1))。区間代入だけを繰り返す場合は期待償却 O(log(m + 1))。

**使用例**

```python
from cplib.datastructure import IntervalMap

a = IntervalMap(0, 10, 0)
a.assign(3, 6, 1)  # => [(3, 6, 0)]
a.assign(2, 7, 0)  # => [(2, 3, 0), (3, 6, 1), (6, 7, 0)]
len(a)  # => 1
```

### `IntervalMap.apply`

[IntervalMap のメソッド](#intervalmap-メソッド) · [ソース](../intervalset.py#L430)

```python
apply(l: int, r: int, f: Callable[[ValueT], ValueT]) -> list[tuple[int, int, ValueT]]
```

[l, r) 内の各区間の値に f を適用し、更新範囲に切り詰めた変更前の区間を返します。

更新の前に左から順に各区間で f を 1 回ずつ呼び出します。f の中ではマップや格納された値を変更しないでください。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 区間の左右が逆、または管理範囲外の場合。 |

**時間計算量** — 期待 O((k + 1) log(m + 1)) に加えて f を k 回呼び出します。

**使用例**

```python
from cplib.datastructure import IntervalMap

a = IntervalMap(0, 5, 4)
a.apply(2, 5, lambda x: x // 2)  # => [(2, 5, 4)]
a.intervals(0, 5)  # => [(0, 2, 4), (2, 5, 2)]
```

### `IntervalMap.__len__`

[IntervalMap のメソッド](#intervalmap-メソッド) · [ソース](../intervalset.py#L321)

```python
__len__() -> int
```

同じ値が続く極大区間の個数を返します。

**時間計算量** — O(1)

**使用例**

```python
from cplib.datastructure import IntervalMap

len(IntervalMap(0, 10, None))  # => 1
```
