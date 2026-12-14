<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.wavelet

[English](wavelet.md)

[パッケージガイド](../README.ja.md) · [ソース](../wavelet.py)

[`FullyIndexableDictionary`](#fullyindexabledictionary) · [`WaveletMatrix`](#waveletmatrix)

## `FullyIndexableDictionary`

[メソッド](#fullyindexabledictionary-メソッド) · [ソース](../wavelet.py#L10)

rank/select に対応する、32 ビットブロックに詰めたビットベクトル。

初期状態では全ビットが 0 です。ビットを設定した後、rank や select を使う前に build を呼んでください。access は再構築せずに現在のビットを読み取ります。

```python
FullyIndexableDictionary(size: int)
```

空のビットベクトルを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `size` | `int` | ビット数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | サイズが負の場合。 |

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `size` | 指定可能な位置の数（ビット数）。 |
| `block` | 内部で使用される 32 ビットブロックの数。 |

**計算量の記号** — n は指定可能な位置の数（ビット数）。

**使用例**

```python
from cplib.datastructure import FullyIndexableDictionary

fid = FullyIndexableDictionary(5)
fid.set(1)
fid.build()
fid.rank(5, 1)  # => 1
```

**空間計算量** — O(n)

### `FullyIndexableDictionary` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set`](#fullyindexabledictionaryset) | 位置 ``k`` のビットを ``1`` に設定します。 | O(1) |
| [`build`](#fullyindexabledictionarybuild) | `rank` と `select` のクエリに使う累積個数を計算または再計算します。 | O(n) |
| [`access`](#fullyindexabledictionaryaccess) | 位置 ``k`` のビットを返します。 | O(1) |
| [`rank`](#fullyindexabledictionaryrank) | ``[0, k)`` 内で ``v`` の出現回数を数えます。 | O(1) |
| [`select`](#fullyindexabledictionaryselect) | ``v`` の ``k`` 番目（0 始まり）の出現位置を返します。 | O(log n) |

### `FullyIndexableDictionary.set`

[FullyIndexableDictionary のメソッド](#fullyindexabledictionary-メソッド) · [ソース](../wavelet.py#L73)

```python
set(k: Index) -> None
```

位置 ``k`` のビットを ``1`` に設定します。

ビットを設定した後、rank/select クエリの前に build を呼び出します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `Index` | ビット位置。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | k が [0, size) の範囲外の場合。 |

**時間計算量** — O(1)

### `FullyIndexableDictionary.build`

[FullyIndexableDictionary のメソッド](#fullyindexabledictionary-メソッド) · [ソース](../wavelet.py#L94)

```python
build() -> None
```

`rank` と `select` のクエリに使う累積個数を計算または再計算します。

この操作はビットを変更しません。最後に set を呼んだ後で実行してください。

**戻り値** — なし。

**時間計算量** — O(n)

### `FullyIndexableDictionary.access`

[FullyIndexableDictionary のメソッド](#fullyindexabledictionary-メソッド) · [ソース](../wavelet.py#L109)

```python
access(k: Index) -> Value
```

位置 ``k`` のビットを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `Index` | ビット位置。 |

**戻り値** — 位置 ``k`` のビット値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | k が [0, size) の範囲外の場合。 |

**時間計算量** — O(1)

### `FullyIndexableDictionary.rank`

[FullyIndexableDictionary のメソッド](#fullyindexabledictionary-メソッド) · [ソース](../wavelet.py#L128)

```python
rank(k: Index, v: Value) -> int
```

``[0, k)`` 内で ``v`` の出現回数を数えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `Index` | 接頭辞の終端位置。 |
| `v` | `Value` | ビット値、``0`` または ``1`` のいずれか。 |

**戻り値** — ビット値が ``v`` である ``i < k`` の位置の数。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | k が範囲[0, size]の外にある場合、または v が 0 でも 1 でもない場合。 |

**時間計算量** — O(1)

### `FullyIndexableDictionary.select`

[FullyIndexableDictionary のメソッド](#fullyindexabledictionary-メソッド) · [ソース](../wavelet.py#L150)

```python
select(k: Index, v: Value) -> int
```

``v`` の ``k`` 番目（0 始まり）の出現位置を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `Index` | 0 始まりの出現番号。 |
| `v` | `Value` | ビット値、``0`` または ``1`` のいずれか。 |

**戻り値**

``v`` の ``k`` 番目（0 始まり）の出現位置。該当する位置がない場合、または k が負の場合は ``-1``。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | v が 0 でも 1 でもない場合。 |

**時間計算量** — O(log n)

## `WaveletMatrix`

[メソッド](#waveletmatrix-メソッド) · [ソース](../wavelet.py#L180) · [Library Checker · range_kth_smallest](../../../test/library_checker/range_kth_smallest.test.py) · [Library Checker · static_range_count_distinct](../../../test/library_checker/static_range_count_distinct.test.py) · [Library Checker · static_range_frequency](../../../test/library_checker/static_range_frequency.test.py) · [Library Checker · static_range_sum_with_upper_bound.wm](../../../test/library_checker/static_range_sum_with_upper_bound.wm.test.py)

静的整数列用のウェーブレット行列。

`0` 以上 `2**log` 未満の整数からなる固定配列を扱います。指定位置の値、指定した値の出現回数や出現位置、区間内で k 番目に小さい値、しきい値未満の要素の個数や和を求められます。検索する値としきい値は配列の値域外でも構いません。初期化直後は空で、`build` を呼ぶたびに配列全体を置き換えます。計算量は、整数演算 1 回にかかる時間を定数として評価しています。

```python
WaveletMatrix(log: int = 32)
```

空のウェーブレット行列を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `log` | `int` | 非負のビット幅。値は [0, 2**log) の範囲内である必要があります（log=0 の場合はゼロのみが許容されます）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | log が負の場合。 |

**構築時間** — O(log V)

| 属性 | 説明 |
| --- | --- |
| `size` | 保存された列の長さ。 |
| `log` | 処理済みのビット桁数。 |

**計算量の記号**

n は格納列長、V は値域サイズ 2**log。以下の計算量では、ゼロビットの値域も含め ``log V = max(1, self.log)`` とします。

**空間計算量** — O(n log V)

**使用例**

```python
from cplib.datastructure import WaveletMatrix

wm = WaveletMatrix(log=3)  # Values in [0, 8).
wm.build([5, 1, 5, 2])
wm.rank(5, 4), wm.select(5, 1)  # => (2, 2)
wm.quantile(0, 4, 1)  # Second smallest.  => 2
wm.range_freq_lt(0, 4, 3), wm.range_sum_lt(0, 4, 3)  # => (2, 3)
```

### `WaveletMatrix` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#waveletmatrixbuild) | 入力を変更せず、``arr`` から行列を構築または置き換えます。 | O(n log V) |
| [`access`](#waveletmatrixaccess) | 位置 ``k`` の値を返します。 | O(log V) |
| [`rank`](#waveletmatrixrank) | ``[0, r)`` 内での ``x`` の出現回数を数えます。 | O(log V) |
| [`select`](#waveletmatrixselect) | ``x`` の ``k`` 番目（0 始まり）の出現位置を返します。 | O(log V log n) |
| [`range_freq`](#waveletmatrixrange_freq) | ``[l, r)`` 内での ``x`` の出現回数を数えます。 | O(log V) |
| [`range_freq_lt`](#waveletmatrixrange_freq_lt) | ``[l, r)`` にある ``x`` 未満の要素の個数を返します。 | O(log V) |
| [`range_sum_lt`](#waveletmatrixrange_sum_lt) | ``[l, r)`` にある ``x`` 未満の要素の和を返します。 | O(log V) |
| [`quantile`](#waveletmatrixquantile) | ``[l, r)`` を昇順に並べたときの ``k`` 番目（0 始まり）の値を返します。 | O(log V) |

### `WaveletMatrix.build`

[WaveletMatrix のメソッド](#waveletmatrix-メソッド) · [ソース](../wavelet.py#L238)

```python
build(arr: list[Value]) -> None
```

入力を変更せず、``arr`` から行列を構築または置き換えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[Value]` | 各要素 value が 0 <= value < 2**log を満たす整数列。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 値が範囲 [0, 2**log) の外にある場合、古い行列はそのまま保持されます。 |

**時間計算量** — O(n log V)

### `WaveletMatrix.access`

[WaveletMatrix のメソッド](#waveletmatrix-メソッド) · [ソース](../wavelet.py#L282)

```python
access(k: Index) -> Value
```

位置 ``k`` の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `Index` | 数列内の添字。 |

**戻り値** — ``k`` に格納された値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | k が [0, size) の範囲外の場合。 |

**時間計算量** — O(log V)

### `WaveletMatrix.rank`

[WaveletMatrix のメソッド](#waveletmatrix-メソッド) · [ソース](../wavelet.py#L310)

```python
rank(x: Value, r: Index) -> int
```

``[0, r)`` 内での ``x`` の出現回数を数えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `Value` | 調べる値。 |
| `r` | `Index` | 接頭辞の終端位置。 |

**戻り値**

``[0, r)`` 内の ``x`` の出現数。[0, 2**log) の範囲外なら 0。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | r が [0, size] の範囲外の場合。 |

**時間計算量** — O(log V)

### `WaveletMatrix.select`

[WaveletMatrix のメソッド](#waveletmatrix-メソッド) · [ソース](../wavelet.py#L341)

```python
select(x: Value, k: Index) -> int
```

``x`` の ``k`` 番目（0 始まり）の出現位置を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `Value` | 調べる値。 |
| `k` | `Index` | 0 始まりの出現番号。 |

**戻り値**

``x`` の ``k`` 番目（0 始まり）の出現位置。該当する位置がない場合、k が負の場合、または x が [0, 2**log) の範囲外の場合は ``-1``。

**時間計算量** — O(log V log n)

### `WaveletMatrix.range_freq`

[WaveletMatrix のメソッド](#waveletmatrix-メソッド) · [ソース](../wavelet.py#L377)

```python
range_freq(l: Index, r: Index, x: Value) -> int
```

``[l, r)`` 内での ``x`` の出現回数を数えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `Index` | 区間の左端の添字。 |
| `r` | `Index` | 区間の右端の添字（含まない）。 |
| `x` | `Value` | 出現回数を調べる値。 |

**戻り値**

``[l, r)`` 内の ``x`` の出現数。[0, 2**log) の範囲外なら 0。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= size が成立しない場合。 |

**時間計算量** — O(log V)

### `WaveletMatrix.range_freq_lt`

[WaveletMatrix のメソッド](#waveletmatrix-メソッド) · [ソース](../wavelet.py#L408)

```python
range_freq_lt(l: Index, r: Index, x: Value) -> int
```

``[l, r)`` にある ``x`` 未満の要素の個数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `Index` | 区間の左端の添字。 |
| `r` | `Index` | 区間の右端の添字（含まない）。 |
| `x` | `Value` | しきい値（この値は含まない）。格納範囲外の値も含め、任意の整数を指定できます。 |

**戻り値** — ``[l, r)`` の範囲内で ``x`` より小さい値の個数。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= size が成立しない場合。 |

**時間計算量** — O(log V)

### `WaveletMatrix.range_sum_lt`

[WaveletMatrix のメソッド](#waveletmatrix-メソッド) · [ソース](../wavelet.py#L442)

```python
range_sum_lt(l: Index, r: Index, x: Value) -> Value
```

``[l, r)`` にある ``x`` 未満の要素の和を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `Index` | 区間の左端の添字。 |
| `r` | `Index` | 区間の右端の添字（含まない）。 |
| `x` | `Value` | しきい値（この値は含まない）。格納範囲外の値も含め、任意の整数を指定できます。 |

**戻り値** — ``[l, r)`` にある ``x`` 未満の要素の和。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= size が成立しない場合。 |

**時間計算量** — O(log V)

### `WaveletMatrix.quantile`

[WaveletMatrix のメソッド](#waveletmatrix-メソッド) · [ソース](../wavelet.py#L477)

```python
quantile(l: Index, r: Index, k: Index) -> Value
```

``[l, r)`` を昇順に並べたときの ``k`` 番目（0 始まり）の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `Index` | 区間の左端の添字。 |
| `r` | `Index` | 区間の右端の添字（含まない）。 |
| `k` | `Index` | 0 始まりの順位。 |

**戻り値** — ``[l, r)`` を昇順に並べたときの ``k`` 番目（0 始まり）の値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= size が成立しない場合、または k が [0, r-l) の範囲外である場合。 |

**時間計算量** — O(log V)
