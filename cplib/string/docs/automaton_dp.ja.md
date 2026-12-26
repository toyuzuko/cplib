<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.string.automaton_dp

[English](automaton_dp.md)

[パッケージガイド](../README.ja.md) · [ソース](../automaton_dp.py)

[`AutomatonDP`](#automatondp) · [`count_avoiding`](#count_avoiding)

## `AutomatonDP`

[メソッド](#automatondp-メソッド) · [ソース](../automaton_dp.py#L14)

受理される文字列を数えるため、遷移先が同じ文字をまとめます。

各状態に 1 行、使用可能な文字ごとに遷移先を 1 つ指定します。遷移を拒否するには -1 を使います。同じ遷移先が複数回現れる場合は、その回数だけ数えます。a-z に対する完全な AhoCorasick オートマトンには、構築済みのトライを渡してください。

```python
AutomatonDP(transitions: Sequence[Iterable[int]])
```

**時間計算量** — 期待 O(入力サイズ)

**空間計算量** — 状態数を V、まとめた遷移の数を E として O(V + E)

**使用例**

```python
from cplib.string import AutomatonDP

dp = AutomatonDP([[0, 1], [0, -1]])  # no consecutive ones
dp.counts(4)  # => [5, 3]
```

### `AutomatonDP` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`transition_matrix`](#automatondptransition_matrix) | 列ベクトルを使った DP 向けに、遷移元 source から遷移先 dest に移る方法の数を M[dest][source] に格納した整数行列を返します。 | O(V²) |
| [`counts`](#automatondpcounts) | 開始状態から length ステップで各状態に到達する経路の個数を数え、mod で割った余りを返します。頂点や辺を繰り返し通る経路も含めます。 | O(V + length * (V + E))、power を使う場合は O(V³ log(length + 1) + V²) |
| [`count_total`](#automatondpcount_total) | 全状態への歩道数の合計を求めます。 | 漸化式を使うときは O(V(V + E) + M(V) log(length+2))、それ以外は `counts` と同じです。 |
| [`count_covering`](#automatondpcount_covering) | 開始状態も含め、通過した状態のマスクの論理和ですべてのビットが立つ経路を数えます。同じ状態や辺を繰り返し通っても構いません。 | O((V + length * (V + E)) * 2^bits) |

### `AutomatonDP.transition_matrix`

[AutomatonDP のメソッド](#automatondp-メソッド) · [ソース](../automaton_dp.py#L46)

```python
transition_matrix() -> list[list[int]]
```

列ベクトルを使った DP 向けに、遷移元 source から遷移先 dest に移る方法の数を M[dest][source] に格納した整数行列を返します。

**時間計算量** — O(V²)

**使用例**

```python
from cplib.string import AutomatonDP

AutomatonDP([[0, 1, 1], [0, -1, -1]]).transition_matrix()  # => [[1, 1], [2, 0]]
```

### `AutomatonDP.counts`

[AutomatonDP のメソッド](#automatondp-メソッド) · [ソース](../automaton_dp.py#L68)

```python
counts(length: int, mod: int = 998244353, *, start: int = 0, power: bool = False) -> list[int]
```

開始状態から length ステップで各状態に到達する経路の個数を数え、mod で割った余りを返します。頂点や辺を繰り返し通る経路も含めます。

状態数が少なく遷移回数が多い場合は power=True を使います。

**時間計算量** — O(V + length * (V + E))、power を使う場合は O(V³ log(length + 1) + V²)

**空間計算量** — O(V)、power を使う場合は O(V²)

**使用例**

```python
from cplib.string import AutomatonDP

AutomatonDP([[0, 0]]).counts(100, 1000, power=True)  # => [376]
```

### `AutomatonDP.count_total`

[AutomatonDP のメソッド](#automatondp-メソッド) · [ソース](../automaton_dp.py#L102)

```python
count_total(length: int, mod: int = 998244353, *, start: int = 0, power: bool = False) -> int
```

全状態への歩道数の合計を求めます。

`power=True` で歩数が大きく、mod が現在の FPS の素数法と一致する場合は、次数の上限が分かっている線形漸化式を使えます。その他の法では `counts` を使います。FPS と公開の行列クラスの法は変更しません。

**時間計算量** — 漸化式を使うときは O(V(V + E) + M(V) log(length+2))、それ以外は `counts` と同じです。

**使用例**

```python
from cplib.string import AutomatonDP

AutomatonDP([[0, 1], [0, -1]]).count_total(4, power=True)  # => 8
```

### `AutomatonDP.count_covering`

[AutomatonDP のメソッド](#automatondp-メソッド) · [ソース](../automaton_dp.py#L133)

```python
count_covering(
    length: int,
    masks: Sequence[int],
    bits: int,
    mod: int = 998244353,
    *,
    start: int = 0,
) -> int
```

開始状態も含め、通過した状態のマスクの論理和ですべてのビットが立つ経路を数えます。同じ状態や辺を繰り返し通っても構いません。

各状態に 1 つのマスクを割り当てます。ビットの添字は 0 から bits-1 です。満たすべき条件の種類が少ない場合に適しています。

**時間計算量** — O((V + length * (V + E)) * 2^bits)

**空間計算量** — O(V * 2^bits)

**使用例**

```python
from cplib.string import AutomatonDP

dp = AutomatonDP([[0, 1], [0, 1]])
dp.count_covering(3, [0, 1], 1)  # => 7
```

## `count_avoiding`

[ソース](../automaton_dp.py#L169)

指定した英小文字のパターンをどれも含まない文字列の個数を mod を法として求めます。

アルファベットの文字はすべて異なる小文字 ASCII 文字でなければなりません。アルファベットに含まれない文字を含むパターンは無視されます。空のパターンは空文字列を含むすべての文字列を禁止します。到達可能な安全状態だけを保持します。長さが大きく V が小さい場合は power=True を指定してください。

```python
count_avoiding(
    length: int,
    patterns: Iterable[str],
    alphabet: str,
    mod: int = 998244353,
    *,
    power: bool = False,
) -> int
```

**時間計算量**

パターンの総長を L、安全状態の数を V、まとめた辺の数を E として、O(L + length * (V + E))。power を使う場合は O(L + V³ log(length + 1) + V²)。

**空間計算量** — O(L + V)、power を使う場合は O(L + V²)

**使用例**

```python
from cplib.string import count_avoiding

count_avoiding(4, ['aa'], 'ab')  # => 8
count_avoiding(20, ['aa'], 'ab', power=True)  # => 17711
```
