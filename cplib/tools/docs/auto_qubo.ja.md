<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.tools.auto_qubo

[English](auto_qubo.md)

[パッケージガイド](../README.ja.md) · [ソース](../auto_qubo.py)

[`BinaryOptimizationResult`](#binaryoptimizationresult) · [`auto_qubo`](#auto_qubo)

## `BinaryOptimizationResult`

[メソッド](#binaryoptimizationresult-メソッド) · [ソース](../auto_qubo.py#L18)

最適値と元の二値変数への割り当て。利用可能な解法がない場合は FAILED。

```python
BinaryOptimizationResult(
    status: Literal['PROVEN', 'FAILED'],
    value: int | None,
    assignment: list[int] | None,
    method: _Method | None,
    remaining: int,
    width: int | None = None,
    states: int = 0,
)
```

**空間計算量** — O(n)

### `BinaryOptimizationResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`report`](#binaryoptimizationresultreport) | 選んだ解法か、解けなかった理由を説明します。 |

### `BinaryOptimizationResult.report`

[BinaryOptimizationResult のメソッド](#binaryoptimizationresult-メソッド) · [ソース](../auto_qubo.py#L33)

```python
report() -> str
```

選んだ解法か、解けなかった理由を説明します。

## `auto_qubo`

[ソース](../auto_qubo.py#L84)

n 個の二値変数の整数得点の和を最適化します。一部の値を固定できます。

0 始まりの変数に対して (i, score) と (i, j, score) の項を渡します。関数は同じ入力に同じ値を返してください。逆向きや重複した変数対の項も合算します。

まず隣接する変数が 2 個以下の変数を消去します。残った r 変数に対して変数反転と最小カットを試し、次に木分解上の変数消去を試します。max_width と max_states で分解幅と全バッグの総状態数を制限します。treewidth_dp で解けた場合は残ったグラフの分解幅と総状態数を結果に記録します。

DP が上限を超え、r <= max_sat_variables なら重み付き Max-SAT で厳密解を求めます。max_states と max_sat_variables をともに 0 にすると、指数時間を要する両方の手法を無効にできます。FAILED は有効な手法で上限内に解けなかったことを表します。

```python
auto_qubo(
    n: int,
    *,
    fixed: Mapping[int, int] | None = None,
    unary: Iterable[tuple[int, Callable[[int], int]]] = (),
    pairwise: Iterable[tuple[int, int, Callable[[int, int], int]]] = (),
    objective: Literal['max', 'min'] = 'max',
    max_width: int = 12,
    max_states: int = 1 << 22,
    max_sat_variables: int = 16,
) -> BinaryOptimizationResult
```

**時間計算量**

項数 m に対し、変数消去は期待 O(n+m)、最小カットは O((r+2)^2 (r+m)) です。最小カットに帰着できない場合、幅の上限 w に対して木分解の構築は期待 O(m+r (w+1) (w+log(r+1)))、DP は期待 O((r+m) 2^w) です。Max-SAT を使う場合は O(2^r (r+m)) 回のビット集合演算を行います。

**空間計算量** — DP では O(n+m+r w+max_states)。Max-SAT では O(n+m) に加えて O(r (r+m)) ビット。

**使用例**

```python
from cplib.tools.auto_qubo import auto_qubo

auto_qubo(2, fixed={0: 1}, pairwise=[(0, 1, lambda x, y: x != y)]).assignment  # => [1, 0]
```
