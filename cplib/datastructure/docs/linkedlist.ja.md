<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.linkedlist

[English](linkedlist.md)

[パッケージガイド](../README.ja.md) · [ソース](../linkedlist.py)

[`DoublyLinkedList`](#doublylinkedlist) · [`SpliceableLinkedLists`](#spliceablelinkedlists)

## `DoublyLinkedList`

[メソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L10) · [AOJ · ALDS1_3_C](../../../test/aoj/ALDS1_3_C.test.py) · [AOJ · ITP2_1_C](../../../test/aoj/ITP2_1_C.test.py)

両端の操作とノードハンドル操作が O(1) の双方向連結リスト。

新しい値を先頭に挿入し、指定した値の最初の出現を先頭から削除する操作に向いています。ノードハンドルを指定した挿入・削除にも対応します。値はハッシュ可能で、格納中は等値比較の結果とハッシュ値が変わらない必要があります。None も格納できます。ハンドルはこのリスト内でのみ有効な正の整数です。削除したノードのハンドルは無効になり、再利用しません。番兵のハンドルは 0 です。

```python
DoublyLinkedList()
```

空のリストを初期化します。

**構築時間** — O(1)

**空間計算量** — O(m)、ここで m は削除されたノードを含むすべての挿入操作の総数です。

**使用例**

```python
from cplib.datastructure import DoublyLinkedList

items = DoublyLinkedList()
last = items.append('b')
first = items.insert_before(last, 'a')
items.to_list()  # => ['a', 'b']
value, next_node = items.erase(first)
value, items.value(next_node)  # => ('a', 'b')
```

### `DoublyLinkedList` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`size`](#doublylinkedlistsize) | アクティブなノードの数を返します。 | O(1) |
| [`insert_front`](#doublylinkedlistinsert_front) | 先頭に値を挿入します。 | ハッシュと等値比較が O(1) として、平均償却 O(1)。 |
| [`append`](#doublylinkedlistappend) | 末尾に値を挿入し、そのノードハンドルを返します。 | ハッシュと等値比較が O(1) として、平均償却 O(1)。 |
| [`insert_before`](#doublylinkedlistinsert_before) | ノードハンドルの直前に値を挿入します。 | ハッシュと等値比較が O(1) として、平均償却 O(1)。 |
| [`erase`](#doublylinkedlisterase) | ノードを削除し、その値と次ノードのハンドルを返します。 | O(1) |
| [`value`](#doublylinkedlistvalue) | ノードハンドルに格納された値を返します。 | O(1) |
| [`next_node`](#doublylinkedlistnext_node) | 次のノードハンドルを返します。 | O(1) |
| [`prev_node`](#doublylinkedlistprev_node) | 前のノードハンドルを返します。 | O(1) |
| [`front_node`](#doublylinkedlistfront_node) | 先頭ノードのハンドルを返します。 | O(1) |
| [`back_node`](#doublylinkedlistback_node) | 末尾ノードのハンドルを返します。 | O(1) |
| [`pop_front`](#doublylinkedlistpop_front) | 先頭の値を取り出して返します。 | O(1) |
| [`pop_back`](#doublylinkedlistpop_back) | 末尾の値を取り出して返します。 | O(1) |
| [`discard_first`](#doublylinkedlistdiscard_first) | 先頭から走査し、value が最初に現れる要素を削除します。 | insert_front だけを使っている間は平均償却 O(1)。append または insert_before の後は、アクティブノード数を n として O(n)。 |
| [`to_list`](#doublylinkedlistto_list) | 先頭から末尾までの全値を返します。 | O(n) |
| [`__len__`](#doublylinkedlist__len__) | アクティブなノードの数を返します。 | O(1) |

### `DoublyLinkedList.size`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L64)

```python
size() -> int
```

アクティブなノードの数を返します。

**戻り値** — リスト内の値の数。

**時間計算量** — O(1)

### `DoublyLinkedList.insert_front`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L105)

```python
insert_front(value: T) -> None
```

先頭に値を挿入します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `T` | 挿入する値。 |

| 例外 | 説明 |
| --- | --- |
| `TypeError` | 値がハッシュ不可能な場合。 |

**戻り値** — なし。

**時間計算量** — ハッシュと等値比較が O(1) として、平均償却 O(1)。

### `DoublyLinkedList.append`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L124)

```python
append(value: T) -> int
```

末尾に値を挿入し、そのノードハンドルを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `T` | 挿入する値。 |

| 例外 | 説明 |
| --- | --- |
| `TypeError` | 値がハッシュ不可能な場合。 |

**戻り値** — 挿入された値のノードハンドル。

**時間計算量** — ハッシュと等値比較が O(1) として、平均償却 O(1)。

### `DoublyLinkedList.insert_before`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L142)

```python
insert_before(pos: int, value: T) -> int
```

ノードハンドルの直前に値を挿入します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `pos` | `int` | 値を直前に挿入する位置のノードハンドル。末尾の番兵を指定するには ``0`` を使います。 |
| `value` | `T` | 挿入する値。 |

| 例外 | 説明 |
| --- | --- |
| `TypeError` | 値がハッシュ不可能な場合。 |
| `ValueError` | pos が 0 でも有効なハンドルでもない場合。 |

**戻り値** — 挿入された値のノードハンドル。

**時間計算量** — ハッシュと等値比較が O(1) として、平均償却 O(1)。

### `DoublyLinkedList.erase`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L168)

```python
erase(node: int) -> tuple[T, int]
```

ノードを削除し、その値と次ノードのハンドルを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `node` | `int` | 削除するアクティブなノードハンドル。 |

**戻り値**

削除した値と次のノードハンドルの組。削除したノードが末尾なら、次のハンドルは ``0`` です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ハンドルが無効または削除済みの場合（0 は無効）。 |

**時間計算量** — O(1)

### `DoublyLinkedList.value`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L188)

```python
value(node: int) -> T
```

ノードハンドルに格納された値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `node` | `int` | アクティブなノードハンドル。 |

**戻り値** — 保存された値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ハンドルが無効または削除済みの場合（0 は無効）。 |

**時間計算量** — O(1)

### `DoublyLinkedList.next_node`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L208)

```python
next_node(node: int) -> int
```

次のノードハンドルを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `node` | `int` | ノードハンドル。末尾の番兵は ``0``。 |

**戻り値**

次のノードのハンドル。末尾なら ``0``。node=0 なら先頭のハンドルを返します（空なら 0）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ハンドルが無効または削除済みの場合（0 は有効）。 |

**時間計算量** — O(1)

### `DoublyLinkedList.prev_node`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L229)

```python
prev_node(node: int) -> int
```

前のノードハンドルを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `node` | `int` | ノードハンドル。末尾の番兵は ``0``。 |

**戻り値**

前のノードハンドル。先頭より前なら ``0``。node=0 なら末尾ハンドルを返します（空なら 0）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ハンドルが無効または削除済みの場合（0 は有効）。 |

**時間計算量** — O(1)

### `DoublyLinkedList.front_node`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L250)

```python
front_node() -> int
```

先頭ノードのハンドルを返します。

**戻り値** — 先頭ノードのハンドル。リストが空なら ``0``。

**時間計算量** — O(1)

### `DoublyLinkedList.back_node`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L262)

```python
back_node() -> int
```

末尾ノードのハンドルを返します。

**戻り値** — 末尾ノードのハンドル。リストが空なら ``0``。

**時間計算量** — O(1)

### `DoublyLinkedList.pop_front`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L274)

```python
pop_front() -> T
```

先頭の値を取り出して返します。

**戻り値** — 先頭の値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | リストが空の場合。 |

**時間計算量** — O(1)

### `DoublyLinkedList.pop_back`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L291)

```python
pop_back() -> T
```

末尾の値を取り出して返します。

**戻り値** — 末尾の値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | リストが空の場合。 |

**時間計算量** — O(1)

### `DoublyLinkedList.discard_first`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L308)

```python
discard_first(value: T) -> bool
```

先頭から走査し、value が最初に現れる要素を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `T` | 削除する値。 |

**戻り値** — 値が削除された場合は ``True``、それ以外の場合は ``False``。

**時間計算量**

insert_front だけを使っている間は平均償却 O(1)。append または insert_before の後は、アクティブノード数を n として O(n)。

### `DoublyLinkedList.to_list`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L340)

```python
to_list() -> list[T]
```

先頭から末尾までの全値を返します。

**戻り値** — リスト順の値。

**時間計算量** — O(n)

### `DoublyLinkedList.__len__`

[DoublyLinkedList のメソッド](#doublylinkedlist-メソッド) · [ソース](../linkedlist.py#L52)

```python
__len__() -> int
```

アクティブなノードの数を返します。

**戻り値** — リスト内の値の数。

**時間計算量** — O(1)

## `SpliceableLinkedLists`

[メソッド](#spliceablelinkedlists-メソッド) · [ソース](../linkedlist.py#L358) · [AOJ · ITP2_2_D](../../../test/aoj/ITP2_2_D.test.py)

O(1) の追加と末尾併合に対応する単方向連結リストの集合。

ノードハンドルは内部で管理します。リストを何度も連結し、連結時に要素をコピーしたくない場合に便利です。

```python
SpliceableLinkedLists(n: int)
```

空のリストを ``n`` 個初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 管理対象リストの数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**構築時間** — O(n)

**空間計算量** — O(挿入した値の個数 + リスト数)。

**使用例**

```python
from cplib.datastructure import SpliceableLinkedLists

lists = SpliceableLinkedLists(2)
_ = lists.append(0, 'a')
_ = lists.append(1, 'b')
lists.splice_back(source=1, target=0)
lists.to_list(0), lists.to_list(1)  # => (['a', 'b'], [])
```

### `SpliceableLinkedLists` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`list_size`](#spliceablelinkedlistslist_size) | リスト 1 つのサイズを取得します。 | O(1) |
| [`append`](#spliceablelinkedlistsappend) | 1 つのリストの末尾に値を追加します。 | 償却 O(1) 時間 |
| [`splice_back`](#spliceablelinkedlistssplice_back) | あるリストのすべての値を、別のリストの末尾に移動します。 | O(1) |
| [`to_list`](#spliceablelinkedliststo_list) | リストの先頭から末尾までの値を返します。 | リスト長を k として O(k)。 |
| [`__len__`](#spliceablelinkedlists__len__) | 保存されている値の総数を返します。 | O(1) |

### `SpliceableLinkedLists.list_size`

[SpliceableLinkedLists のメソッド](#spliceablelinkedlists-メソッド) · [ソース](../linkedlist.py#L414)

```python
list_size(index: int) -> int
```

リスト 1 つのサイズを取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `index` | `int` | リストの添字。 |

**戻り値** — リスト内の値の数。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | リストの添字が [0, n) の範囲外の場合。 |

**時間計算量** — O(1)

### `SpliceableLinkedLists.append`

[SpliceableLinkedLists のメソッド](#spliceablelinkedlists-メソッド) · [ソース](../linkedlist.py#L434)

```python
append(index: int, value: T) -> int
```

1 つのリストの末尾に値を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `index` | `int` | リストの添字。 |
| `value` | `T` | 追加する値。 |

**戻り値** — 挿入された値のノードハンドル。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | リストの添字が [0, n) の範囲外の場合。 |

**時間計算量** — 償却 O(1) 時間

### `SpliceableLinkedLists.splice_back`

[SpliceableLinkedLists のメソッド](#spliceablelinkedlists-メソッド) · [ソース](../linkedlist.py#L464)

```python
splice_back(source: int, target: int) -> None
```

あるリストのすべての値を、別のリストの末尾に移動します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `source` | `int` | 移動元のリストの添字。移動後、このリストは空になります。ただし source == target の場合は変更されません。 |
| `target` | `int` | 移動先のリストの添字。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | リストの添字が [0, n) の範囲外の場合。 |

**時間計算量** — O(1)

### `SpliceableLinkedLists.to_list`

[SpliceableLinkedLists のメソッド](#spliceablelinkedlists-メソッド) · [ソース](../linkedlist.py#L496)

```python
to_list(index: int) -> list[T]
```

リストの先頭から末尾までの値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `index` | `int` | リストの添字。 |

**戻り値** — リスト順の値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | リストの添字が [0, n) の範囲外の場合。 |

**時間計算量** — リスト長を k として O(k)。

### `SpliceableLinkedLists.__len__`

[SpliceableLinkedLists のメソッド](#spliceablelinkedlists-メソッド) · [ソース](../linkedlist.py#L402)

```python
__len__() -> int
```

保存されている値の総数を返します。

**戻り値** — すべてのリストに含まれる値の総数。

**時間計算量** — O(1)
