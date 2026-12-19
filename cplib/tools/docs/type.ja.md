<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.tools.type

[English](type.md)

[パッケージガイド](../README.ja.md) · [ソース](../type.py)

[`Comparable`](#comparable)

## `Comparable`

[メソッド](#comparable-メソッド) · [ソース](../type.py#L31)

厳密な弱順序を定義する型のためのプロトコル。

このプロトコルを実装する任意の型は、``__lt__`` メソッドを提供する必要があります。これは、値の比較やソート操作のみを必要とする汎用コードにとって十分です。

```python
class Comparable(Protocol)
```

**空間計算量** — このプロトコルは、実装する型に対して追加のストレージを必要としません。

**使用例**

```python
from cplib.tools.type import Comparable

class Key:
    def __init__(self, value):
        self.value = value
    def __lt__(self, other):
        return self.value < other.value
def smaller(a: Comparable, b: Comparable) -> bool:
    return a < b
smaller(Key(1), Key(3))  # => True
```

### `Comparable` メソッド

| メンバー | 概要 |
| --- | --- |
| [`__lt__`](#comparable__lt__) | — |

### `Comparable.__lt__`

[Comparable のメソッド](#comparable-メソッド) · [ソース](../type.py#L52)

```python
__lt__(other: KeyT, /) -> bool
```
