<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.polynomial_map

[English](polynomial_map.md)

[パッケージガイド](../README.ja.md) · [ソース](../polynomial_map.py)

[`ExpansionLimit`](#expansionlimit) · [`PolynomialMap`](#polynomialmap) · [`LiftedMap`](#liftedmap) · [`PolynomialAction`](#polynomialaction) · [`PolynomialRange`](#polynomialrange) · [`StateOrbit`](#stateorbit)

## `ExpansionLimit`

[ソース](../polynomial_map.py#L20)

多項式の展開が項数、次数、次元のいずれかの上限を超えたときの例外です。

項の切り捨ては行いません。基底の選び方を変えたり上限を大きくしたりすると成功する場合があります。

```python
class ExpansionLimit
```

**空間計算量** — O(1)

## `PolynomialMap`

[メソッド](#polynomialmap-メソッド) · [ソース](../polynomial_map.py#L30)

法 mod で n 個の変数を同時に更新する多項式写像です。

副作用のない関数に n 個の状態変数と、その後にパラメータを渡します。整数定数、加減乗算、非負整数乗を使って、各座標の式を順に返してください。n = 1 なら式を一つだけ返すこともできます。全ての式は更新前の状態を参照します。比較や値に応じた分岐は使えません。

```python
PolynomialMap(
    n: int,
    update: Callable[..., int | Iterable[int]],
    mod: int = 998244353,
    *,
    parameters: int = 0,
    max_terms: int = 2048,
)
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 変数の個数。正の整数を指定します。 |
| `update` | `Callable[..., int \| Iterable[int]]` | 変数の順に更新式を返すコールバック。 |
| `mod` | `int` | この写像で使う 2 以上の整数の法。 |
| `parameters` | `int` | 各ステップで追加する引数の個数。 |
| `max_terms` | `int` | 中間計算の各多項式で許す非零項数の上限。正の整数を指定します。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 上限や出力の長さが不正な場合、または指数が負の場合。 |
| `ExpansionLimit` | 多項式の項数が max_terms を超えた場合。 |

**空間計算量** — パラメータ数を p、保存する項の総数を T として O((n + p)(n + T))。

**使用例**

```python
from cplib.mathematics import PolynomialMap

f = PolynomialMap(2, lambda x, s: (x + 1, s + x**2))
f([3, 5])  # => [4, 14]
f.linearize().pow_vec(10, [1, 0])  # => [11, 385]
```

### `PolynomialMap` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`linearize`](#polynomialmaplinearize) | φ(F(v)) = M φ(v) を満たす基底 φ と行列 M を求めます。 | linearize_many に 1 個の写像を渡した場合と同じです。 |
| [`linearize_many`](#polynomialmaplinearize_many) | 複数の更新式を共通の基底で行列化し、入力順に返します。 | 写像数を r、基底の要素数を D、出力数を q、各多項式の項数の上限を T とすると、多項式への代入が r D 回、消去に O((r D + q)(D+1) n T) かかります。展開済み多項式どうしの乗算は O(n T²) です。 |
| [`compile_action`](#polynomialmapcompile_action) | 更新パラメータの全ての値に共通する基底を構築します。 | `linearize` と同様で、パラメータの単項式ごとに消去を行います。 |
| [`orbit`](#polynomialmaporbit) | v から固定の更新を繰り返し、法を取った状態ベクトル全体が一致するまでたどります。 | 異なる状態ごとに、更新式の評価 1 回と記録のための期待 O(n) 時間。 |
| [`__call__`](#polynomialmap__call__) | 有限次元の行列化ができない場合も、v を 1 回更新して返します。 | パラメータ数を p、次数が d 以下の項の総数を T として O((n+p)(1 + T log(d+2)))。 |

### `PolynomialMap.linearize`

[PolynomialMap のメソッド](#polynomialmap-メソッド) · [ソース](../polynomial_map.py#L213)

```python
linearize(
    *,
    outputs: Callable[..., int | Iterable[int]] | None = None,
    outputs_only: bool = False,
    max_degree: int = 8,
    max_dimension: int = 64,
    span: bool = False,
    reduce_powers: bool = False,
) -> LiftedMap
```

φ(F(v)) = M φ(v) を満たす基底 φ と行列 M を求めます。

選んだ座標と出力を基に、基底の各要素へ更新式を代入し、新しい単項式が不要になるまで基底を拡張します。係数の恒等式を使うためサンプルは不要です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `outputs` | `Callable[..., int \| Iterable[int]] \| None` | 状態から読み出す多項式。既定では状態そのものです。 |
| `outputs_only` | `bool` | 指定した出力だけを基に構築を始めます。元の状態の読み出しは無効になります。 |
| `max_degree` | `int` | 代入と、指定した場合は指数の簡約を行った後の全次数の上限。 |
| `max_dimension` | `int` | 基底の要素数の上限。 |
| `span` | `bool` | 素数を法とし、既存の基底で表せる部分を消去した後に残る独立な多項式を 1 個ずつ追加します。 |
| `reduce_powers` | `bool` | 位数 p の素体上の関数として xᵖ = x を使います。 |

| 例外 | 説明 |
| --- | --- |
| `ExpansionLimit` | 項数、次数、次元のいずれかの上限を超えた場合。 |
| `ValueError` | パラメータ付きの更新を渡した場合、出力や上限の指定が不正な場合、または合成数を法として素体専用の機能を指定した場合。 |

**時間計算量** — linearize_many に 1 個の写像を渡した場合と同じです。

**使用例**

```python
from cplib.mathematics import PolynomialMap

fib = PolynomialMap(2, lambda a, b: (b, a+b))
sums = fib.linearize(outputs=lambda a, b: (a**2, a**3), outputs_only=True)
sums.sum_outputs(10, [0, 1])  # => [1870, 51436]
f = PolynomialMap(2, lambda x, y: (x + (x-y)**2, y + (x-y)**2))
plan = f.linearize(span=True)
plan.matrix.shape, plan.pow_vec(10, [5, 2])  # => ((3, 3), [95, 92])
g = PolynomialMap(1, lambda x: x**2 + 1, mod=5)
g.linearize(reduce_powers=True).pow_vec(10**18, [0])  # => [1]
```

### `PolynomialMap.linearize_many`

[PolynomialMap のメソッド](#polynomialmap-メソッド) · [ソース](../polynomial_map.py#L256)

```python
PolynomialMap.linearize_many(
    maps: Sequence[PolynomialMap],
    *,
    outputs: Callable[..., int | Iterable[int]] | None = None,
    outputs_only: bool = False,
    max_degree: int = 8,
    max_dimension: int = 64,
    span: bool = False,
    reduce_powers: bool = False,
) -> list[LiftedMap]
```

複数の更新式を共通の基底で行列化し、入力順に返します。

次元と法が一致する、パラメータのない写像を渡します。オプションと上限は `linearize` と同様です。代入時の項数の上限には各写像の設定を使います。行列は `then` で合成できます。

**時間計算量**

写像数を r、基底の要素数を D、出力数を q、各多項式の項数の上限を T とすると、多項式への代入が r D 回、消去に O((r D + q)(D+1) n T) かかります。展開済み多項式どうしの乗算は O(n T²) です。

**使用例**

```python
from cplib.mathematics import PolynomialMap

inc = PolynomialMap(2, lambda x, s: (x+1, s))
add = PolynomialMap(2, lambda x, s: (x, s+x*x))
a, b = PolynomialMap.linearize_many([inc, add])
a.matrix.then(b.matrix).matvec(a.lift([2, 0]))[:2]  # => [3, 9]
```

### `PolynomialMap.compile_action`

[PolynomialMap のメソッド](#polynomialmap-メソッド) · [ソース](../polynomial_map.py#L285)

```python
compile_action(
    *,
    outputs: Callable[..., int | Iterable[int]] | None = None,
    outputs_only: bool = False,
    max_degree: int = 8,
    max_dimension: int = 64,
    span: bool = False,
    reduce_powers: bool = False,
) -> PolynomialAction
```

更新パラメータの全ての値に共通する基底を構築します。

出力は状態だけに依存します。基底を拡張する前にパラメータのべきと状態変数のべきを分離します。`max_degree` は状態変数の次数だけを制限します。その他の指定は `linearize` と同様です。

**時間計算量** — `linearize` と同様で、パラメータの単項式ごとに消去を行います。

**使用例**

```python
from cplib.mathematics import PolynomialMap

f = PolynomialMap(2, lambda a, b, u, v: (a+u, b+v), parameters=2)
action = f.compile_action(outputs=lambda a, b: a*b, outputs_only=True)
action.bind([1, 2]).pow_outputs(3, [2, 4])  # => [50]
```

### `PolynomialMap.orbit`

[PolynomialMap のメソッド](#polynomialmap-メソッド) · [ソース](../polynomial_map.py#L404)

```python
orbit(v: Sequence[int], *, max_states: int = 100000) -> StateOrbit
```

v から固定の更新を繰り返し、法を取った状態ベクトル全体が一致するまでたどります。

軌道上の剰余を整数のまま合計できます。パラメータ付きの更新を使うときは、パラメータを固定した関数を `StateOrbit` に直接渡してください。

**時間計算量** — 異なる状態ごとに、更新式の評価 1 回と記録のための期待 O(n) 時間。

**使用例**

```python
from cplib.mathematics import PolynomialMap

orbit = PolynomialMap(1, lambda x: x*x, 1001).orbit([2])
orbit.sum_vec(6)  # => [1369]
```

### `PolynomialMap.__call__`

[PolynomialMap のメソッド](#polynomialmap-メソッド) · [ソース](../polynomial_map.py#L184)

```python
__call__(v: Sequence[int], parameters: Sequence[int] = ()) -> list[int]
```

有限次元の行列化ができない場合も、v を 1 回更新して返します。

**時間計算量** — パラメータ数を p、次数が d 以下の項の総数を T として O((n+p)(1 + T log(d+2)))。

## `LiftedMap`

[メソッド](#liftedmap-メソッド) · [ソース](../polynomial_map.py#L424)

PolynomialMap.linearize が返す厳密な行列表現です。

読み取り専用の `basis` では、各座標の多項式を指数のタプルから係数への対応で表します。`outputs_only` が無効なら、先頭 n 成分が元の状態です。`output_matrix` は指定した出力を読み出す行列です。利用中は行列の要素と、この遷移専用の法を変更しないでください。

```python
LiftedMap(
    n: int,
    matrix: MatrixMod,
    basis: tuple[Mapping[tuple[int, ...], int], ...],
    lift: Callable[[Sequence[int]], list[int]],
    output_matrix: MatrixMod | None = None,
    outputs_only: bool = False,
)
```

**空間計算量** — 次元を D、出力数を q、基底全体の項数を T として O(D² + q D + n T)。

### `LiftedMap` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`lift`](#liftedmaplift) | 各基底要素を v で評価し、全成分を写像の法で正規化します。 | 次数が最大 d で項数の合計が T のとき O(n + n T log(d+2))。 |
| [`pow_vec`](#liftedmappow_vec) | k 回更新した後の元の変数の値を返します。k は非負整数です。 | lift の計算量と、D 次の MatrixMod.pow_vec の計算量の和です。 |
| [`sum_vec`](#liftedmapsum_vec) | 時刻 0 から k−1 までの元の状態の和を返します。 | lift の計算量に O(D³ log(k+1) + D²) を加えたものです。 |
| [`pow_outputs`](#liftedmappow_outputs) | 時刻 0 の状態を v として、時刻 k の出力を評価します。 | 出力数を q として、`lift` と `MatrixMod.pow_vec` の計算量に加えて O(q(D+1))。 |
| [`sum_outputs`](#liftedmapsum_outputs) | 時刻 0 から k−1 までの各出力の和を、写像の法で計算します。 | 長さを一つだけ指定した `sum_outputs_many` と同じです。 |
| [`pow_outputs_many`](#liftedmappow_outputs_many) | 行列の二乗計算を共有して、複数の時刻の出力を入力順に求めます。 | 時刻の個数を Q として、`lift` と `MatrixMod.pow_vec_many` の計算量に加えて O(Q q (D+1))。 |
| [`sum_outputs_many`](#liftedmapsum_outputs_many) | 行列の二乗計算を共有して、先頭から指定した長さまでの出力の和を入力順に求めます。 | 長さの個数を Q として、`lift` と `MatrixMod.sum_vec_many` の計算量に加えて O(Q q (D+1))。 |
| [`weighted_sum`](#liftedmapweighted_sum) | 共通の基底と出力行列を使う遷移を、必要に応じて重みを付けて法の下で合計します。 | 遷移数を r として O(r D²)。 |

### `LiftedMap.lift`

[LiftedMap のメソッド](#liftedmap-メソッド) · [ソース](../polynomial_map.py#L452)

```python
lift(v: Sequence[int]) -> list[int]
```

各基底要素を v で評価し、全成分を写像の法で正規化します。

**時間計算量** — 次数が最大 d で項数の合計が T のとき O(n + n T log(d+2))。

### `LiftedMap.pow_vec`

[LiftedMap のメソッド](#liftedmap-メソッド) · [ソース](../polynomial_map.py#L460)

```python
pow_vec(k: int, v: Sequence[int]) -> list[int]
```

k 回更新した後の元の変数の値を返します。k は非負整数です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | `outputs_only=True` で構築した場合。 |

**時間計算量** — lift の計算量と、D 次の MatrixMod.pow_vec の計算量の和です。

### `LiftedMap.sum_vec`

[LiftedMap のメソッド](#liftedmap-メソッド) · [ソース](../polynomial_map.py#L473)

```python
sum_vec(k: int, v: Sequence[int]) -> list[int]
```

時刻 0 から k−1 までの元の状態の和を返します。空の和は零ベクトルです。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | `outputs_only=True` で構築した場合。 |

**時間計算量** — lift の計算量に O(D³ log(k+1) + D²) を加えたものです。

**使用例**

```python
from cplib.mathematics import PolynomialMap

plan = PolynomialMap(1, lambda x: x+1, mod=1000).linearize()
plan.sum_vec(10, [1])  # => [55]
```

### `LiftedMap.pow_outputs`

[LiftedMap のメソッド](#liftedmap-メソッド) · [ソース](../polynomial_map.py#L491)

```python
pow_outputs(k: int, v: Sequence[int]) -> list[int]
```

時刻 0 の状態を v として、時刻 k の出力を評価します。

**時間計算量** — 出力数を q として、`lift` と `MatrixMod.pow_vec` の計算量に加えて O(q(D+1))。

### `LiftedMap.sum_outputs`

[LiftedMap のメソッド](#liftedmap-メソッド) · [ソース](../polynomial_map.py#L499)

```python
sum_outputs(k: int, v: Sequence[int]) -> list[int]
```

時刻 0 から k−1 までの各出力の和を、写像の法で計算します。

**時間計算量** — 長さを一つだけ指定した `sum_outputs_many` と同じです。

### `LiftedMap.pow_outputs_many`

[LiftedMap のメソッド](#liftedmap-メソッド) · [ソース](../polynomial_map.py#L507)

```python
pow_outputs_many(exponents: Iterable[int], v: Sequence[int]) -> list[list[int]]
```

行列の二乗計算を共有して、複数の時刻の出力を入力順に求めます。

**時間計算量** — 時刻の個数を Q として、`lift` と `MatrixMod.pow_vec_many` の計算量に加えて O(Q q (D+1))。

### `LiftedMap.sum_outputs_many`

[LiftedMap のメソッド](#liftedmap-メソッド) · [ソース](../polynomial_map.py#L515)

```python
sum_outputs_many(lengths: Iterable[int], v: Sequence[int]) -> list[list[int]]
```

行列の二乗計算を共有して、先頭から指定した長さまでの出力の和を入力順に求めます。

**時間計算量** — 長さの個数を Q として、`lift` と `MatrixMod.sum_vec_many` の計算量に加えて O(Q q (D+1))。

**使用例**

```python
from cplib.mathematics import PolynomialMap

plan = PolynomialMap(1, lambda x: x+1).linearize(outputs=lambda x: x**2)
plan.sum_outputs_many([3, 0, 2], [1])  # => [[14], [0], [5]]
```

### `LiftedMap.weighted_sum`

[LiftedMap のメソッド](#liftedmap-メソッド) · [ソース](../polynomial_map.py#L529)

```python
LiftedMap.weighted_sum(plans: Sequence[LiftedMap], weights: Sequence[int] | None = None) -> LiftedMap
```

共通の基底と出力行列を使う遷移を、必要に応じて重みを付けて法の下で合計します。

各ステップで独立に分岐します。得られた行列のべきは、経路上の重みの積を掛けて全経路の状態と出力を合計します。初期状態の候補を足す前に、それぞれに `lift` を適用してください。既定の重みは全て 1 です。確率を渡す場合は、指定した法での値に変換してください。

**時間計算量** — 遷移数を r として O(r D²)。

**使用例**

```python
from cplib.mathematics import LiftedMap, PolynomialMap

a, b = PolynomialMap.linearize_many(
    [PolynomialMap(1, lambda x: x), PolynomialMap(1, lambda x: x+1)],
    outputs=lambda x: x**2)
LiftedMap.weighted_sum([a, b]).pow_outputs(2, [0])  # => [6]
```

## `PolynomialAction`

[メソッド](#polynomialaction-メソッド) · [ソース](../polynomial_map.py#L558)

`PolynomialMap.compile_action` が返す、パラメータ付きの行列族です。

各係数はパラメータの多項式です。どの値を固定した場合も、状態の基底と出力行列を共有します。

```python
PolynomialAction(
    n: int,
    parameters: int,
    basis: tuple[Mapping[tuple[int, ...], int], ...],
    lift: Callable[[Sequence[int]], list[int]],
    rows: list[_Row],
    output_matrix: MatrixMod,
    outputs_only: bool,
)
```

**空間計算量**

基底の項数を T、出力数を q、次元を D、パラメータ数を p、行列成分の項数を E として O(n T + q (D+1) + (p+1) E)。

### `PolynomialAction` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`lift`](#polynomialactionlift) | 共通の基底を v で評価します。 | `LiftedMap.lift` と同じです。 |
| [`bind`](#polynomialactionbind) | パラメータを固定し、同じ更新を任意の回数繰り返せるようにします。 | O(D² + E) に加えて、異なるパラメータの単項式を評価する時間。 |
| [`apply_lifted`](#polynomialactionapply_lifted) | 基底の評価ベクトル、またはそのようなベクトルの和に更新を 1 回適用します。 | O(D + E) に加えて、異なるパラメータの単項式を評価する時間。 |
| [`segment_tree`](#polynomialactionsegment_tree) | 区間更新と出力の区間和に対応する遅延セグメント木を構築します。 | O(N(D+1)) に加えて、各要素に `lift` を 1 回ずつ適用する時間。 |

### `PolynomialAction.lift`

[PolynomialAction のメソッド](#polynomialaction-メソッド) · [ソース](../polynomial_map.py#L608)

```python
lift(v: Sequence[int]) -> list[int]
```

共通の基底を v で評価します。

**時間計算量** — `LiftedMap.lift` と同じです。

### `PolynomialAction.bind`

[PolynomialAction のメソッド](#polynomialaction-メソッド) · [ソース](../polynomial_map.py#L616)

```python
bind(parameters: Sequence[int]) -> LiftedMap
```

パラメータを固定し、同じ更新を任意の回数繰り返せるようにします。

**時間計算量** — O(D² + E) に加えて、異なるパラメータの単項式を評価する時間。

### `PolynomialAction.apply_lifted`

[PolynomialAction のメソッド](#polynomialaction-メソッド) · [ソース](../polynomial_map.py#L630)

```python
apply_lifted(parameters: Sequence[int], state: Sequence[int]) -> list[int]
```

基底の評価ベクトル、またはそのようなベクトルの和に更新を 1 回適用します。

**時間計算量** — O(D + E) に加えて、異なるパラメータの単項式を評価する時間。

### `PolynomialAction.segment_tree`

[PolynomialAction のメソッド](#polynomialaction-メソッド) · [ソース](../polynomial_map.py#L676)

```python
segment_tree(
    values: Sequence[Sequence[int]],
    *,
    composition: Callable[[tuple[int, ...], tuple[int, ...]], Sequence[int]] | None = None,
) -> PolynomialRange
```

区間更新と出力の区間和に対応する遅延セグメント木を構築します。

既定では行列を遅延タグに使います。合成しても同じ形式で表せる更新なら、副作用のない関数 `composition(new, old)` に、old の後に new を適用するのと同じパラメータを返させることができます。パラメータは写像の法で正規化します。合成則の正しさは呼び出し側で保証してください。

**時間計算量** — O(N(D+1)) に加えて、各要素に `lift` を 1 回ずつ適用する時間。

**使用例**

```python
from cplib.mathematics import PolynomialMap

f = PolynomialMap(2, lambda a, b, u, v: (a+u, b+v), parameters=2)
action = f.compile_action(outputs=lambda a, b: a*b, outputs_only=True)
tree = action.segment_tree([(1, 3), (2, 4)])
tree.range_apply(0, 2, (1, 0))
tree.prod(0, 2)  # => [18]
```

## `PolynomialRange`

[メソッド](#polynomialrange-メソッド) · [ソース](../polynomial_map.py#L743)

各区間に基底の評価ベクトルの和を保持する遅延セグメント木です。

`PolynomialAction.segment_tree` で構築します。添字は 0 始まりで区間は半開区間です。基底に定数 1 があれば、その区間和が区間長になります。

```python
PolynomialRange(
    action: PolynomialAction,
    tree: LazySegmentTree[list[int], _Tag],
    tag_for: Callable[[Sequence[int]], _Tag],
)
```

**空間計算量** — 行列を保持する場合は O(N(D²+1))、パラメータを保持する場合は O(N(D+p+1))。

### `PolynomialRange` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`range_apply`](#polynomialrangerange_apply) | 区間 [l, r) の全要素に同じパラメータで更新を適用します。 | 既定ではパラメータを固定する計算に加えて O(D³ log(N+2))。パラメータを保持する場合は、更新の適用、区間の併合、パラメータの合成がそれぞれ O(log(N+2)) 回です。 |
| [`prod`](#polynomialrangeprod) | 区間 [l, r) の各出力の和を指定した法で返します。 | 遅延セグメント木の内部操作 O(log(N+2)) 回と出力への射影 1 回。 |
| [`set`](#polynomialrangeset) | 位置 i の元の状態を置き換えます。 | `lift` 1 回と遅延セグメント木の内部操作 O(log(N+2)) 回。 |

### `PolynomialRange.range_apply`

[PolynomialRange のメソッド](#polynomialrange-メソッド) · [ソース](../polynomial_map.py#L759)

```python
range_apply(l: int, r: int, parameters: Sequence[int]) -> None
```

区間 [l, r) の全要素に同じパラメータで更新を適用します。

**時間計算量**

既定ではパラメータを固定する計算に加えて O(D³ log(N+2))。パラメータを保持する場合は、更新の適用、区間の併合、パラメータの合成がそれぞれ O(log(N+2)) 回です。

### `PolynomialRange.prod`

[PolynomialRange のメソッド](#polynomialrange-メソッド) · [ソース](../polynomial_map.py#L768)

```python
prod(l: int, r: int) -> list[int]
```

区間 [l, r) の各出力の和を指定した法で返します。

**時間計算量** — 遅延セグメント木の内部操作 O(log(N+2)) 回と出力への射影 1 回。

### `PolynomialRange.set`

[PolynomialRange のメソッド](#polynomialrange-メソッド) · [ソース](../polynomial_map.py#L776)

```python
set(i: int, v: Sequence[int]) -> None
```

位置 i の元の状態を置き換えます。

**時間計算量** — `lift` 1 回と遅延セグメント木の内部操作 O(log(N+2)) 回。

## `StateOrbit`

[メソッド](#stateorbit-メソッド) · [ソース](../polynomial_map.py#L785)

整数ベクトルの決定的な遷移を、同じ状態が初めて現れるまで記録します。

状態ベクトル全体から次の状態が一意に決まる必要があります。`start` と `period` は周期に入る最初の時刻と周期の長さです。初期時刻は 0 です。状態と累積和は整数で保持します。異なる状態の個数が `max_states` を超える場合は `ExpansionLimit` を送出します。

```python
StateOrbit(
    initial: Sequence[int],
    update: Callable[[Sequence[int]], Sequence[int]],
    *,
    max_states: int = 100000,
)
```

**時間計算量** — 異なる状態ごとに、更新 1 回と記録のための期待 O(n) 時間。

**空間計算量** — 次元を n、異なる状態数を L として O(L(n+1))。

**使用例**

```python
from cplib.mathematics import StateOrbit

orbit = StateOrbit([2], lambda v: [v[0]**2 % 16])
orbit.start, orbit.period, orbit.state(100), orbit.sum_vec(100)  # => (2, 1, [0], [6])
```

### `StateOrbit` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`state`](#stateorbitstate) | 非負の時刻 k の状態のコピーを返します。 | O(n+1) |
| [`sum_vec`](#stateorbitsum_vec) | 時刻 0 から k−1 までの状態を合計します。正の法を指定すると、その法での剰余を返します。 | O(n+1) |

### `StateOrbit.state`

[StateOrbit のメソッド](#stateorbit-メソッド) · [ソース](../polynomial_map.py#L836)

```python
state(k: int) -> list[int]
```

非負の時刻 k の状態のコピーを返します。

**時間計算量** — O(n+1)

### `StateOrbit.sum_vec`

[StateOrbit のメソッド](#stateorbit-メソッド) · [ソース](../polynomial_map.py#L844)

```python
sum_vec(k: int, *, mod: int | None = None) -> list[int]
```

時刻 0 から k−1 までの状態を合計します。正の法を指定すると、その法での剰余を返します。

**時間計算量** — O(n+1)
