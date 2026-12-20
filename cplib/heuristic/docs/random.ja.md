<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.random

[English](random.md)

[パッケージガイド](../README.ja.md) · [ソース](../random.py)

[`SplitMix64`](#splitmix64) · [`XorShift`](#xorshift) · [`XorShift32`](#xorshift32)

## `SplitMix64`

[メソッド](#splitmix64-メソッド) · [ソース](../random.py#L317)

64 ビット版の SplitMix64 擬似乱数生成器。

```python
SplitMix64(seed: int = 0)
```

SplitMix64 乱数生成器を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `seed` | `int` | 初期シード。下位 64 ビットだけを使います。 |

**構築時間**

- ``O(1)``

**構築時の空間計算量**

- ``O(1)``

**初期化の例**

```python
from cplib.heuristic import SplitMix64

rng = SplitMix64(7)
isinstance(rng.next_uint64(), int)  # => True
```

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

rng = SplitMix64(0)
value = rng.next_uint64()
0 <= value < 2**64  # => True
sample = [1, 2, 3]
rng.shuffle(sample)
sorted(sample)  # => [1, 2, 3]
```

### `SplitMix64` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`next_uint64`](#splitmix64next_uint64) | 次の 64 ビット符号なし整数を返します。 | ``O(1)`` |
| [`random`](#splitmix64random) | ``[0.0, 1.0)`` の範囲の浮動小数点数を返します。 | ``O(1)`` |
| [`randbits`](#splitmix64randbits) | 最大 ``k`` ビットの非負整数をランダムに生成して返します。 | O(1 + k) 回のビット演算。乱数生成器を ceil(k / 64) ステップ進めます。 |
| [`randrange`](#splitmix64randrange) | 指定した数値範囲から 1 つの値を一様に選んで返します。 | 固定幅整数の場合は期待 ``O(1)``。 |
| [`randint`](#splitmix64randint) | ``[a, b]`` の範囲内で一様にランダムに選ばれた整数を返します。 | 固定幅整数の場合は期待 ``O(1)``。 |
| [`choice`](#splitmix64choice) | 空でない列から、すべての添字が同じ確率になるように要素を 1 つ選んで返します。 | ``O(1)`` |
| [`sample_pair`](#splitmix64sample_pair) | range(n) から異なる 2 つの添字をランダムな順で選びます。 | 固定幅整数の場合は期待 ``O(1)``。 |
| [`bernoulli`](#splitmix64bernoulli) | 浮動小数点の乱数を 1 回生成し、確率 p で True を返します。 | O(1) |
| [`shuffle`](#splitmix64shuffle) | 可変列をその場でシャッフルします。 | ``O(n)`` |

### `SplitMix64.next_uint64`

[SplitMix64 のメソッド](#splitmix64-メソッド) · [ソース](../random.py#L42)

```python
next_uint64() -> int
```

次の 64 ビット符号なし整数を返します。

**戻り値** — 範囲 ``[0, 2**64)`` 内の値。

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(0).next_uint64()
0 <= value < 2**64  # => True
```

### `SplitMix64.random`

[SplitMix64 のメソッド](#splitmix64-メソッド) · [ソース](../random.py#L63)

```python
random() -> float
```

``[0.0, 1.0)`` の範囲の浮動小数点数を返します。

次に生成する 64 ビットの値の上位 53 ビットを使います。

**戻り値** — ``[0.0, 1.0)`` の範囲の擬似乱数浮動小数点数。

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(1).random()
0.0 <= value < 1.0  # => True
```

### `SplitMix64.randbits`

[SplitMix64 のメソッド](#splitmix64-メソッド) · [ソース](../random.py#L86)

```python
randbits(k: int) -> int
```

最大 ``k`` ビットの非負整数をランダムに生成して返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `int` | 生成する乱数のビット数。 |

**戻り値**

``[0, 2**k)`` 内の整数。生成した 64 ビットの値を順に下位ビットから上位ビットへ詰めていき、余った上位ビットは捨てます。ビット数が 0 の場合は乱数生成器を進めずに 0 を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``k`` が負の場合。 |

**時間計算量** — O(1 + k) 回のビット演算。乱数生成器を ceil(k / 64) ステップ進めます。

**空間計算量** — 結果と一時バイトバッファを含む O(1 + k) ビット。

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(0).randbits(5)
0 <= value < 32  # => True
```

### `SplitMix64.randrange`

[SplitMix64 のメソッド](#splitmix64-メソッド) · [ソース](../random.py#L139)

```python
randrange(start: int, stop: int | None = None, step: int = 1) -> int
```

指定した数値範囲から 1 つの値を一様に選んで返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `start` | `int` | ``stop`` を省略した場合は範囲の終端（含まない）、指定した場合は始点。 |
| `stop` | `int \| None` | 範囲の終端（含まない）。省略可能です。 |
| `step` | `int` | ステップサイズ。負の値も可能ですが、ゼロにすることはできません。 |

**戻り値**

指定した範囲から一様に選んだ整数。端点の大きさに制限はありません。XorShift32 では、選択肢の数は最大 2**32 - 1 個です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 範囲が空の場合、``step`` が 0 の場合、または選択肢の数が乱数生成器の上限を超える場合。 |

**時間計算量**

- 固定幅整数の場合は期待 ``O(1)``。

**空間計算量**

固定幅整数の場合は O(1)。それ以外の場合は、始点・終点・ステップ・範囲サイズのビット長に比例します。

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(0).randrange(3, 10, 2)
value in range(3, 10, 2)  # => True
```

### `SplitMix64.randint`

[SplitMix64 のメソッド](#splitmix64-メソッド) · [ソース](../random.py#L189)

```python
randint(a: int, b: int) -> int
```

``[a, b]`` の範囲内で一様にランダムに選ばれた整数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 下限値。 |
| `b` | `int` | 上限値。 |

**戻り値** — 両端を含む区間 ``[a, b]`` から一様に選んだ整数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``a > b`` の場合、または選択肢の数が乱数生成器の上限を超える場合。 |

**時間計算量**

- 固定幅整数の場合は期待 ``O(1)``。

**空間計算量**

固定幅整数の場合は O(1)。それ以外の場合は、両端のビット長に比例します。

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(0).randint(4, 7)
4 <= value <= 7  # => True
```

### `SplitMix64.choice`

[SplitMix64 のメソッド](#splitmix64-メソッド) · [ソース](../random.py#L221)

```python
choice(seq: Sequence[T]) -> T
```

空でない列から、すべての添字が同じ確率になるように要素を 1 つ選んで返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `seq` | `Sequence[T]` | サンプリング対象の列。 |

**戻り値** — ``seq`` からランダムに選択された 1 つの要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``seq`` が空の場合。 |

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

SplitMix64(0).choice(['x'])  # => 'x'
```

### `SplitMix64.sample_pair`

[SplitMix64 のメソッド](#splitmix64-メソッド) · [ソース](../random.py#L249)

```python
sample_pair(n: int) -> tuple[int, int]
```

range(n) から異なる 2 つの添字をランダムな順で選びます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 添字の個数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が 2 未満の場合、または対応する範囲を超える場合。 |

**時間計算量**

- 固定幅整数の場合は期待 ``O(1)``。

**使用例**

```python
from cplib.heuristic import SplitMix64

i, j = SplitMix64(0).sample_pair(5)
0 <= i < 5 and 0 <= j < 5 and i != j  # => True
```

### `SplitMix64.bernoulli`

[SplitMix64 のメソッド](#splitmix64-メソッド) · [ソース](../random.py#L273)

```python
bernoulli(p: float) -> bool
```

浮動小数点の乱数を 1 回生成し、確率 p で True を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `float` | [0, 1] の範囲の成功確率。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | p が [0, 1] の範囲外または NaN の場合。 |

**時間計算量** — O(1)

### `SplitMix64.shuffle`

[SplitMix64 のメソッド](#splitmix64-メソッド) · [ソース](../random.py#L289)

```python
shuffle(seq: MutableSequence[T]) -> None
```

可変列をその場でシャッフルします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `seq` | `MutableSequence[T]` | 並べ替え対象の可変列。 |

**戻り値** — ``None``。``seq`` はその場で変更されます。

**時間計算量**

- ``O(n)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

values = [1, 2, 3]
SplitMix64(0).shuffle(values)
sorted(values)  # => [1, 2, 3]
```

## `XorShift`

[メソッド](#xorshift-メソッド) · [ソース](../random.py#L369)

xorshift128+ 擬似乱数生成器。

```python
XorShift(seed: int = 0)
```

xorshift128+ 乱数生成器を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `seed` | `int` | 初期シード値。この値は 2 つの 64 ビット状態に展開されます。 |

**構築時間**

- ``O(1)``

**構築時の空間計算量**

- ``O(1)``

**初期化の例**

```python
from cplib.heuristic import XorShift

rng = XorShift(7)
isinstance(rng.next_uint64(), int)  # => True
```

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import XorShift

rng = XorShift(0)
rng.choice([7])  # => 7
```

### `XorShift` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`next_uint64`](#xorshiftnext_uint64) | 次の 64 ビット符号なし整数を返します。 | ``O(1)`` |
| [`random`](#xorshiftrandom) | ``[0.0, 1.0)`` の範囲の浮動小数点数を返します。 | ``O(1)`` |
| [`randbits`](#xorshiftrandbits) | 最大 ``k`` ビットの非負整数をランダムに生成して返します。 | O(1 + k) 回のビット演算。乱数生成器を ceil(k / 64) ステップ進めます。 |
| [`randrange`](#xorshiftrandrange) | 指定した数値範囲から 1 つの値を一様に選んで返します。 | 固定幅整数の場合は期待 ``O(1)``。 |
| [`randint`](#xorshiftrandint) | ``[a, b]`` の範囲内で一様にランダムに選ばれた整数を返します。 | 固定幅整数の場合は期待 ``O(1)``。 |
| [`choice`](#xorshiftchoice) | 空でない列から、すべての添字が同じ確率になるように要素を 1 つ選んで返します。 | ``O(1)`` |
| [`sample_pair`](#xorshiftsample_pair) | range(n) から異なる 2 つの添字をランダムな順で選びます。 | 固定幅整数の場合は期待 ``O(1)``。 |
| [`bernoulli`](#xorshiftbernoulli) | 浮動小数点の乱数を 1 回生成し、確率 p で True を返します。 | O(1) |
| [`shuffle`](#xorshiftshuffle) | 可変列をその場でシャッフルします。 | ``O(n)`` |

### `XorShift.next_uint64`

[XorShift のメソッド](#xorshift-メソッド) · [ソース](../random.py#L42)

```python
next_uint64() -> int
```

次の 64 ビット符号なし整数を返します。

**戻り値** — 範囲 ``[0, 2**64)`` 内の値。

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(0).next_uint64()
0 <= value < 2**64  # => True
```

### `XorShift.random`

[XorShift のメソッド](#xorshift-メソッド) · [ソース](../random.py#L63)

```python
random() -> float
```

``[0.0, 1.0)`` の範囲の浮動小数点数を返します。

次に生成する 64 ビットの値の上位 53 ビットを使います。

**戻り値** — ``[0.0, 1.0)`` の範囲の擬似乱数浮動小数点数。

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(1).random()
0.0 <= value < 1.0  # => True
```

### `XorShift.randbits`

[XorShift のメソッド](#xorshift-メソッド) · [ソース](../random.py#L86)

```python
randbits(k: int) -> int
```

最大 ``k`` ビットの非負整数をランダムに生成して返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `int` | 生成する乱数のビット数。 |

**戻り値**

``[0, 2**k)`` 内の整数。生成した 64 ビットの値を順に下位ビットから上位ビットへ詰めていき、余った上位ビットは捨てます。ビット数が 0 の場合は乱数生成器を進めずに 0 を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``k`` が負の場合。 |

**時間計算量** — O(1 + k) 回のビット演算。乱数生成器を ceil(k / 64) ステップ進めます。

**空間計算量** — 結果と一時バイトバッファを含む O(1 + k) ビット。

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(0).randbits(5)
0 <= value < 32  # => True
```

### `XorShift.randrange`

[XorShift のメソッド](#xorshift-メソッド) · [ソース](../random.py#L139)

```python
randrange(start: int, stop: int | None = None, step: int = 1) -> int
```

指定した数値範囲から 1 つの値を一様に選んで返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `start` | `int` | ``stop`` を省略した場合は範囲の終端（含まない）、指定した場合は始点。 |
| `stop` | `int \| None` | 範囲の終端（含まない）。省略可能です。 |
| `step` | `int` | ステップサイズ。負の値も可能ですが、ゼロにすることはできません。 |

**戻り値**

指定した範囲から一様に選んだ整数。端点の大きさに制限はありません。XorShift32 では、選択肢の数は最大 2**32 - 1 個です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 範囲が空の場合、``step`` が 0 の場合、または選択肢の数が乱数生成器の上限を超える場合。 |

**時間計算量**

- 固定幅整数の場合は期待 ``O(1)``。

**空間計算量**

固定幅整数の場合は O(1)。それ以外の場合は、始点・終点・ステップ・範囲サイズのビット長に比例します。

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(0).randrange(3, 10, 2)
value in range(3, 10, 2)  # => True
```

### `XorShift.randint`

[XorShift のメソッド](#xorshift-メソッド) · [ソース](../random.py#L189)

```python
randint(a: int, b: int) -> int
```

``[a, b]`` の範囲内で一様にランダムに選ばれた整数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 下限値。 |
| `b` | `int` | 上限値。 |

**戻り値** — 両端を含む区間 ``[a, b]`` から一様に選んだ整数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``a > b`` の場合、または選択肢の数が乱数生成器の上限を超える場合。 |

**時間計算量**

- 固定幅整数の場合は期待 ``O(1)``。

**空間計算量**

固定幅整数の場合は O(1)。それ以外の場合は、両端のビット長に比例します。

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(0).randint(4, 7)
4 <= value <= 7  # => True
```

### `XorShift.choice`

[XorShift のメソッド](#xorshift-メソッド) · [ソース](../random.py#L221)

```python
choice(seq: Sequence[T]) -> T
```

空でない列から、すべての添字が同じ確率になるように要素を 1 つ選んで返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `seq` | `Sequence[T]` | サンプリング対象の列。 |

**戻り値** — ``seq`` からランダムに選択された 1 つの要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``seq`` が空の場合。 |

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

SplitMix64(0).choice(['x'])  # => 'x'
```

### `XorShift.sample_pair`

[XorShift のメソッド](#xorshift-メソッド) · [ソース](../random.py#L249)

```python
sample_pair(n: int) -> tuple[int, int]
```

range(n) から異なる 2 つの添字をランダムな順で選びます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 添字の個数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が 2 未満の場合、または対応する範囲を超える場合。 |

**時間計算量**

- 固定幅整数の場合は期待 ``O(1)``。

**使用例**

```python
from cplib.heuristic import SplitMix64

i, j = SplitMix64(0).sample_pair(5)
0 <= i < 5 and 0 <= j < 5 and i != j  # => True
```

### `XorShift.bernoulli`

[XorShift のメソッド](#xorshift-メソッド) · [ソース](../random.py#L273)

```python
bernoulli(p: float) -> bool
```

浮動小数点の乱数を 1 回生成し、確率 p で True を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `float` | [0, 1] の範囲の成功確率。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | p が [0, 1] の範囲外または NaN の場合。 |

**時間計算量** — O(1)

### `XorShift.shuffle`

[XorShift のメソッド](#xorshift-メソッド) · [ソース](../random.py#L289)

```python
shuffle(seq: MutableSequence[T]) -> None
```

可変列をその場でシャッフルします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `seq` | `MutableSequence[T]` | 並べ替え対象の可変列。 |

**戻り値** — ``None``。``seq`` はその場で変更されます。

**時間計算量**

- ``O(n)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

values = [1, 2, 3]
SplitMix64(0).shuffle(values)
sorted(values)  # => [1, 2, 3]
```

## `XorShift32`

[メソッド](#xorshift32-メソッド) · [ソース](../random.py#L423)

周期が 2**32 - 1 の Marsaglia xorshift32 アルゴリズム。

整数のシードの下位 32 ビットを初期状態に使い、0 なら 1 に置き換えます。実行ごとに異なるシードを使うには ``int.from_bytes(os.urandom(4), "little")`` を渡せます。

``randint`` と ``randrange`` は、最大で 2**32 - 1 個の値を含む範囲をサポートします。より長いビット列の場合、同じ 32 ビット状態からの出力が連結されます。

```python
XorShift32(seed: int = 1)
```

**空間計算量** — ``O(1)``

**使用例**

```python
from cplib.heuristic import XorShift32

rng = XorShift32(1)
[rng.next_uint32() for _ in range(3)]  # => [270369, 67634689, 2647435461]
```

### `XorShift32` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`next_uint32`](#xorshift32next_uint32) | 1 ステップ進めて、新しい状態を [1, 2**32 - 1] の範囲で返します。 | — |
| [`next_uint64`](#xorshift32next_uint64) | 次の 64 ビット符号なし整数を返します。 | ``O(1)`` |
| [`random`](#xorshift32random) | ``[0.0, 1.0)`` の範囲の浮動小数点数を返します。 | ``O(1)`` |
| [`randbits`](#xorshift32randbits) | 最大 ``k`` ビットの非負整数をランダムに生成して返します。 | O(1 + k) 回のビット演算。乱数生成器を ceil(k / 64) ステップ進めます。 |
| [`randrange`](#xorshift32randrange) | 指定した数値範囲から 1 つの値を一様に選んで返します。 | 固定幅整数の場合は期待 ``O(1)``。 |
| [`randint`](#xorshift32randint) | ``[a, b]`` の範囲内で一様にランダムに選ばれた整数を返します。 | 固定幅整数の場合は期待 ``O(1)``。 |
| [`choice`](#xorshift32choice) | 空でない列から、すべての添字が同じ確率になるように要素を 1 つ選んで返します。 | ``O(1)`` |
| [`sample_pair`](#xorshift32sample_pair) | range(n) から異なる 2 つの添字をランダムな順で選びます。 | 固定幅整数の場合は期待 ``O(1)``。 |
| [`bernoulli`](#xorshift32bernoulli) | 浮動小数点の乱数を 1 回生成し、確率 p で True を返します。 | O(1) |
| [`shuffle`](#xorshift32shuffle) | 可変列をその場でシャッフルします。 | ``O(n)`` |

### `XorShift32.next_uint32`

[XorShift32 のメソッド](#xorshift32-メソッド) · [ソース](../random.py#L447)

```python
next_uint32() -> int
```

1 ステップ進めて、新しい状態を [1, 2**32 - 1] の範囲で返します。

### `XorShift32.next_uint64`

[XorShift32 のメソッド](#xorshift32-メソッド) · [ソース](../random.py#L42)

```python
next_uint64() -> int
```

次の 64 ビット符号なし整数を返します。

**戻り値** — 範囲 ``[0, 2**64)`` 内の値。

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(0).next_uint64()
0 <= value < 2**64  # => True
```

### `XorShift32.random`

[XorShift32 のメソッド](#xorshift32-メソッド) · [ソース](../random.py#L63)

```python
random() -> float
```

``[0.0, 1.0)`` の範囲の浮動小数点数を返します。

次に生成する 64 ビットの値の上位 53 ビットを使います。

**戻り値** — ``[0.0, 1.0)`` の範囲の擬似乱数浮動小数点数。

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(1).random()
0.0 <= value < 1.0  # => True
```

### `XorShift32.randbits`

[XorShift32 のメソッド](#xorshift32-メソッド) · [ソース](../random.py#L86)

```python
randbits(k: int) -> int
```

最大 ``k`` ビットの非負整数をランダムに生成して返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `int` | 生成する乱数のビット数。 |

**戻り値**

``[0, 2**k)`` 内の整数。生成した 64 ビットの値を順に下位ビットから上位ビットへ詰めていき、余った上位ビットは捨てます。ビット数が 0 の場合は乱数生成器を進めずに 0 を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``k`` が負の場合。 |

**時間計算量** — O(1 + k) 回のビット演算。乱数生成器を ceil(k / 64) ステップ進めます。

**空間計算量** — 結果と一時バイトバッファを含む O(1 + k) ビット。

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(0).randbits(5)
0 <= value < 32  # => True
```

### `XorShift32.randrange`

[XorShift32 のメソッド](#xorshift32-メソッド) · [ソース](../random.py#L139)

```python
randrange(start: int, stop: int | None = None, step: int = 1) -> int
```

指定した数値範囲から 1 つの値を一様に選んで返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `start` | `int` | ``stop`` を省略した場合は範囲の終端（含まない）、指定した場合は始点。 |
| `stop` | `int \| None` | 範囲の終端（含まない）。省略可能です。 |
| `step` | `int` | ステップサイズ。負の値も可能ですが、ゼロにすることはできません。 |

**戻り値**

指定した範囲から一様に選んだ整数。端点の大きさに制限はありません。XorShift32 では、選択肢の数は最大 2**32 - 1 個です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 範囲が空の場合、``step`` が 0 の場合、または選択肢の数が乱数生成器の上限を超える場合。 |

**時間計算量**

- 固定幅整数の場合は期待 ``O(1)``。

**空間計算量**

固定幅整数の場合は O(1)。それ以外の場合は、始点・終点・ステップ・範囲サイズのビット長に比例します。

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(0).randrange(3, 10, 2)
value in range(3, 10, 2)  # => True
```

### `XorShift32.randint`

[XorShift32 のメソッド](#xorshift32-メソッド) · [ソース](../random.py#L189)

```python
randint(a: int, b: int) -> int
```

``[a, b]`` の範囲内で一様にランダムに選ばれた整数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 下限値。 |
| `b` | `int` | 上限値。 |

**戻り値** — 両端を含む区間 ``[a, b]`` から一様に選んだ整数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``a > b`` の場合、または選択肢の数が乱数生成器の上限を超える場合。 |

**時間計算量**

- 固定幅整数の場合は期待 ``O(1)``。

**空間計算量**

固定幅整数の場合は O(1)。それ以外の場合は、両端のビット長に比例します。

**使用例**

```python
from cplib.heuristic import SplitMix64

value = SplitMix64(0).randint(4, 7)
4 <= value <= 7  # => True
```

### `XorShift32.choice`

[XorShift32 のメソッド](#xorshift32-メソッド) · [ソース](../random.py#L221)

```python
choice(seq: Sequence[T]) -> T
```

空でない列から、すべての添字が同じ確率になるように要素を 1 つ選んで返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `seq` | `Sequence[T]` | サンプリング対象の列。 |

**戻り値** — ``seq`` からランダムに選択された 1 つの要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``seq`` が空の場合。 |

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

SplitMix64(0).choice(['x'])  # => 'x'
```

### `XorShift32.sample_pair`

[XorShift32 のメソッド](#xorshift32-メソッド) · [ソース](../random.py#L249)

```python
sample_pair(n: int) -> tuple[int, int]
```

range(n) から異なる 2 つの添字をランダムな順で選びます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 添字の個数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が 2 未満の場合、または対応する範囲を超える場合。 |

**時間計算量**

- 固定幅整数の場合は期待 ``O(1)``。

**使用例**

```python
from cplib.heuristic import SplitMix64

i, j = SplitMix64(0).sample_pair(5)
0 <= i < 5 and 0 <= j < 5 and i != j  # => True
```

### `XorShift32.bernoulli`

[XorShift32 のメソッド](#xorshift32-メソッド) · [ソース](../random.py#L273)

```python
bernoulli(p: float) -> bool
```

浮動小数点の乱数を 1 回生成し、確率 p で True を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `float` | [0, 1] の範囲の成功確率。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | p が [0, 1] の範囲外または NaN の場合。 |

**時間計算量** — O(1)

### `XorShift32.shuffle`

[XorShift32 のメソッド](#xorshift32-メソッド) · [ソース](../random.py#L289)

```python
shuffle(seq: MutableSequence[T]) -> None
```

可変列をその場でシャッフルします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `seq` | `MutableSequence[T]` | 並べ替え対象の可変列。 |

**戻り値** — ``None``。``seq`` はその場で変更されます。

**時間計算量**

- ``O(n)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import SplitMix64

values = [1, 2, 3]
SplitMix64(0).shuffle(values)
sorted(values)  # => [1, 2, 3]
```
