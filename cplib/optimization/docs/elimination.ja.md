<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization.elimination

[English](elimination.md)

[パッケージガイド](../README.ja.md) · [ソース](../elimination.py)

[`EliminationResult`](#eliminationresult) · [`variable_elimination`](#variable_elimination)

## `EliminationResult`

[ソース](../elimination.py#L16)

最適値、それを達成する割り当ての一例、木分解、全バッグの総状態数を保持します。

```python
EliminationResult(
    value: int,
    assignment: list[int],
    decomposition: TreeDecomposition,
    states: int,
)
```

**空間計算量** — 変数の個数 n、幅 w に対して O(n (w+1))。

## `variable_elimination`

[ソース](../elimination.py#L52)

有限個の値を取る変数に対し、整数得点表の総和を最適化し、割り当てを復元します。

変数 i は 0 から domain_sizes[i]-1 までの値を取ります。各項は (scope, table) で、scope に重複のない変数番号列、table に最後の変数が最も速く変化する itertools.product 順の得点を指定します。空の scope は定数項を表します。

木分解の自動構築では各 scope の変数同士をすべて結びます。分解を再利用する場合、各 scope がいずれかのバッグに収まる必要があります。幅か全バッグの総状態数が上限を超えると None を返します。消去順をヒューリスティックに選んだ場合も、返す最適値は厳密です。

```python
variable_elimination(
    domain_sizes: Sequence[int],
    factors: Iterable[tuple[Sequence[int], Sequence[int]]],
    *,
    objective: Literal['min', 'max'] = 'min',
    decomposition: TreeDecomposition | None = None,
    max_width: int = 12,
    max_states: int = 1 << 22,
) -> EliminationResult | None
```

**時間計算量**

木分解の構築に加え、入力サイズ L、各バッグの大きさ b、状態数 s、子から届く表を含む処理項数 f に対して期待 O(L + Σ (1+f) (b+s))。総和は全バッグについて取ります。

**空間計算量** — O(L + 全バッグの大きさの総和 + 全バッグの状態数の総和)。

**使用例**

```python
from cplib.optimization import variable_elimination

r = variable_elimination([2, 3], [((0, 1), [5, 3, 7, 4, 6, -2])])
r.value, r.assignment  # => (-2, [1, 2])
```
