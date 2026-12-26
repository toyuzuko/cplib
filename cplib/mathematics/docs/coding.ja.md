<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.coding

[English](coding.md)

[パッケージガイド](../README.ja.md) · [ソース](../coding.py)

[`ReedSolomon`](#reedsolomon)

## `ReedSolomon`

[メソッド](#reedsolomon-メソッド) · [ソース](../coding.py#L12)

2 元体の拡大体上の多項式の評価値を使う Reed–Solomon 符号です。

メッセージの k 個の記号を多項式の低次から順に係数として扱います。`systematic=True` のときは符号語の先頭 k 個がメッセージになります。既定の評価点は 0 から n-1 までの n 個です。評価点はすべて異なる必要があり、各点と記号は体を表す符号なし整数の範囲内に限ります。

消失した記号には `None` を使います。誤りが E 個、消失が S 個のとき、2E + S <= n - k なら復元を保証します。この範囲を超えると `ValueError` が発生したり、別の有効なメッセージが返ったりすることがあります。

```python
ReedSolomon(
    n: int,
    k: int,
    *,
    field: BinaryField = BinaryField8,
    points: Sequence[int] | None = None,
    systematic: bool = False,
)
```

**空間計算量** — 符号の保持に O(n)、作業領域に O(n log(n+1))。

**使用例**

```python
from cplib.mathematics import ReedSolomon

code = ReedSolomon(4, 2)
code.encode([7, 11])  # => [7, 12, 17, 26]
code.decode([None, 12, None, 26])  # => [7, 11]
code.repair([99, 12, 17, 26])  # => [7, 12, 17, 26]
```

### `ReedSolomon` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`encode`](#reedsolomonencode) | k 個の記号を n 個の記号に符号化します。 | 体演算は O(n²) 回。高速な多項式乗算を使うとさらに減らせます。 |
| [`decode`](#reedsolomondecode) | メッセージの k 個の記号を復元します。消失した記号には `None` を指定します。 | 体演算 O(n²) 回。 |
| [`repair`](#reedsolomonrepair) | n 個の記号からなる符号語全体を復元します。消失した記号には `None` を指定します。 | 体演算 O(n²) 回。 |

### `ReedSolomon.encode`

[ReedSolomon のメソッド](#reedsolomon-メソッド) · [ソース](../coding.py#L64)

```python
encode(message: Sequence[int]) -> list[int]
```

k 個の記号を n 個の記号に符号化します。

**時間計算量** — 体演算は O(n²) 回。高速な多項式乗算を使うとさらに減らせます。

**使用例**

```python
from cplib.mathematics import ReedSolomon

ReedSolomon(4, 2, systematic=True).encode([7, 12])  # => [7, 12, 17, 26]
```

### `ReedSolomon.decode`

[ReedSolomon のメソッド](#reedsolomon-メソッド) · [ソース](../coding.py#L138)

```python
decode(received: Sequence[int | None]) -> list[int]
```

メッセージの k 個の記号を復元します。消失した記号には `None` を指定します。

**時間計算量** — 体演算 O(n²) 回。

### `ReedSolomon.repair`

[ReedSolomon のメソッド](#reedsolomon-メソッド) · [ソース](../coding.py#L146)

```python
repair(received: Sequence[int | None]) -> list[int]
```

n 個の記号からなる符号語全体を復元します。消失した記号には `None` を指定します。

**時間計算量** — 体演算 O(n²) 回。
