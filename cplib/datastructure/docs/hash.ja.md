<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.hash

[English](hash.md)

[パッケージガイド](../README.ja.md) · [ソース](../hash.py)

[`SafeIntegerDict`](#safeintegerdict) · [`SafeIntegerSet`](#safeintegerset)

## `SafeIntegerDict`

[メソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L30) · [Library Checker · associative_array.dict](../../../test/library_checker/associative_array.dict.test.py)

整数キーを衝突耐性のある方法で格納する辞書。

XOR マスク後の絶対値が sys.hash_info.modulus 未満のキーは整数で保持し、ハッシュは値と等しくなります（ただし -1 のハッシュは -2）。より大きいキーはバイト列に可逆変換して、インタプリタのランダム化バイト列ハッシュを使います。XOR だけでは下位ビットが同じ大整数同士の衝突を防げません。反復・マッピングビュー・比較・更新では元の整数を扱い、挿入順を保持します。これは MutableMapping であり、dict のサブクラスではありません。

インタプリタのハッシュシードに依存しない競技入力向けであり、適応的入力に対する最悪計算量 O(1) は保証しません。ハッシュのランダム化を有効に保ち、シードを公開しないでください。B バイトのキーでは符号化とハッシュに O(B) 時間・領域がかかります。通常の平均 O(1) 操作計算量は、整数キーのサイズが有界であることを前提とします。組み込み dict に変換すると通常の整数ハッシュが使われます。

```python
SafeIntegerDict(values: Mapping[int, ValueT] | Iterable[tuple[int, ValueT]] = ())
```

マッピングまたはキーと値の組から初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Mapping[int, ValueT] \| Iterable[tuple[int, ValueT]]` | 初期データとなる整数キーと値。キーが重複する場合は後から出現した値を使います。 |

**構築時間** — 入力要素が n 個の場合、平均 O(n)。

| 属性 | 説明 |
| --- | --- |
| `b` | ランダムな XOR マスク。構築後は変更しないでください。 |

**空間計算量** — 格納値を除き、有界サイズのキー n 個に対して O(n)。

**使用例**

```python
from cplib.datastructure import SafeIntegerDict

d = SafeIntegerDict[int]()
d.update({10: 3, 20: 4})
list(d.items())  # => [(10, 3), (20, 4)]
```

### `SafeIntegerDict` メソッド

| メンバー | 概要 |
| --- | --- |
| [`get`](#safeintegerdictget) | 平均 O(1) 時間で、KeyError を発生させることなくキーを検索します。 |
| [`clear`](#safeintegerdictclear) | O(n) 時間ですべての要素を削除します。 |
| [`popitem`](#safeintegerdictpopitem) | 最後に挿入したエントリを平均 O(1) 時間で削除します。 |
| [`copy`](#safeintegerdictcopy) | O(n) 時間で浅いコピーを返します。 |
| [`fromkeys`](#safeintegerdictfromkeys) | 平均 O(n) 時間で、1 つの共有値を持つ辞書を構築します。 |
| [`__getitem__`](#safeintegerdict__getitem__) | 格納値を平均 O(1) 時間で返します。 |
| [`__setitem__`](#safeintegerdict__setitem__) | 平均 O(1) 時間で値を格納します。 |
| [`__delitem__`](#safeintegerdict__delitem__) | 平均 O(1) 時間でエントリを削除します。 |
| [`__contains__`](#safeintegerdict__contains__) | 平均 O(1) 時間で所属を確認します。 |
| [`__iter__`](#safeintegerdict__iter__) | 挿入順に元のキーを O(n) の総時間で処理します。 |
| [`__reversed__`](#safeintegerdict__reversed__) | O(n) の総計算量で、キーを挿入順とは逆の順序で反復処理します。 |
| [`__len__`](#safeintegerdict__len__) | O(1) 時間でエントリ数を返します。 |
| [`__copy__`](#safeintegerdict__copy__) | copy.copy によるコピーを O(n) 時間で行います。 |
| [`__or__`](#safeintegerdict__or__) | 平均 O(n + m) 時間でマッピングを併合し、other の値を優先します。 |
| [`__ror__`](#safeintegerdict__ror__) | 平均 O(n + m) 時間でマッピングを併合し、self の値を優先します。 |
| [`__ior__`](#safeintegerdict__ior__) | このマッピングを平均 O(m) 時間で更新します。 |
| [`__repr__`](#safeintegerdict__repr__) | 元のキーを使った表現を O(n) 時間で返します。 |

### `SafeIntegerDict.get`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L116)

```python
get(key: int, default: OtherValueT | None = None) -> ValueT | OtherValueT | None
```

平均 O(1) 時間で、KeyError を発生させることなくキーを検索します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `int` | 整数キー。 |
| `default` | `OtherValueT \| None` | キーが存在しない場合に返される値。既定値は None。 |

**戻り値** — 格納値。キーがなければ既定値。

### `SafeIntegerDict.clear`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L183)

```python
clear() -> None
```

O(n) 時間ですべての要素を削除します。

**戻り値** — なし。

### `SafeIntegerDict.popitem`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L191)

```python
popitem() -> tuple[int, ValueT]
```

最後に挿入したエントリを平均 O(1) 時間で削除します。

**戻り値** — 元の整数キーとその値。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | 辞書が空の場合。 |

### `SafeIntegerDict.copy`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L203)

```python
copy() -> SafeIntegerDict[ValueT]
```

O(n) 時間で浅いコピーを返します。

**戻り値** — 格納値を共有する独立した辞書。

### `SafeIntegerDict.fromkeys`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L231)

```python
SafeIntegerDict.fromkeys(
    iterable: Iterable[int],
    value: OtherValueT | None = None,
) -> SafeIntegerDict[OtherValueT] | SafeIntegerDict[None]
```

平均 O(n) 時間で、1 つの共有値を持つ辞書を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `iterable` | `Iterable[int]` | 初期整数キー。 |
| `value` | `OtherValueT \| None` | 各キーに保存される値。既定値は None。 |

**戻り値** — 指定されたキーを含む新しい辞書。

### `SafeIntegerDict.__getitem__`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L77)

```python
__getitem__(key: int) -> ValueT
```

格納値を平均 O(1) 時間で返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `int` | 整数キー。 |

**戻り値** — キーに関連付けられた値。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | キーが存在しない場合。 |

### `SafeIntegerDict.__setitem__`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L95)

```python
__setitem__(key: int, value: ValueT) -> None
```

平均 O(1) 時間で値を格納します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `int` | 整数キー。 |
| `value` | `ValueT` | 保存する値。 |

**戻り値** — なし。

### `SafeIntegerDict.__delitem__`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L128)

```python
__delitem__(key: int) -> None
```

平均 O(1) 時間でエントリを削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `int` | 整数キー。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | キーが存在しない場合。 |

### `SafeIntegerDict.__contains__`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L146)

```python
__contains__(key: object) -> bool
```

平均 O(1) 時間で所属を確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `object` | 候補キー。 |

**戻り値** — キーが整数であり、辞書に格納されているかどうか。

### `SafeIntegerDict.__iter__`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L157)

```python
__iter__() -> Iterator[int]
```

挿入順に元のキーを O(n) の総時間で処理します。

**戻り値** — 整数キーのイテレータ。

### `SafeIntegerDict.__reversed__`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L166)

```python
__reversed__() -> Iterator[int]
```

O(n) の総計算量で、キーを挿入順とは逆の順序で反復処理します。

**戻り値** — 整数キーのイテレータ。

### `SafeIntegerDict.__len__`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L175)

```python
__len__() -> int
```

O(1) 時間でエントリ数を返します。

**戻り値** — 保存されているキーの数。

### `SafeIntegerDict.__copy__`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L214)

```python
__copy__() -> SafeIntegerDict[ValueT]
```

copy.copy によるコピーを O(n) 時間で行います。

**戻り値** — 格納値を共有する独立した辞書。

### `SafeIntegerDict.__or__`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L245)

```python
__or__(other: Mapping[int, OtherValueT]) -> SafeIntegerDict[ValueT | OtherValueT]
```

平均 O(n + m) 時間でマッピングを併合し、other の値を優先します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `Mapping[int, OtherValueT]` | 整数キーを持つマッピング。 |

**戻り値** — 両方のマッピングの内容を含む新しい辞書。

### `SafeIntegerDict.__ror__`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L260)

```python
__ror__(other: Mapping[int, OtherValueT]) -> SafeIntegerDict[ValueT | OtherValueT]
```

平均 O(n + m) 時間でマッピングを併合し、self の値を優先します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `Mapping[int, OtherValueT]` | 整数キーを持つマッピング。 |

**戻り値** — 両方のマッピングの内容を含む新しい辞書。

### `SafeIntegerDict.__ior__`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L275)

```python
__ior__(other: Mapping[int, ValueT] | Iterable[tuple[int, ValueT]]) -> SafeIntegerDict[ValueT]
```

このマッピングを平均 O(m) 時間で更新します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `Mapping[int, ValueT] \| Iterable[tuple[int, ValueT]]` | マッピングまたはキーと値の組。入力側の値を優先します。 |

**戻り値** — この辞書。

### `SafeIntegerDict.__repr__`

[SafeIntegerDict のメソッド](#safeintegerdict-メソッド) · [ソース](../hash.py#L288)

```python
__repr__() -> str
```

元のキーを使った表現を O(n) 時間で返します。

**戻り値** — 辞書形式の表現。値の書式化にかかる時間は別途加算されます。

## `SafeIntegerSet`

[メソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L297) · [AOJ · ALDS1_4_A](../../../test/aoj/ALDS1_4_A.test.py)

整数要素を衝突耐性のある方法で格納する集合。

走査や集合演算には元の整数を使います。このクラスは MutableSet の実装です。ハッシュシードの前提と多倍長整数の処理コストは SafeIntegerDict と同じです。二項集合演算子は SafeIntegerSet を返します。対応するメソッドにはイテラブルも渡せます。組み込みの set 型に変換すると、通常の整数ハッシュを使います。

```python
SafeIntegerSet(values: Iterable[int] = ())
```

整数要素から平均 O(n) 時間で初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Iterable[int]` | 初期要素。重複要素は無視されます。 |

| 属性 | 説明 |
| --- | --- |
| `b` | ランダムな XOR マスク。構築後は変更しないでください。 |

**空間計算量** — 各要素が有界サイズの場合、O(n)。

**使用例**

```python
from cplib.datastructure import SafeIntegerSet

s = SafeIntegerSet([10, 20])
sorted(s.union([20, 30]))  # => [10, 20, 30]
```

### `SafeIntegerSet` メソッド

| メンバー | 概要 |
| --- | --- |
| [`add`](#safeintegersetadd) | 平均 O(1) 時間で要素を挿入します。 |
| [`discard`](#safeintegersetdiscard) | 要素があれば平均 O(1) 時間で削除します。 |
| [`remove`](#safeintegersetremove) | 平均 O(1) 時間で要素を削除します。 |
| [`pop`](#safeintegersetpop) | 任意の要素を平均 O(1) 時間で削除します。 |
| [`clear`](#safeintegersetclear) | O(n) 時間ですべての要素を削除します。 |
| [`copy`](#safeintegersetcopy) | O(n) 時間で浅いコピーを返します。 |
| [`update`](#safeintegersetupdate) | イテラブルから平均 O(m) 時間で要素を挿入します。 |
| [`union`](#safeintegersetunion) | 平均 O(n + m) 時間で和集合を返します。 |
| [`intersection`](#safeintegersetintersection) | 共通部分を平均 O(k * n + m) 時間で返します。 |
| [`intersection_update`](#safeintegersetintersection_update) | 平均 O(k * n + m) 時間で共通要素のみを保持します。 |
| [`difference`](#safeintegersetdifference) | 差集合を平均 O(n + m) 時間で返します。 |
| [`difference_update`](#safeintegersetdifference_update) | 他の要素を平均 O(m) 時間で削除します。self 自身の場合は O(n)。 |
| [`symmetric_difference`](#safeintegersetsymmetric_difference) | 対称差を平均 O(n + m) 時間で返します。 |
| [`symmetric_difference_update`](#safeintegersetsymmetric_difference_update) | 平均 O(m) 時間で要素をトグルします。self 自身の場合は O(n)。 |
| [`issubset`](#safeintegersetissubset) | 包含関係を O(n + m) 平均時間で判定します。 |
| [`issuperset`](#safeintegersetissuperset) | 逆方向の包含関係を平均 O(m) 時間で判定します。 |
| [`__contains__`](#safeintegerset__contains__) | 平均 O(1) 時間で所属を確認します。 |
| [`__iter__`](#safeintegerset__iter__) | 元の要素を合計 O(n) 時間で走査します。 |
| [`__len__`](#safeintegerset__len__) | O(1) 時間で要素数を返します。 |
| [`__copy__`](#safeintegerset__copy__) | copy.copy によるコピーを O(n) 時間で行います。 |
| [`__repr__`](#safeintegerset__repr__) | 元の要素による表現を O(n) 時間で返します。 |

### `SafeIntegerSet.add`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L359)

```python
add(key: int) -> None
```

平均 O(1) 時間で要素を挿入します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `int` | 整数要素。 |

**戻り値** — キーがすでに存在する場合も None。

### `SafeIntegerSet.discard`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L370)

```python
discard(key: object) -> None
```

要素があれば平均 O(1) 時間で削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `object` | 候補要素。 |

**戻り値** — キーが存在しない場合も None。

### `SafeIntegerSet.remove`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L382)

```python
remove(key: int) -> None
```

平均 O(1) 時間で要素を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `int` | 整数要素。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | キーが存在しない場合。 |

### `SafeIntegerSet.pop`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L400)

```python
pop() -> int
```

任意の要素を平均 O(1) 時間で削除します。

**戻り値** — 削除された整数要素。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | 集合が空の場合。 |

### `SafeIntegerSet.clear`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L411)

```python
clear() -> None
```

O(n) 時間ですべての要素を削除します。

**戻り値** — なし。

### `SafeIntegerSet.copy`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L419)

```python
copy() -> SafeIntegerSet
```

O(n) 時間で浅いコピーを返します。

**戻り値** — 同じ要素を持つ独立した集合。

### `SafeIntegerSet.update`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L438)

```python
update(*others: Iterable[int]) -> None
```

イテラブルから平均 O(m) 時間で要素を挿入します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `others` | — | 合計 m 個の要素を含むイテラブルオブジェクト。 |

**戻り値** — なし。

### `SafeIntegerSet.union`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L451)

```python
union(*others: Iterable[int]) -> SafeIntegerSet
```

平均 O(n + m) 時間で和集合を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `others` | — | 合計 m 個の要素を含むイテラブルオブジェクト。 |

**戻り値** — いずれかの入力に現れる要素を含む新しい集合。

### `SafeIntegerSet.intersection`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L464)

```python
intersection(*others: Iterable[int]) -> SafeIntegerSet
```

共通部分を平均 O(k * n + m) 時間で返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `others` | — | 合計 m 個の要素を含む k 個のイテラブル。 |

**戻り値** — すべての入力に共通する要素からなる新しい集合。k が 0 の場合はこの集合のコピー。

### `SafeIntegerSet.intersection_update`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L477)

```python
intersection_update(*others: Iterable[int]) -> None
```

平均 O(k * n + m) 時間で共通要素のみを保持します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `others` | — | 合計 m 個の要素を含む k 個のイテラブル。 |

**戻り値** — なし。

### `SafeIntegerSet.difference`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L492)

```python
difference(*others: Iterable[int]) -> SafeIntegerSet
```

差集合を平均 O(n + m) 時間で返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `others` | — | 合計 m 個の要素を含むイテラブルオブジェクト。 |

**戻り値** — 他のすべての入力に含まれない要素からなる新しい集合。

### `SafeIntegerSet.difference_update`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L505)

```python
difference_update(*others: Iterable[int]) -> None
```

他の要素を平均 O(m) 時間で削除します。self 自身の場合は O(n)。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `others` | — | 合計 m 個の要素を含むイテラブルオブジェクト。 |

**戻り値** — なし。

### `SafeIntegerSet.symmetric_difference`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L521)

```python
symmetric_difference(other: Iterable[int]) -> SafeIntegerSet
```

対称差を平均 O(n + m) 時間で返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `Iterable[int]` | m 個の要素を含むイテラブル。 |

**戻り値** — ちょうど 1 つの入力に含まれる要素からなる新しい集合。

### `SafeIntegerSet.symmetric_difference_update`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L534)

```python
symmetric_difference_update(other: Iterable[int]) -> None
```

平均 O(m) 時間で要素をトグルします。self 自身の場合は O(n)。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `Iterable[int]` | m 個の要素からなるイテラブルオブジェクト。重複要素は 1 回としてカウントされます。 |

**戻り値** — なし。

### `SafeIntegerSet.issubset`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L553)

```python
issubset(other: Iterable[int]) -> bool
```

包含関係を O(n + m) 平均時間で判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `Iterable[int]` | m 個の要素を含むイテラブル。 |

**戻り値** — この集合の全要素が other に含まれるかどうか。

### `SafeIntegerSet.issuperset`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L565)

```python
issuperset(other: Iterable[int]) -> bool
```

逆方向の包含関係を平均 O(m) 時間で判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `Iterable[int]` | m 個の要素を含むイテラブル。 |

**戻り値** — other の全要素がこの集合に含まれるかどうか。

### `SafeIntegerSet.__contains__`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L331)

```python
__contains__(key: object) -> bool
```

平均 O(1) 時間で所属を確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `object` | 候補要素。 |

**戻り値** — キーが集合に格納されている整数かどうかを示します。

### `SafeIntegerSet.__iter__`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L342)

```python
__iter__() -> Iterator[int]
```

元の要素を合計 O(n) 時間で走査します。

**戻り値** — 整数要素を未指定の順序で反復処理するイテレータです。

### `SafeIntegerSet.__len__`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L351)

```python
__len__() -> int
```

O(1) 時間で要素数を返します。

**戻り値** — 異なる要素の数。

### `SafeIntegerSet.__copy__`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L430)

```python
__copy__() -> SafeIntegerSet
```

copy.copy によるコピーを O(n) 時間で行います。

**戻り値** — 同じ要素を含む独立した集合。

### `SafeIntegerSet.__repr__`

[SafeIntegerSet のメソッド](#safeintegerset-メソッド) · [ソース](../hash.py#L576)

```python
__repr__() -> str
```

元の要素による表現を O(n) 時間で返します。

**戻り値** — 要素の順序を指定しない集合表記。
