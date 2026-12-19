<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.tools.misc

[English](misc.md)

[パッケージガイド](../README.ja.md) · [ソース](../misc.py)

[`yneos`](#yneos)

## `yneos`

[ソース](../misc.py#L3)

真偽値を ``'Yes'`` または ``'No'`` に変換します。

```python
yneos(result: bool) -> str
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `result` | `bool` | 変換する真偽値。 |

**戻り値** — ``result`` が真の場合は ``'Yes'``、それ以外の場合は ``'No'`` となります。

**使用例**

```python
from cplib.tools.misc import yneos

yneos(True)  # => 'Yes'
yneos(False)  # => 'No'
```

**時間計算量** — O(1)

**空間計算量** — O(1) の補助記憶領域
