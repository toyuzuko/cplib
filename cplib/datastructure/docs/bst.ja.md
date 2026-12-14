<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.bst

[English](bst.md)

[パッケージガイド](../README.ja.md) · [ソース](../bst.py)

[`BinarySearchTree`](#binarysearchtree)

## `BinarySearchTree`

[メソッド](#binarysearchtree-メソッド) · [ソース](../bst.py#L9) · [AOJ · ALDS1_8_A](../../../test/aoj/ALDS1_8_A.test.py) · [AOJ · ALDS1_8_B](../../../test/aoj/ALDS1_8_B.test.py) · [AOJ · ALDS1_8_C](../../../test/aoj/ALDS1_8_C.test.py)

非平衡二分探索木。

木の形は挿入と削除の順序だけで決まります。通常の二分探索木での走査順が重要な場合に使えます。

```python
BinarySearchTree()
```

空の二分探索木を初期化します。

**構築時間** — O(1)

**空間計算量** — O(m)、ここで m は同時に格納される値の最大数を表す。

**注意点**

削除済みノードスロットは挿入時に再利用します。キーへの古い参照はスロット再利用まで残ります。木は平衡化されず、高さは格納値数に対して線形になり得ます。

**使用例**

```python
from cplib.datastructure import BinarySearchTree

tree = BinarySearchTree()
tree.add(3), tree.add(1), tree.add(4)  # => (True, True, True)
tree.preorder(), tree.inorder()  # => ([3, 1, 4], [1, 3, 4])
```

### `BinarySearchTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`size`](#binarysearchtreesize) | 木構造内の値の数を返します。 | O(1) |
| [`contains`](#binarysearchtreecontains) | 値が木に格納されているかどうかを確認します。 | 木の高さを h として O(h)。 |
| [`add`](#binarysearchtreeadd) | すでに存在しない場合に限り値を挿入します。 | 木の高さを h として O(h)。 |
| [`discard`](#binarysearchtreediscard) | 存在する場合、木から値を削除します。 | 木の高さを h として O(h)。 |
| [`remove`](#binarysearchtreeremove) | 木から値を削除します。 | 木の高さを h として O(h)。 |
| [`inorder`](#binarysearchtreeinorder) | 中順走査で訪れる順に値を返します。 | O(n) |
| [`preorder`](#binarysearchtreepreorder) | 前順走査で訪れる順に値を返します。 | O(n) |
| [`postorder`](#binarysearchtreepostorder) | 後順走査で訪れる順に値を返します。 | O(n) |
| [`__len__`](#binarysearchtree__len__) | 木構造内の値の数を返します。 | O(1) |

### `BinarySearchTree.size`

[BinarySearchTree のメソッド](#binarysearchtree-メソッド) · [ソース](../bst.py#L61)

```python
size() -> int
```

木構造内の値の数を返します。

**戻り値** — 保存された値の数。

**時間計算量** — O(1)

### `BinarySearchTree.contains`

[BinarySearchTree のメソッド](#binarysearchtree-メソッド) · [ソース](../bst.py#L86)

```python
contains(value: KeyT) -> bool
```

値が木に格納されているかどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `KeyT` | 検索する値。 |

**戻り値** — ``value`` が存在するかどうか。

**時間計算量** — 木の高さを h として O(h)。

### `BinarySearchTree.add`

[BinarySearchTree のメソッド](#binarysearchtree-メソッド) · [ソース](../bst.py#L101)

```python
add(value: KeyT) -> bool
```

すでに存在しない場合に限り値を挿入します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `KeyT` | 挿入する値。 |

**戻り値** — 挿入した場合は ``True``、それ以外は ``False``。

**時間計算量** — 木の高さを h として O(h)。

### `BinarySearchTree.discard`

[BinarySearchTree のメソッド](#binarysearchtree-メソッド) · [ソース](../bst.py#L167)

```python
discard(value: KeyT) -> bool
```

存在する場合、木から値を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `KeyT` | 削除する値。 |

**戻り値** — 削除した場合は ``True``、それ以外は ``False``。

**時間計算量** — 木の高さを h として O(h)。

### `BinarySearchTree.remove`

[BinarySearchTree のメソッド](#binarysearchtree-メソッド) · [ソース](../bst.py#L200)

```python
remove(value: KeyT) -> None
```

木から値を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `KeyT` | 削除する値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | ``value`` が存在しない場合。 |

**時間計算量** — 木の高さを h として O(h)。

### `BinarySearchTree.inorder`

[BinarySearchTree のメソッド](#binarysearchtree-メソッド) · [ソース](../bst.py#L219)

```python
inorder() -> list[KeyT]
```

中順走査で訪れる順に値を返します。

**戻り値** — 左部分木・根・右部分木の順に走査した値。

**時間計算量** — O(n)

### `BinarySearchTree.preorder`

[BinarySearchTree のメソッド](#binarysearchtree-メソッド) · [ソース](../bst.py#L242)

```python
preorder() -> list[KeyT]
```

前順走査で訪れる順に値を返します。

**戻り値** — 根・左部分木・右部分木の順に走査した値。

**時間計算量** — O(n)

### `BinarySearchTree.postorder`

[BinarySearchTree のメソッド](#binarysearchtree-メソッド) · [ソース](../bst.py#L266)

```python
postorder() -> list[KeyT]
```

後順走査で訪れる順に値を返します。

**戻り値** — 左部分木・右部分木・根の順に走査した値。

**時間計算量** — O(n)

### `BinarySearchTree.__len__`

[BinarySearchTree のメソッド](#binarysearchtree-メソッド) · [ソース](../bst.py#L49)

```python
__len__() -> int
```

木構造内の値の数を返します。

**戻り値** — 保存された値の数。

**時間計算量** — O(1)
