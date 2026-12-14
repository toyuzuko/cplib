<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.dsu

[English](dsu.md)

[パッケージガイド](../README.ja.md) · [ソース](../dsu.py)

[`DisjointSetUnion`](#disjointsetunion) · [`WeightedDSU`](#weighteddsu) · [`DSUWithPotential`](#dsuwithpotential) · [`PartiallyPersistentDSU`](#partiallypersistentdsu) · [`UndoableDSU`](#undoabledsu) · [`RangeParallelDSU`](#rangeparalleldsu) · [`QueryDSU`](#querydsu) · [`DSUOnlyPathHalving`](#dsuonlypathhalving)

## `DisjointSetUnion`

[メソッド](#disjointsetunion-メソッド) · [ソース](../dsu.py#L7) · [AOJ · ALDS1_11_D](../../../test/aoj/ALDS1_11_D.test.py) · [AOJ · disjoint_set](../../../test/aoj/disjoint_set.test.py) · [Library Checker · unionfind](../../../test/library_checker/unionfind.test.py)

素集合併合データ構造（Union-Find）。

要素集合を互いに素な部分集合に分割して管理し、集合の併合と代表元検索を効率よく行うデータ構造。

```python
DisjointSetUnion(n: int)
```

n 個の単要素集合からなる素集合構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 単一要素集合の数。 |

**構築時間** — O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

| 属性 | 説明 |
| --- | --- |
| `n` | 構造が扱う要素数・頂点数・行数。 |
| `par_size` | par_size[i] >= 0 なら i の親を表し、負なら i が代表元である集合のサイズの負値を表すリスト。 |

**時間計算量**

- `leader` は償却 `O(α(n))`。α は逆アッカーマン関数です。
- `merge` は償却 `O(α(n))`。
- `same` は償却 `O(α(n))`。
- `size` は償却 `O(α(n))`。
- `is_root` は `O(1)`。
- `roots` は `O(n)`。
- `groups` は `O(n)`。

**使用例**

```python
from cplib.datastructure import DisjointSetUnion

dsu = DisjointSetUnion(5)
dsu.merge(0, 1)  # => True
dsu.merge(2, 3)  # => True
dsu.same(0, 1)  # => True
dsu.same(0, 2)  # => False
dsu.merge(1, 3)  # => True
dsu.groups()  # => [[0, 1, 2, 3], [4]]
```

**注意点**

経路圧縮とサイズによる併合を使います。逆アッカーマン関数 α(n) は実用的な n に対してほぼ定数です。

**空間計算量** — コンストラクタの入力サイズまたは設定された容量に対して O(n)

### `DisjointSetUnion` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`leader`](#disjointsetunionleader) | 要素 a が属する集合の代表元を求めます。 | 償却 O(α(n))。α は逆アッカーマン関数。 |
| [`same`](#disjointsetunionsame) | 要素 a と b が同じ集合に属しているかどうかを確認します。 | 償却 O(α(n))。α は逆アッカーマン関数。 |
| [`merge`](#disjointsetunionmerge) | a と b が属する集合を併合します。 | 償却 O(α(n))。α は逆アッカーマン関数。 |
| [`size`](#disjointsetunionsize) | a が属する集合のサイズを取得します。 | 償却 O(α(n))。α は逆アッカーマン関数。 |
| [`is_root`](#disjointsetunionis_root) | a がその集合の代表元かどうかを確認します。 | O(1) |
| [`roots`](#disjointsetunionroots) | すべての集合の代表元を取得します。 | O(n) |
| [`groups`](#disjointsetuniongroups) | すべての集合を取得します。 | O(n) |

### `DisjointSetUnion.leader`

[DisjointSetUnion のメソッド](#disjointsetunion-メソッド) · [ソース](../dsu.py#L71)

```python
leader(a: int) -> int
```

要素 a が属する集合の代表元を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 代表元を求める要素。 |

**戻り値** — int: 集合の代表元。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | a が範囲 [0, n) の外にある場合 |

**時間計算量** — 償却 O(α(n))。α は逆アッカーマン関数。

### `DisjointSetUnion.same`

[DisjointSetUnion のメソッド](#disjointsetunion-メソッド) · [ソース](../dsu.py#L97)

```python
same(a: int, b: int) -> bool
```

要素 a と b が同じ集合に属しているかどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素 |
| `b` | `int` | 2 番目の要素 |

**戻り値** — bool: a と b が同じ集合に属している場合は True、それ以外の場合は False

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | a または b が [0, n) の範囲外の場合。 |

**時間計算量** — 償却 O(α(n))。α は逆アッカーマン関数。

### `DisjointSetUnion.merge`

[DisjointSetUnion のメソッド](#disjointsetunion-メソッド) · [ソース](../dsu.py#L118)

```python
merge(a: int, b: int) -> bool
```

a と b が属する集合を併合します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素 |
| `b` | `int` | 2 番目の要素 |

**戻り値** — bool: 併合に成功した場合 True。a と b がすでに同じ集合なら False。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | a または b が [0, n) の範囲外の場合。 |

**注意点** — サイズによる併合で木の高さを抑えます。

**時間計算量** — 償却 O(α(n))。α は逆アッカーマン関数。

### `DisjointSetUnion.size`

[DisjointSetUnion のメソッド](#disjointsetunion-メソッド) · [ソース](../dsu.py#L148)

```python
size(a: int) -> int
```

a が属する集合のサイズを取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 要素 |

**戻り値** — int: 集合のサイズ

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | a が範囲 [0, n) の外にある場合 |

**時間計算量** — 償却 O(α(n))。α は逆アッカーマン関数。

### `DisjointSetUnion.is_root`

[DisjointSetUnion のメソッド](#disjointsetunion-メソッド) · [ソース](../dsu.py#L167)

```python
is_root(a: int) -> bool
```

a がその集合の代表元かどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 確認する要素 |

**戻り値** — bool: a が所属集合の代表元なら True、そうでなければ False。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | a が範囲 [0, n) の外にある場合 |

**時間計算量** — O(1)

### `DisjointSetUnion.roots`

[DisjointSetUnion のメソッド](#disjointsetunion-メソッド) · [ソース](../dsu.py#L185)

```python
roots() -> list[int]
```

すべての集合の代表元を取得します。

**戻り値** — list[int]: 代表元のリスト。

**時間計算量** — O(n)

### `DisjointSetUnion.groups`

[DisjointSetUnion のメソッド](#disjointsetunion-メソッド) · [ソース](../dsu.py#L197)

```python
groups() -> list[list[int]]
```

すべての集合を取得します。各集合は要素のリストです。

**戻り値** — list[list[int]]: 集合の一覧

**使用例**

```python
from cplib.datastructure import DisjointSetUnion

dsu = DisjointSetUnion(5)
dsu.merge(0, 1)  # => True
dsu.merge(2, 3)  # => True
dsu.groups()  # => [[0, 1], [2, 3], [4]]
```

**時間計算量** — O(n)

## `WeightedDSU`

[メソッド](#weighteddsu-メソッド) · [ソース](../dsu.py#L221) · [AOJ · DSL_1_B](../../../test/aoj/DSL_1_B.test.py)

重み付き素集合併合データ構造。

要素間の重みを保持する DSU の変種です。同じ連結成分内にある要素間の相対的な重みや距離を求められます。

```python
WeightedDSU(n: int)
```

`n` 個の単要素集合からなる重み付き DSU を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 単一要素集合の数。 |

**構築時間** — O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

| 属性 | 説明 |
| --- | --- |
| `n` | 構造が扱う要素数・頂点数・行数。 |
| `par_size` | par_size[i] >= 0 なら i の親を表し、負なら i が代表元である集合のサイズの負値を表すリスト。 |
| `wt` | par_size[i] >= 0 なら wt[i] は i から親への重み、i が代表元なら 0 を表すリスト。 |

**時間計算量**

- `leader` は償却 `O(α(n))`。α は逆アッカーマン関数です。
- `merge` は償却 `O(α(n))`。
- `same` は償却 `O(α(n))`。
- `size` は償却 `O(α(n))`。
- `diff` は償却 `O(α(n))`。

**使用例**

```python
from cplib.datastructure import WeightedDSU

wdsu = WeightedDSU(4)
wdsu.merge(0, 1, 5)  # distance from 0 to 1 is 5  => True
wdsu.merge(1, 2, 3)  # distance from 1 to 2 is 3  => True
wdsu.diff(0, 2)  # distance from 0 to 2 is 5 + 3 = 8
wdsu.same(0, 2)  # => True
wdsu.same(0, 3)  # => False
```

**注意点**

相対的な距離関係を保持するため、経路圧縮と重み更新を組み合わせた手法を採用しています。重み値は各要素から根までの累積距離または差分を表します。

**空間計算量** — コンストラクタの入力サイズまたは設定された容量に対して O(n)

**ポテンシャルの規約**

merge(a, b, w) は potential[b] - potential[a] = w という関係を強制し、diff(a, b) はその差を返します。DSUWithPotential では inv(potential[b]) * potential[a] を使用するため、加算時の差の符号が反転します。

### `WeightedDSU` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`leader`](#weighteddsuleader) | 要素 `a` が含まれる集合の代表元を求め、同時に重みを更新します。 | 償却 O(α(n))。α は逆アッカーマン関数。 |
| [`merge`](#weighteddsumerge) | 重みを考慮して、`a` と `b` が属する集合を併合します。 | 償却 O(α(n))。α は逆アッカーマン関数。 |
| [`same`](#weighteddsusame) | 要素 `a` と `b` が同じ集合に属しているかどうかを確認します。 | 償却 O(α(n))。α は逆アッカーマン関数。 |
| [`weight`](#weighteddsuweight) | 要素 ``a`` の重みを取得します。 | 償却 O(α(n))。α は逆アッカーマン関数。 |
| [`diff`](#weighteddsudiff) | 要素 `a` と `b` の重みの差を計算します。 | 償却 O(α(n))。α は逆アッカーマン関数。 |
| [`size`](#weighteddsusize) | `a` が属する集合のサイズを取得します。 | 償却 O(α(n)) 時間。 |

### `WeightedDSU.leader`

[WeightedDSU のメソッド](#weighteddsu-メソッド) · [ソース](../dsu.py#L288)

```python
leader(a: int) -> int
```

要素 `a` が含まれる集合の代表元を求め、同時に重みを更新します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 代表元を見つける対象の要素。 |

**戻り値** — int: 集合の代表元。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — 償却 O(α(n))。α は逆アッカーマン関数。

### `WeightedDSU.merge`

[WeightedDSU のメソッド](#weighteddsu-メソッド) · [ソース](../dsu.py#L315)

```python
merge(a: int, b: int, w: int = 0) -> bool
```

重みを考慮して、`a` と `b` が属する集合を併合します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素。 |
| `b` | `int` | 2 番目の要素。 |
| `w` | `int` | 必要な ``potential[b] - potential[a]``。 |

**戻り値**

bool: 2 つの連結成分を併合した場合は True、すでに同じ差分で連結されている場合は False です。矛盾がある場合は ValueError が発生します。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` または ``0 <= b < n`` を満たさない場合。 |
| `ValueError` | 指定した重みが既存の制約と矛盾する場合。 |

**時間計算量** — 償却 O(α(n))。α は逆アッカーマン関数。

### `WeightedDSU.same`

[WeightedDSU のメソッド](#weighteddsu-メソッド) · [ソース](../dsu.py#L353)

```python
same(a: int, b: int) -> bool
```

要素 `a` と `b` が同じ集合に属しているかどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素。 |
| `b` | `int` | 2 番目の要素。 |

**戻り値** — bool: `a` と `b` が同じ集合に属する場合 True、そうでなければ False。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` または ``0 <= b < n`` を満たさない場合。 |

**時間計算量** — 償却 O(α(n))。α は逆アッカーマン関数。

### `WeightedDSU.weight`

[WeightedDSU のメソッド](#weighteddsu-メソッド) · [ソース](../dsu.py#L374)

```python
weight(a: int) -> int
```

要素 ``a`` の重みを取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 要素。 |

**戻り値**

int: potential[a] - potential[leader(a)]。併合後に連結成分の代表元が変わることがあります。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — 償却 O(α(n))。α は逆アッカーマン関数。

### `WeightedDSU.diff`

[WeightedDSU のメソッド](#weighteddsu-メソッド) · [ソース](../dsu.py#L395)

```python
diff(a: int, b: int) -> int
```

要素 `a` と `b` の重みの差を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素。 |
| `b` | `int` | 2 番目の要素。 |

**戻り値** — int: ``potential[b] - potential[a]``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | a と b が同じ集合に属していない場合。 |

**時間計算量** — 償却 O(α(n))。α は逆アッカーマン関数。

### `WeightedDSU.size`

[WeightedDSU のメソッド](#weighteddsu-メソッド) · [ソース](../dsu.py#L419)

```python
size(a: int) -> int
```

`a` が属する集合のサイズを取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 要素。 |

**戻り値** — int: 集合のサイズ。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — 償却 O(α(n)) 時間。

## `DSUWithPotential`

[メソッド](#dsuwithpotential-メソッド) · [ソース](../dsu.py#L438) · [Library Checker · unionfind_with_potential](../../../test/library_checker/unionfind_with_potential.test.py) · [Library Checker · unionfind_with_potential_non_commutative_group](../../../test/library_checker/unionfind_with_potential_non_commutative_group.test.py)

群演算一般に対応するポテンシャル（重み）付き素集合データ構造。

整数加算に限らず任意の群演算に対応する重み付き DSU の一般化版です。要素のポテンシャルを保持し、同じ連結成分内の任意の 2 要素間の群演算結果を問い合わせられます。

```python
DSUWithPotential(
    n: int,
    mul_func: Callable[[ValueT, ValueT], ValueT],
    inv_func: Callable[[ValueT], ValueT],
    e: ValueT,
)
```

n 個の要素を持つポテンシャル付き DSU を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 要素数（0 から n-1 までの添字） |
| `mul_func` | `Callable[[ValueT, ValueT], ValueT]` | 群演算関数。 |
| `inv_func` | `Callable[[ValueT], ValueT]` | 群の逆元関数。 |
| `e` | `ValueT` | 群の単位元 |

**構築時間** — O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**数理モデル**

- 各要素について、群 (ValueT, •, e, inv) におけるポテンシャル値を保持します。
- merge(u, v, w) は以下の条件を保証する：inv(potential[v]) • potential[u] = w
- diff(u, v) の戻り値: inv(potential[v]) • potential[u]

**前提条件**

- (ValueT, ``mul_func``, e) は単位元 e を持つ群を成します。
- inv_func(x) は x の逆元を返します。
- mul_func は結合的である必要があります: mul_func(mul_func(a, b), c) = mul_func(a, mul_func(b, c))
- 単位元: mul_func(e, x) = mul_func(x, e) = x
- 逆元: mul_func(x, inv_func(x)) = mul_func(inv_func(x), x) = e

| 属性 | 説明 |
| --- | --- |
| `n` | 構造が扱う要素数・頂点数・行数。 |
| `par_size` | par_size[i] >= 0 なら i の親を表し、負なら i が代表元である集合のサイズの負値を表すリスト。 |
| `potential` | 親に対する相対ポテンシャル inv(P[parent[i]]) * P[i]。根では e です。経路圧縮で参照する親は変わりますが、要素間の差は保たれます。 |
| `mul` | 群演算関数（結合法則、単位元を持つ、逆元が存在する）。 |
| `inv` | 群の逆元関数。 |
| `e` | 群の単位元。 |

**時間計算量**

- `__init__` は `O(n)`。
- `leader` は償却 `O(α(n))`。
- `merge` は償却 `O(α(n))`。
- `same` は償却 `O(α(n))`。
- `diff` は償却 `O(α(n))`。
- `size` は償却 `O(α(n))`。

**使用例**

```python
from cplib.datastructure import DSUWithPotential

# Integer addition group
dsu = DSUWithPotential(5, lambda x, y: x + y, lambda x: -x, 0)
dsu.merge(0, 1, 3)  # potential[0] - potential[1] = 3  => True
dsu.merge(1, 2, 5)  # potential[1] - potential[2] = 5  => True
dsu.diff(0, 2)  # potential[0] - potential[2] = 8

# Permutations form a non-commutative group.
def compose(p, q): return tuple(p[q[i]] for i in range(3))
def inverse(p): return tuple(p.index(i) for i in range(3))
dsu = DSUWithPotential(3, compose, inverse, (0, 1, 2))
dsu.merge(0, 1, (1, 0, 2))  # => True
dsu.merge(1, 2, (0, 2, 1))  # => True
dsu.diff(0, 2) == compose((0, 2, 1), (1, 0, 2))  # => True
```

**注意点**

このデータ構造は、特に以下のような問題を解く際に非常に有効です：
- 座標変換
- 行列方程式
- 剰余演算の関係。
- 群上の制約充足問題全般。

**空間計算量** — コンストラクタの入力サイズまたは設定された容量に対して O(n)

**コールバックの要件**

群演算は共有入力を変更してはなりません。計算量は O(1) 演算と固定サイズの群要素を前提とします。可換性は不要です。

### `DSUWithPotential` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`leader`](#dsuwithpotentialleader) | 要素 `a` を含む集合の代表元を求めます。 | 償却 O(α(n)) 時間。 |
| [`merge`](#dsuwithpotentialmerge) | 制約 w のもとで、a と b が属する集合を併合します。 | 償却 O(α(n)) 時間。 |
| [`same`](#dsuwithpotentialsame) | 要素 a と b が同じ連結成分に属しているかどうかを確認します。 | 償却 O(α(n)) 時間。 |
| [`diff`](#dsuwithpotentialdiff) | a と b のポテンシャルの群演算結果を計算します。 | 償却 O(α(n)) 時間。 |
| [`size`](#dsuwithpotentialsize) | 要素 a を含む連結成分のサイズを取得します。 | 償却 O(α(n)) 時間。 |

### `DSUWithPotential.leader`

[DSUWithPotential のメソッド](#dsuwithpotential-メソッド) · [ソース](../dsu.py#L537)

```python
leader(a: int) -> int
```

要素 `a` を含む集合の代表元を求めます。

ポテンシャル値を正しく更新しながら経路圧縮します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 代表元を求める要素（[0, n) の範囲内）。 |

**戻り値** — int: a を含む集合の代表元

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — 償却 O(α(n)) 時間。

### `DSUWithPotential.merge`

[DSUWithPotential のメソッド](#dsuwithpotential-メソッド) · [ソース](../dsu.py#L566)

```python
merge(a: int, b: int, w: ValueT) -> bool
```

制約 w のもとで、a と b が属する集合を併合します。

関係 inv(potential[b]) • potential[a] = w を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素（[0, n) の範囲内である必要があります） |
| `b` | `int` | 2 番目の要素（[0, n) の範囲内）。 |
| `w` | `ValueT` | 関係の制約値 |

**戻り値** — bool: 併合が成功した場合 True、すでに同じ集合に含まれている場合は False

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 制約が既存の関係と矛盾する場合 |

**使用例**

```pycon
>>> from cplib.datastructure import DSUWithPotential
>>> dsu = DSUWithPotential(3, lambda x, y: x + y, lambda x: -x, 0)
>>> dsu.merge(0, 1, 5)  # potential[0] - potential[1] = 5
True
>>> dsu.merge(1, 2, 3)  # potential[1] - potential[2] = 3
True
>>> dsu.merge(0, 2, 7)  # Inconsistent: should be 8, not 7
Traceback (most recent call last):
    ...
ValueError: given weight is inconsistent with the existing weight
```

**時間計算量** — 償却 O(α(n)) 時間。

### `DSUWithPotential.same`

[DSUWithPotential のメソッド](#dsuwithpotential-メソッド) · [ソース](../dsu.py#L616)

```python
same(a: int, b: int) -> bool
```

要素 a と b が同じ連結成分に属しているかどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素（[0, n) の範囲内である必要があります） |
| `b` | `int` | 2 番目の要素（[0, n) の範囲内）。 |

**戻り値** — bool: a と b が同じ連結成分なら True、そうでなければ False。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` または ``0 <= b < n`` を満たさない場合。 |

**時間計算量** — 償却 O(α(n)) 時間。

### `DSUWithPotential.diff`

[DSUWithPotential のメソッド](#dsuwithpotential-メソッド) · [ソース](../dsu.py#L637)

```python
diff(a: int, b: int) -> ValueT
```

a と b のポテンシャルの群演算結果を計算します。

inv(potential[b]) • potential[a] を返します。これは群における a と b の相対差です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素（[0, n) の範囲内である必要があります） |
| `b` | `int` | 2 番目の要素（[0, n) の範囲内）。 |

**戻り値** — ValueT: 群演算の結果 inv(potential[b]) • potential[a]

| 例外 | 説明 |
| --- | --- |
| `ValueError` | a と b が同じ連結成分に属していない場合 |

**使用例**

```python
from cplib.datastructure import DSUWithPotential

dsu = DSUWithPotential(3, lambda x, y: x + y, lambda x: -x, 0)
dsu.merge(0, 1, 5)  # potential[0] - potential[1] = 5  => True
dsu.merge(1, 2, 3)  # potential[1] - potential[2] = 3  => True
dsu.diff(0, 2)  # potential[0] - potential[2] = 8
dsu.diff(2, 0)  # potential[2] - potential[0] = -8
```

**時間計算量** — 償却 O(α(n)) 時間。

### `DSUWithPotential.size`

[DSUWithPotential のメソッド](#dsuwithpotential-メソッド) · [ソース](../dsu.py#L675)

```python
size(a: int) -> int
```

要素 a を含む連結成分のサイズを取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | クエリ対象の要素（[0, n) の範囲内）。 |

**戻り値** — int: a を含む連結成分のサイズ

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — 償却 O(α(n)) 時間。

## `PartiallyPersistentDSU`

[メソッド](#partiallypersistentdsu-メソッド) · [ソース](../dsu.py#L694)

部分永続 DSU。

最新バージョンでの併合と、任意の過去時刻での連結性クエリに対応します。

```python
PartiallyPersistentDSU(n: int)
```

n 個の単要素集合からなる部分永続 DSU を初期化します。過去バージョンへのクエリに対応します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 単一要素集合の数。 |

**構築時間** — コンストラクタの入力サイズまたは設定された容量に対して O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

| 属性 | 説明 |
| --- | --- |
| `n` | 構造が扱う要素数・頂点数・行数。 |
| `par_size` | 各要素の現在の親。根では連結成分サイズの負値。 |
| `time` | ノードが親に併合された時刻。現在の根では -1。 |
| `t` | 現在の時間ステップ。併合が行われるたびにインクリメントされます。 |

**時間計算量**

- ``leader`` / ``same`` / ``size`` / ``merge``: ``O(log n)``

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.datastructure import PartiallyPersistentDSU

dsu = PartiallyPersistentDSU(3)
dsu.merge(0, 1)  # => True
dsu.same(0, 1, 0)  # => True
```

**注意点**

初期時刻は -1 です。引数が有効なら、同じ連結成分内の併合を試みた場合も時刻が進みます。クエリで指定できる時刻は -1 <= t <= self.t です。サイズの履歴が増えるのは併合が成功したときだけで、高々 n - 1 回です。

### `PartiallyPersistentDSU` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`leader`](#partiallypersistentdsuleader) | 時刻 t に要素 `a` が属する集合の代表元を求めます。 | O(log n) |
| [`same`](#partiallypersistentdsusame) | 時刻 ``t`` において `a` と `b` が同じ集合に属するか判定します。 | O(log n) |
| [`merge`](#partiallypersistentdsumerge) | 現在の時刻で `a` と `b` が属する集合を併合します。 | O(log n) |
| [`size`](#partiallypersistentdsusize) | 時刻 t における、`a` が属する集合のサイズを取得します。 | O(log n) |

### `PartiallyPersistentDSU.leader`

[PartiallyPersistentDSU のメソッド](#partiallypersistentdsu-メソッド) · [ソース](../dsu.py#L749)

```python
leader(a: int, t: int) -> int
```

時刻 t に要素 `a` が属する集合の代表元を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 代表元を見つける対象の要素。 |
| `t` | `int` | クエリ対象のバージョンを示す時刻。 |

**戻り値** — int: 時刻 ``t`` における集合の代表元。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | a が [0, n) の範囲外、または t が [-1, self.t] の範囲外の場合。 |

**時間計算量** — O(log n)

### `PartiallyPersistentDSU.same`

[PartiallyPersistentDSU のメソッド](#partiallypersistentdsu-メソッド) · [ソース](../dsu.py#L772)

```python
same(a: int, b: int, t: int) -> bool
```

時刻 ``t`` において `a` と `b` が同じ集合に属するか判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素。 |
| `b` | `int` | 2 番目の要素。 |
| `t` | `int` | クエリ対象のバージョンを示す時刻。 |

**戻り値** — bool: `a` と `b` が時間 `t` において同一の集合に属している場合は True、それ以外の場合は False。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 要素が [0, n) の範囲外、または t が [-1, self.t] の範囲外の場合。 |

**時間計算量** — O(log n)

### `PartiallyPersistentDSU.merge`

[PartiallyPersistentDSU のメソッド](#partiallypersistentdsu-メソッド) · [ソース](../dsu.py#L793)

```python
merge(a: int, b: int) -> bool
```

現在の時刻で `a` と `b` の属する集合を併合します。有効な試行は、すでに接続済みでも記録前に時刻を進めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素。 |
| `b` | `int` | 2 番目の要素。 |

**戻り値** — bool: 併合が成功した場合 True、`a` と `b` がすでに同じ集合の一部だった場合は False

**時間計算量** — O(log n)

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | a または b が [0, n) の範囲外の場合、時間は進行しません。 |

### `PartiallyPersistentDSU.size`

[PartiallyPersistentDSU のメソッド](#partiallypersistentdsu-メソッド) · [ソース](../dsu.py#L822)

```python
size(a: int, t: int) -> int
```

時刻 t における、`a` が属する集合のサイズを取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 要素。 |
| `t` | `int` | クエリ対象のバージョンを示す時刻。 |

**戻り値** — int: 時間 `t` における集合のサイズ。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | a が [0, n) の範囲外、または t が [-1, self.t] の範囲外の場合。 |

**時間計算量** — O(log n)

## `UndoableDSU`

[メソッド](#undoabledsu-メソッド) · [ソース](../dsu.py#L844)

ロールバック可能な素集合データ構造。

併合を履歴スタックに記録し、``undo`` で後入れ先出し（LIFO）順に取り消します。

```python
UndoableDSU(n: int)
```

n 個の単要素集合からなる、ロールバック可能な素集合データ構造を初期化します。

この DSU を使用すると、併合操作を取り消すことができます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 単一要素集合の数。 |

**構築時間** — O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

| 属性 | 説明 |
| --- | --- |
| `n` | 構造が扱う要素数・頂点数・行数。 |
| `par_size` | par_size[i] >= 0 なら i の親を表し、負なら i が代表元である集合のサイズの負値を表すリスト。 |
| `his` | 取り消し用に、併合された要素の状態を記録する履歴スタック。 |

**時間計算量**

- ``leader`` / ``same`` / ``size`` / ``merge``: ``O(log n)``
- ``undo`` / ``snapshot``: ``O(1)``
- ``rollback``: k 回の併合試行を取り消す計算量は ``O(k + 1)``。

**空間計算量**

- ``O(n + q)``。q は記録された併合数。

**使用例**

```python
from cplib.datastructure import UndoableDSU

dsu = UndoableDSU(3)
dsu.merge(0, 1)  # => True
dsu.undo()
dsu.same(0, 1)  # => False
```

**注意点**

すでに連結している要素の組も含め、併合を試みるごとに取り消し用の履歴を 1 件記録します。スナップショットの整数値は履歴中の位置を表します。

### `UndoableDSU` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`leader`](#undoabledsuleader) | 要素 ``a`` が属する集合の代表元を求めます。 | O(log n) |
| [`same`](#undoabledsusame) | 要素 `a` と `b` が同じ集合に属しているかどうかを確認します。 | O(log n) |
| [`merge`](#undoabledsumerge) | `a` と `b` が属する集合を併合します。 | O(log n) |
| [`size`](#undoabledsusize) | `a` が属する集合のサイズを取得します。 | O(log n) |
| [`undo`](#undoabledsuundo) | 最新の併合操作を取り消します。 | O(1) |
| [`snapshot`](#undoabledsusnapshot) | 現在の履歴位置を特定するトークンを返します。 | O(1) |
| [`rollback`](#undoabledsurollback) | DSU をスナップショット番号で指定された以前の状態に戻します。 | k 回の併合試行を取り消す場合、O(k + 1)。 |

### `UndoableDSU.leader`

[UndoableDSU のメソッド](#undoabledsu-メソッド) · [ソース](../dsu.py#L899)

```python
leader(a: int) -> int
```

要素 ``a`` が属する集合の代表元を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 代表元を見つける対象の要素。 |

**戻り値** — int: 集合の代表元。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — O(log n)

### `UndoableDSU.same`

[UndoableDSU のメソッド](#undoabledsu-メソッド) · [ソース](../dsu.py#L921)

```python
same(a: int, b: int) -> bool
```

要素 `a` と `b` が同じ集合に属しているかどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素。 |
| `b` | `int` | 2 番目の要素。 |

**戻り値** — bool: `a` と `b` が同じ集合に属する場合 True、そうでなければ False。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` または ``0 <= b < n`` を満たさない場合。 |

**時間計算量** — O(log n)

### `UndoableDSU.merge`

[UndoableDSU のメソッド](#undoabledsu-メソッド) · [ソース](../dsu.py#L942)

```python
merge(a: int, b: int) -> bool
```

`a` と `b` が属する集合を併合します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素。 |
| `b` | `int` | 2 番目の要素。 |

**戻り値** — bool: 併合が成功した場合 True、`a` と `b` がすでに同じ集合の一部だった場合は False

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` または ``0 <= b < n`` を満たさない場合。 |

**時間計算量** — O(log n)

### `UndoableDSU.size`

[UndoableDSU のメソッド](#undoabledsu-メソッド) · [ソース](../dsu.py#L971)

```python
size(a: int) -> int
```

`a` が属する集合のサイズを取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 要素。 |

**戻り値** — int: 集合のサイズ。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — O(log n)

### `UndoableDSU.undo`

[UndoableDSU のメソッド](#undoabledsu-メソッド) · [ソース](../dsu.py#L990)

```python
undo() -> None
```

最新の併合操作を取り消します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 取り消し可能な操作がない場合。 |

**時間計算量** — O(1)

**戻り値** — なし。

### `UndoableDSU.snapshot`

[UndoableDSU のメソッド](#undoabledsu-メソッド) · [ソース](../dsu.py#L1009)

```python
snapshot() -> int
```

現在の履歴位置を特定するトークンを返します。

**戻り値** — int: rollback に渡すトークン。併合試行回数ではありません。

**時間計算量** — O(1)

### `UndoableDSU.rollback`

[UndoableDSU のメソッド](#undoabledsu-メソッド) · [ソース](../dsu.py#L1020)

```python
rollback(snap: int) -> None
```

DSU をスナップショット番号で指定された以前の状態に戻します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `snap` | `int` | ロールバックするスナップショット番号。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | snap が負、現在のトークンを超える、または併合境界でない場合。 |

**時間計算量** — k 回の併合試行を取り消す場合、O(k + 1)。

**戻り値** — なし。

## `RangeParallelDSU`

[メソッド](#rangeparalleldsu-メソッド) · [ソース](../dsu.py#L1041) · [Library Checker · range_parallel_unionfind](../../../test/library_checker/range_parallel_unionfind.test.py)

同じ長さの 2 区間で対応する位置の要素を一括で併合し、併合時に求める寄与の総和を管理する DSU。

各基底要素 (0 ≤ i < n) は ValueT 型の重みを持ちます。基底レベル（個々の要素）で重み (w1, w2) の 2 成分が初めて併合されるたびに、`pair_contribution(w1, w2)` で AggregateT 型の寄与を計算し、`add_sum(...)` で AggregateT 型の累積値に加えます。併合後の新しい成分の重みは `merge_value(w1, w2)` で求めます。

DSU を ``floor(log₂(n)) + 1`` レベル用意します。レベル k（0 ≤ k ≤ floor(log₂ n)）では長さ 2ᵏ の区間を管理し、[l, l+2ᵏ) と [r, r+2ᵏ) の併合を区間の先頭 l と r の併合として記録します。レベル k の DSU.merge(l, r) が異なる集合を併合したら、長さ 2ᵏ⁻¹ の左右の半区間を対応するもの同士でレベル k-1 で併合します。基底レベル k=0 では、寄与の総和と連結成分の重みを更新します。

すでに接続されたブロックは飛ばします。初回の併合では区間内の全要素を処理する場合があります。償却上の利点は操作を繰り返したときに現れます。各レベル k は n - 2^k + 1 個の区間開始位置を保持し、総ノード数は O(n log(n + 1)) です。

```python
RangeParallelDSU(
    n: int,
    initial_weights: list[ValueT],
    merge_value: Callable[[ValueT, ValueT], ValueT],
    pair_contribution: Callable[[ValueT, ValueT], AggregateT],
    add_sum: Callable[[AggregateT, AggregateT], AggregateT],
    sum_identity: AggregateT,
)
```

`n` 個の要素と指定した演算で RangeParallelDSU を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 基本要素の数。 |
| `initial_weights` | `list[ValueT]` | 各要素の初期重みを格納する長さ n のリスト。 |
| `merge_value` | `Callable[[ValueT, ValueT], ValueT]` | 2 つの連結成分の重みを結合する関数。 |
| `pair_contribution` | `Callable[[ValueT, ValueT], AggregateT]` | 重みを併合するときに AggregateT 型の寄与を計算する関数。 |
| `add_sum` | `Callable[[AggregateT, AggregateT], AggregateT]` | 累積和を求めるために `AggregateT` 型の 2 つの値を加算する関数。 |
| `sum_identity` | `AggregateT` | AggregateT 型の累積和における単位元。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が 0 以下、または len(initial_weights) が n と等しくない場合。 |

**構築時間** — 各レベルの区間開始位置を初期化する時間: O(n log(n + 1))。

| 属性 | 説明 |
| --- | --- |
| `n (int)` | 基本要素の数。 |
| `merge_value (Callable[[ValueT, ValueT], ValueT])` | 2 つの連結成分の重みをどう結合するか。 |
| `pair_contribution (Callable[[ValueT, ValueT], AggregateT])` | 2 つの ValueT 型の重みを併合するときに加える寄与。 |
| `add_sum (Callable[[AggregateT, AggregateT], AggregateT])` | 2 つの AggregateT 値を加算する方法。 |
| `total_sum (AggregateT)` | これまでの併合で生じた寄与の総和。 |
| `vals (List[ValueT])` | 各連結成分の現在の重み。代表元に格納されます。 |
| `ufs (List[DisjointSetUnion])` | 各レベル k に対応する DSU 構造の一覧。 |

**使用例**

```python
from cplib.datastructure import RangeParallelDSU

# Suppose we want to keep integer weights and sums mod 1000000007:
MOD = 10**9 + 7
def merge_value(a: int, b: int) -> int:
    return (a + b) % MOD
def pair_contribution(a: int, b: int) -> int:
    return (a * b) % MOD
def add_sum(x: int, y: int) -> int:
    return (x + y) % MOD
weights = [2, 3, 5, 7, 11, 13, 17, 19]
rpd = RangeParallelDSU(
    n=8,
    initial_weights=weights,
    merge_value=merge_value,
    pair_contribution=pair_contribution,
    add_sum=add_sum,
    sum_identity=0
)
# Merge intervals [1,4) and [4,7): pairs (1,4), (2,5), (3,6)
rpd.range_merge(3, 1, 4)
# pair_sum = 3*11 + 5*13 + 7*17 = 33 + 65 + 119 = 217 mod MOD
print(rpd.pair_sum())  # => 217
# Check connectivity at base level
print(rpd.same(2, 5), rpd.same(0, 1))  # => True False
# Element 2 belongs to the component containing weights 5 and 13.
# (5 + 13 mod MOD)
print(rpd.comp_weight(2))  # => 18
```

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n <= 0、または initial_weights の要素数が n でない場合。 |

**空間計算量** — コンストラクタの入力サイズまたは設定された容量に対して O(n log n)

**コールバックの要件**

コールバックは入力を変更してはなりません。併合順序は内部ブロックの走査とサイズによる併合に従い、要素の左から右への順序とは限りません。連結成分の重みをその構成要素だけで決める場合は、merge_value に結合的かつ可換な関数を使ってください。任意の pair_contribution は実際の併合順に寄与を記録するため、元の全要素ペアに対する和になるとは限りません。

### `RangeParallelDSU` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`same`](#rangeparalleldsusame) | 基底（k=0）で u と v が同じ連結成分に属するか判定します。 | α を逆アッカーマン関数として O(α(n))。 |
| [`comp_weight`](#rangeparalleldsucomp_weight) | u を含む連結成分の現在の重み（ValueT）を取得します。 | O(α(n)). |
| [`pair_sum`](#rangeparalleldsupair_sum) | これまでの併合で生じた寄与の総和（AggregateT 型）を返します。 | O(1). |
| [`range_merge`](#rangeparalleldsurange_merge) | 区間 [start1, start1+length) と [start2, start2+length) の対応する要素を一括で併合します。 | 1 回の呼び出しで最悪 O((length + 1) log(n + 1))。併合に成功したブロックを分割して調べるのは 1 回だけなので、q 回の呼び出し全体で DSU にかかる時間は O((n + q) log(n + 1) α(n)) です。コールバックの計算量は O(1) とします。 |

### `RangeParallelDSU.same`

[RangeParallelDSU のメソッド](#rangeparalleldsu-メソッド) · [ソース](../dsu.py#L1168)

```python
same(u: int, v: int) -> bool
```

基底（k=0）で u と v が同じ連結成分に属するか判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 比較する最初の基底レベルの添字。 |
| `v` | `int` | 比較する 2 番目の基底レベルの添字。 |

**戻り値** — bool: 同じ連結成分に属する場合は True、異なる場合は False。

**時間計算量** — α を逆アッカーマン関数として O(α(n))。

### `RangeParallelDSU.comp_weight`

[RangeParallelDSU のメソッド](#rangeparalleldsu-メソッド) · [ソース](../dsu.py#L1185)

```python
comp_weight(u: int) -> ValueT
```

u を含む連結成分の現在の重み（ValueT）を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 基底レベルの添字（0 <= u < n）。 |

**戻り値** — ValueT: u が属する連結成分の代表元に格納された重み。

**時間計算量** — O(α(n)).

### `RangeParallelDSU.pair_sum`

[RangeParallelDSU のメソッド](#rangeparalleldsu-メソッド) · [ソース](../dsu.py#L1201)

```python
pair_sum() -> AggregateT
```

これまでの併合で生じた寄与の総和（AggregateT 型）を返します。

基底レベルの重み w1, w2 の成分が初めて併合されるたびに、`pair_contribution(w1, w2)` を累積値に加えます。

**戻り値** — AggregateT: ペア寄与の現在の累積値。

**時間計算量** — O(1).

### `RangeParallelDSU.range_merge`

[RangeParallelDSU のメソッド](#rangeparalleldsu-メソッド) · [ソース](../dsu.py#L1216)

```python
range_merge(length: int, start1: int, start2: int) -> None
```

区間 [start1, start1+length) と [start2, start2+length) の対応する要素を一括で併合します。

各 i in [0..length-1] について、start1+i と start2+i を同じ連結成分にします。内部では次のように処理します：
  1. ``length`` を 2 の冪の和 length = ∑ (2^b_i) に分解します。
  2. サイズ 2^b の各ブロックについて、レベル b で DSU[b].merge(i1, i2) を試みます。成功した場合は、レベル b-1 でサイズ 2^(b-1) の 2 つの半区間を再帰的（実装上は反復的）に併合し、レベル 0 まで進みます。
  3. レベル 0 ではノードが個々の添字に対応します。異なる根 ru と rv を併合するとき、`pair_contribution(vals[ru], vals[rv])` で寄与 contrib を計算し、`total_sum = add_sum(total_sum, contrib)` で総和に加えます。続いて `merge_value(vals[new_root], vals[old_root])` で新しい連結成分の重みを求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `length` | `int` | 併合する各区間の長さ（非負）。 |
| `start1` | `int` | 最初の区間の開始添字（0 ≤ start1 ≤ n）。 |
| `start2` | `int` | 第 2 の区間の開始添字（0 ≤ start2 ≤ n）。 |

**戻り値** — None。連結性、連結成分の重み、ペアの寄与の総和を更新します。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 長さが負の場合、またはいずれかの区間が [0, n) の範囲外にある場合。 |

**時間計算量**

1 回の呼び出しで最悪 O((length + 1) log(n + 1))。併合に成功したブロックを分割して調べるのは 1 回だけなので、q 回の呼び出し全体で DSU にかかる時間は O((n + q) log(n + 1) α(n)) です。コールバックの計算量は O(1) とします。

**空間計算量** — 補助スタック領域: O(log(n + 1))。

## `QueryDSU`

[メソッド](#querydsu-メソッド) · [ソース](../dsu.py#L1287)

指定した比較方法で根までの経路上の最適な要素を求める DSU。

ノード v ごとに、v から根までの経路上で最適な要素の添字 m[v] を保持します。最適な要素は、ユーザーが指定した関数 f と比較演算 op で決まります。

このデータ構造は、以下のようなアルゴリズムで特に有用です：
- 根までの経路上の最小値・最大値を求めます。
- 森の経路上で特定の属性を管理します。
- ドミネータ木の構築などで経路クエリを処理する。

```python
QueryDSU(n: int, f: Callable[[int], ValueT], op: Callable[[ValueT, ValueT], ValueT])
```

QueryDSU を n 個の単要素集合で初期化します。

**構築時間** — O(n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 要素数（非負の値である必要があります） |
| `f` | `Callable[[int], ValueT]` | 添字を ValueT 型の値に写す関数。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | ValueT 型の値を比較/選択するための二項演算子 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**数理モデル**

- 各ノード v は親 par[v] と、格納添字 m[v] を持ちます。
- f(m[v]) は、v に格納された要素の「値」を表します。
- 経路圧縮の際、m[v] を、演算 op で選ばれた v から根までの経路上の最適な要素の添字に更新します。

**時間計算量**

- `__init__` は `O(n)`。
- `leader` は償却 `O(log n)`。1 回の呼び出しでは最悪 `O(n)`。
- `eval` は償却 `O(log n)`。1 回の呼び出しでは最悪 `O(n)`。
- `link` は償却 `O(log n)`。1 回の呼び出しでは最悪 `O(n)`。

| 属性 | 説明 |
| --- | --- |
| `n` | 要素数 |
| `par` | par[v] が v の親を表す親配列。 |
| `m` | m[v] には経路上の「最適」要素添字が格納されます。 |
| `f` | 要素添字を ValueT 型の比較可能な値に写像する関数。 |
| `op` | 2 つの ValueT 値から「より良い」方（通常は min または max）を選ぶ二項演算。 |

**使用例**

```python
from cplib.datastructure import QueryDSU

# Find minimum value on path to root
values = [10, 5, 8, 3, 12, 7, 9, 2]
dsu = QueryDSU(8, lambda x: values[x], min)
# Build a tree: 0 -> 1 -> 2 -> 3
dsu.link(3, 2)
dsu.link(2, 1)
dsu.link(1, 0)
# eval(3) returns the index with minimum value on path 3->2->1->0
best_idx = dsu.eval(3)
print(best_idx)  # 3 (has value 3, which is minimum on path)
```

ドミネータ木を構築する場合は、各頂点をそのセミドミネータの DFS 添字に写す関数をコールバックに指定できます。

**注意点**

演算 op は次の条件をすべて満たす必要があります。
- 正しく動作するには結合的かつ可換である必要があります。
- eval は添字を返すため、op(x, y) は x または y と等しくなければなりません。
- 通常は min または max を使います。gcd/lcm は一般には選択性を満たしません。
- 同じ値で同順位の場合は、根に近い方の祖先を選びます。コールバック f は通常、固定値を返す必要があります。値が変化する場合、いったん候補から捨てた要素が保持中の候補より優先される状態にならないことを呼び出し側で保証してください。経路上の最小値・最大値を任意の一点更新で扱う構造ではありません。計算量は O(1) のコールバックを前提とします。経路圧縮は反復処理で、単一呼び出しでは一時スタック領域に O(n) を使う場合があります。

**空間計算量** — コンストラクタの入力サイズまたは設定された容量に対して O(n)

### `QueryDSU` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`leader`](#querydsuleader) | 経路圧縮しながら、v を含む木の根を求めます。 | 償却 O(log n)。単一呼び出しの最悪計算量は O(n)。 |
| [`eval`](#querydsueval) | v から根までの経路上で最適な要素の添字を取得します。 | 償却 O(log n)。単一呼び出しの最悪計算量は O(n)。 |
| [`link`](#querydsulink) | 森構造で child を parent の子として接続します。 | 償却 O(log n)。単一呼び出しの最悪計算量は O(n)。 |

### `QueryDSU.leader`

[QueryDSU のメソッド](#querydsu-メソッド) · [ソース](../dsu.py#L1376)

```python
leader(v: int) -> int
```

経路圧縮しながら、v を含む木の根を求めます。

経路圧縮の際、演算 op に従って v から根までの経路上で最適な要素を求め、その添字を m[v] に格納します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 根を求める要素（[0, n) の範囲内）。 |

**戻り値** — int: v を含む木の根

**時間計算量** — 償却 O(log n)。単一呼び出しの最悪計算量は O(n)。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 要素が [0, n) の範囲外の場合。 |

### `QueryDSU.eval`

[QueryDSU のメソッド](#querydsu-メソッド) · [ソース](../dsu.py#L1409)

```python
eval(v: int) -> int
```

v から根までの経路上で最適な要素の添字を取得します。

経路 v から根までのすべての要素の中で、演算子 op に従って「最適な」値を持つ要素の添字を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 評価する要素（[0, n) の範囲内である必要があります） |

**戻り値** — int: 根までの経路上で最適な要素の添字。

**使用例**

```python
from cplib.datastructure import QueryDSU

values = [10, 5, 8, 3]
dsu = QueryDSU(4, lambda x: values[x], min)
dsu.link(3, 2)
dsu.link(2, 1)
dsu.link(1, 0)
print(dsu.eval(3))  # Returns 3 (has minimum value 3)  => 3
```

**時間計算量** — 償却 O(log n)。単一呼び出しの最悪計算量は O(n)。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 要素が [0, n) の範囲外の場合。 |

### `QueryDSU.link`

[QueryDSU のメソッド](#querydsu-メソッド) · [ソース](../dsu.py#L1439)

```python
link(child: int, parent: int) -> None
```

森構造で child を parent の子として接続します。

**重要な条件**

1. link の呼び出し前に、child は根（par[child] == child）である必要があります。
2. child と parent は異なる木に属する必要があります。
3. ランクによる併合を行わず、link 操作を直接実行します。

これは低レベル操作です。ドミネータ木など、親子関係が事前に決まった木構造を構築するアルゴリズムで使います。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | リンクするノード（根であること。つまり par[child] == child）。 |
| `parent` | `int` | child の親になるノード。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 要素が [0, n) の範囲外の場合。 |
| `ValueError` | child が根でない場合。 |
| `ValueError` | child と parent がすでに同じ連結成分に属している場合。 |

**使用例**

```pycon
>>> from cplib.datastructure import QueryDSU
>>> dsu = QueryDSU(4, lambda x: x, min)
>>> # Build tree: 0 <- 1 <- 2 <- 3
>>> dsu.link(1, 0)  # Make 0 parent of 1
>>> dsu.link(2, 1)  # Make 1 parent of 2
>>> dsu.link(3, 2)  # Make 2 parent of 3
>>> # Error cases:
>>> dsu.link(1, 3)  # 1 is not a root.
Traceback (most recent call last):
    ...
ValueError: Node 1 is not a root (par[1] = 0)
>>> dsu.link(0, 2)  # Both vertices have root 0.
Traceback (most recent call last):
    ...
ValueError: Nodes 0 and 2 are already in the same connected component
```

**時間計算量** — 償却 O(log n)。単一呼び出しの最悪計算量は O(n)。

**戻り値** — なし。

## `DSUOnlyPathHalving`

[メソッド](#dsuonlypathhalving-メソッド) · [ソース](../dsu.py#L1491) · [Library Checker · unionfind.pathhalving](../../../test/library_checker/unionfind.pathhalving.test.py)

経路半減法だけを用い、併合時に親子関係を明示的に指定する DSU。

併合時はサイズやランクを使わず、親を明示的に指定します。経路半減法では連結成分の根は変わりませんが、親ポインタを書き換えるため、元の木の祖先関係は保持しません。``same`` で判定できるのは同じ連結成分に属するかどうかです。経路を短縮する前は代表元の検索に 1 回あたり O(n) 時間かかることがあります。

```python
DSUOnlyPathHalving(n: int)
```

経路半減法を使う DSU を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 要素数（0 から n-1 までの添字） |

**構築時間** — O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

| 属性 | 説明 |
| --- | --- |
| `n` | 要素数 |
| `par` | 親配列。par[v]は v の親ノードを表します（v が根の場合は par[v] == v） |

**時間計算量**

- `leader` は償却 `O(log n)`。
- `same` は償却 `O(log n)`。
- `link` は償却 `O(log n)`。

**空間計算量** — コンストラクタの入力サイズまたは設定された容量に対して O(n)

**使用例**

```python
from cplib.datastructure import DSUOnlyPathHalving

dsu = DSUOnlyPathHalving(5)
dsu.link(1, 0)  # Make 0 the parent of 1
dsu.link(2, 0)  # Make 0 the parent of 2
dsu.link(3, 1)  # Attach 3 to the component containing 1 (root 0)
dsu.link(4, 1)  # Attach 4 to the same component
dsu.same(3, 4)  # True, both are in the component with root 0  => True
dsu.same(2, 3)  # Both have root 0; this does not test ancestry.  => True
```

### `DSUOnlyPathHalving` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`leader`](#dsuonlypathhalvingleader) | 要素 `a` を含む木の根を求めます。 | O(log n) の償却時間 |
| [`same`](#dsuonlypathhalvingsame) | 要素 a と b が同じ連結成分に属しているかどうかを確認します。 | O(log n) の償却時間 |
| [`link`](#dsuonlypathhalvinglink) | child 側の連結成分の根を parent 側の根に結合します。 | O(log n) の償却時間 |

### `DSUOnlyPathHalving.leader`

[DSUOnlyPathHalving のメソッド](#dsuonlypathhalving-メソッド) · [ソース](../dsu.py#L1543)

```python
leader(a: int) -> int
```

要素 `a` を含む木の根を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 代表元を求める要素（[0, n) の範囲内）。 |

**戻り値** — int: 要素 a を含む木構造の根ノード

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` を満たさない場合。 |

**時間計算量** — O(log n) の償却時間

### `DSUOnlyPathHalving.same`

[DSUOnlyPathHalving のメソッド](#dsuonlypathhalving-メソッド) · [ソース](../dsu.py#L1566)

```python
same(a: int, b: int) -> bool
```

要素 a と b が同じ連結成分に属しているかどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の要素（[0, n) の範囲内である必要があります） |
| `b` | `int` | 2 番目の要素（[0, n) の範囲内）。 |

**戻り値** — bool: a と b が同じ連結成分なら True、そうでなければ False。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= a < n`` または ``0 <= b < n`` を満たさない場合。 |

**時間計算量** — O(log n) の償却時間

### `DSUOnlyPathHalving.link`

[DSUOnlyPathHalving のメソッド](#dsuonlypathhalving-メソッド) · [ソース](../dsu.py#L1587)

```python
link(child: int, parent: int) -> None
```

child 側の連結成分の根を parent 側の根に結合します。

child 自身が根である必要はありません。元の木の辺は保持されません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | 子要素（[0, n) の範囲内である必要があります） |
| `parent` | `int` | 親側の要素（[0, n) の範囲内）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | parent と child が同じ連結成分に属している場合 |

**時間計算量** — O(log n) の償却時間

**戻り値** — なし。
