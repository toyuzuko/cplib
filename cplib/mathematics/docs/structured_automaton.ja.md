<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.structured_automaton

[English](structured_automaton.md)

[パッケージガイド](../README.ja.md) · [ソース](../structured_automaton.py)

[`TreeAutomaton`](#treeautomaton) · [`postfix_tree_layers`](#postfix_tree_layers) · [`find_tree_automaton`](#find_tree_automaton) · [`MaxPlusAutomaton`](#maxplusautomaton) · [`find_max_plus_automaton`](#find_max_plus_automaton) · [`FPSAutomaton`](#fpsautomaton) · [`find_fps_automaton`](#find_fps_automaton) · [`WeightedFPSAutomaton`](#weightedfpsautomaton) · [`find_weighted_fps_automaton`](#find_weighted_fps_automaton)

## `TreeAutomaton`

[メソッド](#treeautomaton-メソッド) · [ソース](../structured_automaton.py#L28)

演算ごとの双線形写像を表すテンソルで順序付き二分木を畳み込みます。

後置記法では葉と演算をそれぞれハッシュ可能な1要素で表します。`ab*` の左の子は a です。根付き木では、各頂点を葉で初期化し、combine で子を1つずつ結合します。

グラフ形式では葉の記号が頂点ラベルに、結合演算の記号が辺ラベルに対応します。頂点が複数種類なら頂点番号順にラベルを渡します。辺が複数種類なら隣接リストには両方向に (隣の頂点, ラベル)、辺のリストには (u, v, ラベル)、親配列には (親, ラベル) を書きます。親配列の根は (-1, None) です。1 種類のときは従来のラベルなしの形式です。子の順序はそれぞれ隣接リストの順、辺の出現順、頂点番号の昇順です。

```python
TreeAutomaton(
    leaves: Mapping[Symbol, Sequence[int]],
    tensors: Mapping[Symbol, Sequence[Sequence[Sequence[int]]]],
    final: Sequence[int],
    mod: int = 998244353,
    tree_format: TreeFormat = 'postfix',
)
```

**空間計算量** — 葉が b 種類、演算が m 種類、次元が d のとき O(b d + m d³)。

### `TreeAutomaton` メソッド

| メンバー | 概要 |
| --- | --- |
| [`combine`](#treeautomatoncombine) | left[i] right[j] と tensor[i][j][k] の縮約を、非零要素数を E として O(d + E) 時間で計算します。 |
| [`output`](#treeautomatonoutput) | 終端ベクトルを O(d) 時間で適用します。 |
| [`evaluate`](#treeautomatonevaluate) | 再帰を使わず O(n (1 + d + E)) 時間で評価します。呼び出しごとに tree_format を変更できます。 |
| [`fold`](#treeautomatonfold) | 最終ベクトルを適用する前の根の状態を返します。引数と計算量は evaluate と同じです。 |

### `TreeAutomaton.combine`

[TreeAutomaton のメソッド](#treeautomaton-メソッド) · [ソース](../structured_automaton.py#L72)

```python
combine(left: Sequence[int], right: Sequence[int], op: Symbol = '*') -> list[int]
```

left[i] right[j] と tensor[i][j][k] の縮約を、非零要素数を E として O(d + E) 時間で計算します。

### `TreeAutomaton.output`

[TreeAutomaton のメソッド](#treeautomaton-メソッド) · [ソース](../structured_automaton.py#L81)

```python
output(state: Sequence[int]) -> int
```

終端ベクトルを O(d) 時間で適用します。

### `TreeAutomaton.evaluate`

[TreeAutomaton のメソッド](#treeautomaton-メソッド) · [ソース](../structured_automaton.py#L87)

```python
evaluate(
    tree: Iterable[Symbol] | GraphTree,
    *,
    tree_format: TreeFormat | None = None,
    root: int | None = None,
    labels: Iterable[Symbol] | None = None,
) -> int
```

再帰を使わず O(n (1 + d + E)) 時間で評価します。呼び出しごとに tree_format を変更できます。

隣接リストと辺のリストでは既定の根が 0 です。親配列では配列から根が決まります。頂点ラベルは labels= で指定するか、木と組にして (tree, labels) と渡せます。

### `TreeAutomaton.fold`

[TreeAutomaton のメソッド](#treeautomaton-メソッド) · [ソース](../structured_automaton.py#L96)

```python
fold(
    tree: Iterable[Symbol] | GraphTree,
    *,
    tree_format: TreeFormat | None = None,
    root: int | None = None,
    labels: Iterable[Symbol] | None = None,
) -> Sequence[int]
```

最終ベクトルを適用する前の根の状態を返します。引数と計算量は evaluate と同じです。

## `postfix_tree_layers`

[ソース](../structured_automaton.py#L123)

ラベル付きの木を後置記法で列挙し、葉から始めて二項演算の個数ごとにまとめます。

ラベルの指定が両方とも文字列なら各木を文字列で、それ以外ならタプルで返します。

```python
postfix_tree_layers(
    leaves: Iterable[Symbol],
    max_nodes: int,
    *,
    operations: Iterable[Symbol] = '*',
    max_trees: int = 10000,
) -> list[list[str]] | list[list[tuple[Symbol, ...]]]
```

**時間計算量** — 木の総数を N として時間・空間ともに O(N (max_nodes+1))。

## `find_tree_automaton`

[ソース](../structured_automaton.py#L170)

二項演算が max_nodes 回以下のすべての木を後置記法で与え、双線形な結合則を復元します。

tree_format="postfix" では、葉と演算に重複のない有限集合からハッシュ可能な記号を指定します。両方が文字列なら愚直解に文字列を、それ以外ではタプルを渡します。"adjacency"、"edges"、"parent" では根の 0 から行きがけ順に番号を振り、新しいリストを毎回渡します。葉が複数種類なら愚直解は naive(tree, labels) です。leaves が文字列なら labels も文字列、それ以外ではタプルです。演算が複数種類なら辺にラベルが付きます。頂点と辺で同じラベルも使えます。ラベルと子の順序を保って頂点番号を振り直しても、答えが変わらないことが必要です。n 頂点の木は n-1 回の演算に対応します。

max_nodes の既定値は 7 です。ラベル付きのグラフ形式では max_trees を超えないように既定値を引き下げます。明示する場合は列挙数が上限に収まる値を指定してください。

穴が1つある木に各部分木を埋め込んで答えを調べます。基底の任意の2本を結合して調べられるよう、部分木のサイズ r と穴のある木のサイズ s が 2r+1+s = max_nodes を満たす分割を試します。全観測値を再現できなければ None を返します。真の次元の既知の上界と階数が一致すれば復元結果を保証できます。

```python
find_tree_automaton(
    naive: Callable[..., int],
    leaves: Iterable[Symbol] = 'x',
    max_nodes: int | None = None,
    *,
    operations: Iterable[Symbol] = '*',
    max_dimension: int = 16,
    max_trees: int = 10000,
    mod: int | None = None,
    tree_format: TreeFormat = 'postfix',
) -> TreeAutomaton[Symbol] | None
```

**使用例**

```python
from cplib.mathematics import find_tree_automaton

model = find_tree_automaton(lambda t: t.count('x'))
model.dimension, model.evaluate('xx*xx**')  # => (2, 4)
model = find_tree_automaton(len, tree_format='parent')
model.evaluate([-1, 0, 0]), model.evaluate([(0, 1)], tree_format='edges')  # => (3, 2)
```

**時間計算量**

愚直解を N 回呼び出します。部分木が R 本、穴のある木が C 本、L = max_nodes、演算が m 種類のとき、分割ごとに O((R+m d²) (d+1) (C (L+1) + d+1) + N (L+1) (1+d+m d³))。

**空間計算量** — 列挙する木の総数を N として O(N (L+1)² + (d+1) (C+d+1) + m d³)。

## `MaxPlusAutomaton`

[メソッド](#maxplusautomaton-メソッド) · [ソース](../structured_automaton.py#L254)

経路上の整数の重みの和を最大化します。到達不能な状態は None で表します。

```python
MaxPlusAutomaton(
    initial: Sequence[int | None],
    matrices: Mapping[Symbol, Sequence[Sequence[int | None]]],
    final: Sequence[int | None],
)
```

**空間計算量** — 文字が b 種類、次元が d のとき O(b d²)。

### `MaxPlusAutomaton` メソッド

| メンバー | 概要 |
| --- | --- |
| [`compose`](#maxplusautomatoncompose) | max-plus 遷移を入力順に O(d³) 時間で合成します。 |
| [`evaluate_product`](#maxplusautomatonevaluate_product) | 遷移積に初期・終了スコアを適用し、O(d²) 時間で答えを求めます。 |
| [`step`](#maxplusautomatonstep) | 有限の重みを持つ遷移の数を E として O(d + E) 時間で状態を進めます。 |
| [`evaluate`](#maxplusautomatonevaluate) | 受理する経路の最大得点を O(d + len(word) (d + E)) 時間で返します。 |
| [`output`](#maxplusautomatonoutput) | 終端の得点を O(d) 時間で適用し、到達不能なら None を返します。 |

### `MaxPlusAutomaton.compose`

[MaxPlusAutomaton のメソッド](#maxplusautomaton-メソッド) · [ソース](../structured_automaton.py#L279)

```python
compose(
    left: tuple[tuple[_Score, ...], ...],
    right: tuple[tuple[_Score, ...], ...],
) -> tuple[tuple[_Score, ...], ...]
```

max-plus 遷移を入力順に O(d³) 時間で合成します。

### `MaxPlusAutomaton.evaluate_product`

[MaxPlusAutomaton のメソッド](#maxplusautomaton-メソッド) · [ソース](../structured_automaton.py#L287)

```python
evaluate_product(matrix: Sequence[Sequence[_Score]]) -> _Score
```

遷移積に初期・終了スコアを適用し、O(d²) 時間で答えを求めます。

### `MaxPlusAutomaton.step`

[MaxPlusAutomaton のメソッド](#maxplusautomaton-メソッド) · [ソース](../structured_automaton.py#L294)

```python
step(state: Sequence[int | None], c: Symbol) -> list[int | None]
```

有限の重みを持つ遷移の数を E として O(d + E) 時間で状態を進めます。

### `MaxPlusAutomaton.evaluate`

[MaxPlusAutomaton のメソッド](#maxplusautomaton-メソッド) · [ソース](../structured_automaton.py#L305)

```python
evaluate(word: Iterable[Symbol]) -> int | None
```

受理する経路の最大得点を O(d + len(word) (d + E)) 時間で返します。

### `MaxPlusAutomaton.output`

[MaxPlusAutomaton のメソッド](#maxplusautomaton-メソッド) · [ソース](../structured_automaton.py#L312)

```python
output(state: Sequence[int | None]) -> int | None
```

終端の得点を O(d) 時間で適用し、到達不能なら None を返します。

## `find_max_plus_automaton`

[ソース](../structured_automaton.py#L397)

短い文字列から max-plus オートマトンを推測します。負の無限大は None で表します。

アルファベットに文字列を指定すると、愚直解には文字列が渡されます。ハッシュ可能な要素からなる他の有限のイテラブルを指定すると、アルファベットの重複を除いて列挙したタプルが渡されます。

既存の行にそれぞれ定数を足して列ごとに最大値を取っても表せない接頭辞の行を残します。探索範囲に限りがあるため、より小さい表現を見落とすことがあります。全サンプルを再現できる範囲で辺を貪欲に削除します。長い文字列で一致する保証はありません。最小化では有限のコストの符号を反転してください。

```python
find_max_plus_automaton(
    naive: Callable[[str], int | None] | Callable[[tuple[Symbol, ...]], int | None],
    alphabet: Iterable[Symbol],
    max_length: int = 5,
    *,
    max_dimension: int = 16,
    max_words: int = 10000,
) -> MaxPlusAutomaton[Symbol] | None
```

**使用例**

```python
from cplib.mathematics import find_max_plus_automaton

model = find_max_plus_automaton(lambda s: s.count('a') - len(s), 'ab')
model.evaluate('abba')  # => -2
```

**時間計算量**

長さ L 以下の文字列が N 個、文字が b 種類、生成元が高々 d 個のとき、愚直解の呼び出し N 回と O(L N b d² (L+d²))。

**空間計算量** — O(N (L+d+1) + b d²).

## `FPSAutomaton`

[メソッド](#fpsautomaton-メソッド) · [ソース](../structured_automaton.py#L481)

第1単位ベクトルから始め、各文字に対応する多項式行列を順に掛けます。

終端ベクトルの各成分も多項式です。係数は次数の昇順に並べ、零多項式は空リストで表します。評価後は2つの大域的な法を元に戻します。

```python
FPSAutomaton(
    matrices: Mapping[Symbol, Sequence[Sequence[Sequence[int]]]],
    final: Sequence[Sequence[int]],
    mod: int = 998244353,
)
```

**空間計算量** — 文字が b 種類、状態が d 個、保持する多項式の最大次数が h のとき O(b d² (h+1))。

### `FPSAutomaton` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`factors`](#fpsautomatonfactors) | 1 状態のモデルから、指定された順序で遷移の因子を取り出します。 | 各記号につき遷移の取得と係数のコピーが 1 回ずつ。 |
| [`sum_products`](#fpsautomatonsum_products) | 各記号の出現回数で指定した列について、1 状態の出力を定数倍して足し合わせます。 | — |
| [`evaluate`](#fpsautomatonevaluate) | 分割統治で計算し、末尾の零を除いた係数列を返します。x**precision を法として打ち切ることもできます。 | 長さを n、多項式の乗算コストを M として O(d³ M((n+1)(h+1)) log(n+2))。 |
| [`evaluate_repeated`](#fpsautomatonevaluate_repeated) | 多項式の遷移行列の区間積をべき乗します。低次の項だけを残すこともできます。 | 区間積を1回求め、指定した精度または積の全長までの多項式乗算を O(d³ log(count+1)) 回行います。 |

### `FPSAutomaton.factors`

[FPSAutomaton のメソッド](#fpsautomaton-メソッド) · [ソース](../structured_automaton.py#L507)

```python
factors(symbols: Iterable[Symbol]) -> list[list[int]]
```

1 状態のモデルから、指定された順序で遷移の因子を取り出します。

記号列に対する出力は、これらの因子の積に空列での出力を掛けたものです。重み付き記号には補間点以外の重みも指定できます。

**時間計算量** — 各記号につき遷移の取得と係数のコピーが 1 回ずつ。

### `FPSAutomaton.sum_products`

[FPSAutomaton のメソッド](#fpsautomaton-メソッド) · [ソース](../structured_automaton.py#L520)

```python
sum_products(
    symbols: Iterable[Symbol],
    terms: Iterable[tuple[int, Sequence[int]]],
    *,
    precision: int | None = None,
) -> list[int]
```

各記号の出現回数で指定した列について、1 状態の出力を定数倍して足し合わせます。

各項は定数倍の係数と、指定した記号ごとの出現回数の組です。終端の多項式は各列に 1 回掛かります。打ち切り精度、項の順序、計算量は sum_polynomial_powers を参照してください。

**使用例**

```python
from cplib.mathematics import FPSAutomaton

model = FPSAutomaton({'a': [[[1, 1]]], 'b': [[[0, 1]]]}, [[2]])
model.sum_products('ab', [(1, [2, 0]), (3, [0, 1])])  # => [2, 10, 2]
```

### `FPSAutomaton.evaluate`

[FPSAutomaton のメソッド](#fpsautomaton-メソッド) · [ソース](../structured_automaton.py#L547)

```python
evaluate(word: Iterable[Symbol], *, precision: int | None = None) -> list[int]
```

分割統治で計算し、末尾の零を除いた係数列を返します。x**precision を法として打ち切ることもできます。

**時間計算量** — 長さを n、多項式の乗算コストを M として O(d³ M((n+1)(h+1)) log(n+2))。

### `FPSAutomaton.evaluate_repeated`

[FPSAutomaton のメソッド](#fpsautomaton-メソッド) · [ソース](../structured_automaton.py#L555)

```python
evaluate_repeated(
    word: Iterable[Symbol],
    count: int,
    *,
    precision: int | None = None,
) -> list[int]
```

多項式の遷移行列の区間積をべき乗します。低次の項だけを残すこともできます。

**時間計算量**

区間積を1回求め、指定した精度または積の全長までの多項式乗算を O(d³ log(count+1)) 回行います。

## `find_fps_automaton`

[ソース](../structured_automaton.py#L626)

短い文字列の答えの全係数から多項式の遷移行列を推測します。

アルファベットに文字列を指定すると、愚直解には文字列が渡されます。ハッシュ可能な要素からなる他の有限のイテラブルを指定すると、アルファベットの重複を除いて列挙したタプルが渡されます。

接頭辞 p ごとに各接尾辞 q の多項式 f(pq) の係数を並べ、0 <= j <= max_degree の x**j f(pq) が張る空間で遷移を求めます。定数項が零でも使えます。省略した高次の係数は零とみなします。全サンプルを再現できる接頭辞の基底が見つからなければ None を返します。

```python
find_fps_automaton(
    naive: Callable[[str], Sequence[int]] | Callable[[tuple[Symbol, ...]], Sequence[int]],
    alphabet: Iterable[Symbol],
    max_length: int = 5,
    *,
    max_degree: int = 1,
    max_dimension: int = 8,
    max_words: int = 10000,
    mod: int | None = None,
) -> FPSAutomaton[Symbol] | None
```

**使用例**

```python
from cplib.mathematics import find_fps_automaton

from math import comb
model = find_fps_automaton(lambda w: [comb(len(w), i) for i in range(len(w)+1)], 'a')
model.evaluate_repeated('a', 100, precision=3)  # => [1, 100, 4950]
```

**時間計算量**

愚直解を N 回呼び出します。接頭辞が R 個、接尾辞が C 個、文字が b 種類のとき、分割ごとに O((R+b d) D (C K + D)) と再検算のコストがかかります。状態数を d として D = d (max_degree+1)、K はサンプルの係数列の最大長に max_degree を足した値です。

**空間計算量** — O(N (max_length+K) + D (C K + D + b d)) に評価用の作業領域を加えた量。

## `WeightedFPSAutomaton`

[メソッド](#weightedfpsautomaton-メソッド) · [ソース](../structured_automaton.py#L707)

各成分が整数の重みにも依存する多項式行列を評価します。

各キー (記号, 重み) に標本点での遷移を指定します。記号ごとに保存した法の下で各係数を指定の重みに補間します。記号が文字列の場合も入力は (記号, 重み) の組の列です。

```python
WeightedFPSAutomaton(
    matrices: Mapping[tuple[Symbol, int], Sequence[Sequence[Sequence[int]]]],
    final: Sequence[Sequence[int]],
    mod: int = 998244353,
)
```

**空間計算量** — 標本の組数 b、次元 d、FPS の次数 h に対して O(b d² (h+1)) です。

### `WeightedFPSAutomaton` メソッド

[`FPSAutomaton`](#fpsautomaton) のメソッドを継承します。

## `find_weighted_fps_automaton`

[ソース](../structured_automaton.py#L763)

各記号の重みに関して多項式となる FPS の遷移を復元します。

素数を法として相異なる weight_degree+1 個の標本点を使います。既定では 0 からの連続整数です。max_degree は各遷移の FPS の次数上限です。全標本を同じ基底で復元します。別の重みを検算に含めて補間の仮定を確認してください。検算の不一致や復元失敗の場合は None を返します。

```python
find_weighted_fps_automaton(
    naive: Callable[[tuple[tuple[Symbol, int], ...]], Sequence[int]],
    alphabet: Iterable[Symbol],
    weight_degree: int = 1,
    max_length: int = 4,
    *,
    nodes: Sequence[int] | None = None,
    max_degree: int = 1,
    max_dimension: int = 8,
    max_words: int = 10000,
    mod: int | None = None,
    checks: Iterable[tuple[Iterable[tuple[Symbol, int]], Sequence[int]]] = (),
) -> WeightedFPSAutomaton[Symbol] | None
```

**使用例**

```python
from cplib.mathematics import find_weighted_fps_automaton

def naive(word):
    from math import prod
    return [0]*len(word) + [prod(w for _, w in word)]
model = find_weighted_fps_automaton(naive, 'a')
model.evaluate([('a', 3), ('a', 7)])  # => [0, 0, 21]
```

**時間計算量**

直積アルファベット上での find_fps_automaton 1回分と、記号数 b、標本点数 t に対する O(b t²)、検算の計算時間です。次元 d の評価では新しい重みごとに O(t d² (max_degree+1)) が加わります。

**空間計算量** — b t 種類の記号に対する FPS 推測の作業領域と、返すモデルの領域です。
