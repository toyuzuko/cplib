<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization.sat

[English](sat.md)

[パッケージガイド](../README.ja.md) · [ソース](../sat.py)

[`TwoSatResult`](#twosatresult) · [`TwoSatSolver`](#twosatsolver) · [`ThreeSatResult`](#threesatresult) · [`CnfSatResult`](#cnfsatresult) · [`ThreeSatSolver`](#threesatsolver) · [`CnfSatSolver`](#cnfsatsolver) · [`MaxSatResult`](#maxsatresult) · [`MaxSatSolver`](#maxsatsolver)

## `TwoSatResult`

[メソッド](#twosatresult-メソッド) · [ソース](../sat.py#L13)

2-SAT の求解結果。

```python
TwoSatResult(satisfiable: bool, assignment: list[bool] | None)
```

| 属性 | 説明 |
| --- | --- |
| `satisfiable` | 論理式が充足可能かどうか。 |
| `assignment` | 充足可能なら各変数に割り当てる真偽値、充足不能なら ``None``。 |

**空間計算量** — 割り当てがある場合は ``O(n)``。

**使用例**

```python
from cplib.optimization import TwoSatSolver

solver = TwoSatSolver(1)
solver.add_clause(0, True, 0, True)
solver.solve().assignment  # => [True]
```

### `TwoSatResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`__bool__`](#twosatresult__bool__) | 真偽値として評価したときに、充足可能かどうかを返します。 |
| [`__repr__`](#twosatresult__repr__) | — |

### `TwoSatResult.__bool__`

[TwoSatResult のメソッド](#twosatresult-メソッド) · [ソース](../sat.py#L32)

```python
__bool__() -> bool
```

真偽値として評価したときに、充足可能かどうかを返します。

### `TwoSatResult.__repr__`

[TwoSatResult のメソッド](#twosatresult-メソッド) · [ソース](../sat.py#L36)

```python
__repr__() -> str
```

## `TwoSatSolver`

[メソッド](#twosatsolver-メソッド) · [ソース](../sat.py#L40) · [Library Checker · two_sat](../../../test/library_checker/two_sat.test.py)

強連結成分に基づく 2-SAT ソルバー。

含意グラフには ``2 * n`` 個の頂点があり、それぞれが 1 つのリテラルに対応しています。

```python
TwoSatSolver(n: int)
```

``n`` 個の真偽変数に対するソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 変数 ``x_0, ..., x_{n-1}`` の数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が負の場合。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `n` | 真偽変数の数。 |

**空間計算量** — ``O(n + m)``

**使用例**

```python
from cplib.optimization import TwoSatSolver

solver = TwoSatSolver(2)
solver.add_clause(0, True, 1, True)
solver.add_clause(0, False, 1, True)
solver.add_clause(0, True, 1, False)
result = solver.solve()
result.satisfiable  # => True
```

### `TwoSatSolver` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_clause`](#twosatsolveradd_clause) | 節 ``(x_i = f) OR (x_j = g)`` を追加します。 | ``O(1)`` |
| [`solve`](#twosatsolversolve) | 保存された 2-SAT インスタンスを解きます。 | ``O(n + m)`` |

### `TwoSatSolver.add_clause`

[TwoSatSolver のメソッド](#twosatsolver-メソッド) · [ソース](../sat.py#L82)

```python
add_clause(i: int, f: bool, j: int, g: bool) -> None
```

節 ``(x_i = f) OR (x_j = g)`` を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 最初の変数の添字。 |
| `f` | `bool` | 1 番目のリテラルが真になる変数の値。 |
| `j` | `int` | 2 番目の変数の添字。 |
| `g` | `bool` | 2 番目のリテラルが真になる変数の値。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 変数の添字が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — ``O(1)``

### `TwoSatSolver.solve`

[TwoSatSolver のメソッド](#twosatsolver-メソッド) · [ソース](../sat.py#L123)

```python
solve() -> TwoSatResult
```

保存された 2-SAT インスタンスを解きます。

**戻り値**

充足可能かどうかと、充足可能な場合は条件を満たす割り当てを 1 つ含む ``TwoSatResult``。

**時間計算量** — ``O(n + m)``

## `ThreeSatResult`

[メソッド](#threesatresult-メソッド) · [ソース](../sat.py#L147)

3-SAT の求解結果。

```python
ThreeSatResult(satisfiable: bool, assignment: list[bool] | None)
```

| 属性 | 説明 |
| --- | --- |
| `satisfiable` | 論理式が充足可能かどうか。 |
| `assignment` | 充足可能なら各変数に割り当てる真偽値、充足不能なら ``None``。 |

**空間計算量** — 割り当てがある場合は ``O(n)``。

**使用例**

```python
from cplib.optimization import ThreeSatSolver

solver = ThreeSatSolver(1)
solver.add_clause(0, False, 0, False, 0, False)
solver.solve().assignment  # => [False]
```

### `ThreeSatResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`__bool__`](#threesatresult__bool__) | 真偽値として評価したときに、充足可能かどうかを返します。 |
| [`__repr__`](#threesatresult__repr__) | — |

### `ThreeSatResult.__bool__`

[ThreeSatResult のメソッド](#threesatresult-メソッド) · [ソース](../sat.py#L167)

```python
__bool__() -> bool
```

真偽値として評価したときに、充足可能かどうかを返します。

### `ThreeSatResult.__repr__`

[ThreeSatResult のメソッド](#threesatresult-メソッド) · [ソース](../sat.py#L171)

```python
__repr__() -> str
```

## `CnfSatResult`

[メソッド](#cnfsatresult-メソッド) · [ソース](../sat.py#L175)

3-SAT への帰着で解いた一般の CNF-SAT の結果。

```python
CnfSatResult(satisfiable: bool, assignment: list[bool] | None)
```

| 属性 | 説明 |
| --- | --- |
| `satisfiable` | 論理式が充足可能かどうか。 |
| `assignment` | 充足可能なら元の各変数に割り当てる真偽値、充足不能なら ``None``。 |

**空間計算量** — 割り当てがある場合は ``O(n)``。

**使用例**

```python
from cplib.optimization import CnfSatSolver

solver = CnfSatSolver(1)
solver.add_clause([(0, True)])
solver.add_clause([(0, False)])
result = solver.solve()
result.satisfiable, result.assignment  # => (False, None)
```

### `CnfSatResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`__bool__`](#cnfsatresult__bool__) | — |
| [`__repr__`](#cnfsatresult__repr__) | — |

### `CnfSatResult.__bool__`

[CnfSatResult のメソッド](#cnfsatresult-メソッド) · [ソース](../sat.py#L197)

```python
__bool__() -> bool
```

### `CnfSatResult.__repr__`

[CnfSatResult のメソッド](#cnfsatresult-メソッド) · [ソース](../sat.py#L200)

```python
__repr__() -> str
```

## `ThreeSatSolver`

[メソッド](#threesatsolver-メソッド) · [ソース](../sat.py#L204) · [AOJ · magical_switches](../../../test/aoj/magical_switches.test.py)

単位伝播付きのバックトラック探索を反復処理で実装した 3-SAT ソルバー。

```python
ThreeSatSolver(n: int)
```

``n`` 個の真偽変数に対するソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 変数 ``x_0, ..., x_{n-1}`` の数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が負の場合。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `n` | 真偽変数の数。 |
| `_clauses` | 各節をリテラルのリストとして格納したもの。 |

**空間計算量** — ``O(n + m)``

**使用例**

```python
from cplib.optimization import ThreeSatSolver

solver = ThreeSatSolver(3)
solver.add_clause(0, True, 1, True, 2, True)
solver.add_clause(0, False, 1, True, 2, False)
# (x_0 OR x_1 OR x_2) AND (NOT x_0 OR x_1 OR NOT x_2) is satisfiable.
bool(solver.solve())  # => True
```

### `ThreeSatSolver` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_clause`](#threesatsolveradd_clause) | 節 ``(x_i = f) OR (x_j = g) OR (x_k = h)`` を追加します。 | ``O(1)`` |
| [`solve`](#threesatsolversolve) | 保存された 3-SAT インスタンスを解きます。 | 最悪時の時間計算量は ``O(m * 2^n)`` です。 |

### `ThreeSatSolver.add_clause`

[ThreeSatSolver のメソッド](#threesatsolver-メソッド) · [ソース](../sat.py#L243)

```python
add_clause(i: int, f: bool, j: int, g: bool, k: int, h: bool) -> None
```

節 ``(x_i = f) OR (x_j = g) OR (x_k = h)`` を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 最初の変数の添字。 |
| `f` | `bool` | 1 番目のリテラルが真になる変数の値。 |
| `j` | `int` | 2 番目の変数の添字。 |
| `g` | `bool` | 2 番目のリテラルが真になる変数の値。 |
| `k` | `int` | 3 番目の変数の添字。 |
| `h` | `bool` | 3 番目のリテラルが真になる変数の値。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 変数の添字が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — ``O(1)``

### `ThreeSatSolver.solve`

[ThreeSatSolver のメソッド](#threesatsolver-メソッド) · [ソース](../sat.py#L293)

```python
solve() -> ThreeSatResult
```

保存された 3-SAT インスタンスを解きます。

**戻り値**

充足可能かどうかと、充足可能な場合は条件を満たす割り当てを 1 つ含む ``ThreeSatResult``。

**時間計算量** — 最悪時の時間計算量は ``O(m * 2^n)`` です。

## `CnfSatSolver`

[メソッド](#cnfsatsolver-メソッド) · [ソース](../sat.py#L406)

Tseitin 型の変換で 3-SAT に帰着する一般の CNF-SAT ソルバー。

論理式は連言標準形（CNF）で与えます。各節に含めるリテラルの個数は任意です。ソルバーは、充足可能性が一致する 3-SAT の論理式に変換し、`ThreeSatSolver` を呼び出します。

リテラルは ``(variable_index, bool_value)`` として表現され、``x_i = bool_value`` という意味を持ちます。

```python
CnfSatSolver(n: int)
```

CNF-SAT ソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 元の真偽変数の数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が負の場合。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `n` | 元の真偽変数の数。 |
| `_clauses` | 保存された CNF 節。 |

**空間計算量** — ``O(n + L)`` となります。ここで ``L`` は格納されているリテラルの総数を表します。

**使用例**

```python
from cplib.optimization import CnfSatSolver

solver = CnfSatSolver(3)
solver.add_clause([(0, True), (1, False), (2, True), (1, True)])
solver.add_clause([(0, False), (1, True), (2, False)])
# (x_0 OR NOT x_1 OR x_2 OR x_1) AND (NOT x_0 OR x_1 OR NOT x_2) is satisfiable.
bool(solver.solve())  # => True
```

### `CnfSatSolver` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_clause`](#cnfsatsolveradd_clause) | 1 つの CNF 節を追加します。 | ``O(k)`` となります（ここで ``k`` は節の長さを表します）。 |
| [`solve`](#cnfsatsolversolve) | CNF-SAT のインスタンスを解きます。 | 3-SAT への帰着にかかる時間と、帰着後の問題を `ThreeSatSolver` で解く時間の合計。 |

### `CnfSatSolver.add_clause`

[CnfSatSolver のメソッド](#cnfsatsolver-メソッド) · [ソース](../sat.py#L452)

```python
add_clause(literals: list[tuple[int, bool]]) -> None
```

1 つの CNF 節を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `literals` | `list[tuple[int, bool]]` | ``(variable_index, bool_value)`` 形式で記述された節のリテラル。 |

**戻り値** — ``None``.

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 変数の添字が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — ``O(k)`` となります（ここで ``k`` は節の長さを表します）。

### `CnfSatSolver.solve`

[CnfSatSolver のメソッド](#cnfsatsolver-メソッド) · [ソース](../sat.py#L471)

```python
solve() -> CnfSatResult
```

CNF-SAT のインスタンスを解きます。

**戻り値** — 元の変数に対する解を表す ``CnfSatResult``。

**時間計算量**

3-SAT への帰着にかかる時間と、帰着後の問題を `ThreeSatSolver` で解く時間の合計。

## `MaxSatResult`

[メソッド](#maxsatresult-メソッド) · [ソース](../sat.py#L529)

満たしたソフト節の重みの最大合計と、その値を達成する割り当て。ハード節を同時に満たせない場合はどちらも None です。

```python
MaxSatResult(value: int | None, assignment: list[bool] | None)
```

**空間計算量** — 変数の数を n として O(n)。

**使用例**

```python
from cplib.optimization import MaxSatSolver

solver = MaxSatSolver(1)
solver.add_hard_clause([(0, False)])
solver.add_soft_clause([(0, True)], weight=5)
result = solver.solve()
result.value, result.assignment  # => (0, [False])
```

### `MaxSatResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`__bool__`](#maxsatresult__bool__) | — |

### `MaxSatResult.__bool__`

[MaxSatResult のメソッド](#maxsatresult-メソッド) · [ソース](../sat.py#L546)

```python
__bool__() -> bool
```

## `MaxSatSolver`

[メソッド](#maxsatsolver-メソッド) · [ソース](../sat.py#L550)

すべてのハード節を満たしつつ、満たしたソフト節の重みの合計を最大化します。

リテラルは CnfSatSolver と同じく (variable, desired_value) で指定します。ハード節の単位伝播と互いに矛盾するソフト単位節を使い、分枝限定法の探索を反復処理で行います。

```python
MaxSatSolver(n: int)
```

**時間計算量** — n に対して指数時間です。伝播 1 ラウンドごとに O(m) 回のビット集合演算を行います。

**空間計算量** — 重みを除いた場合、m 個の節と深さ優先探索スタック用に O(m*n + n^2) ビットが必要です。

**使用例**

```python
from cplib.optimization import MaxSatSolver

s = MaxSatSolver(2)
s.add_hard_clause([(0, False), (1, False)])
s.add_soft_clause([(0, True)], weight=10)
s.add_soft_clause([(1, True)], weight=7)
s.solve()  # => MaxSatResult(value=10, assignment=[True, False])
```

### `MaxSatSolver` メソッド

| メンバー | 概要 |
| --- | --- |
| [`add_hard_clause`](#maxsatsolveradd_hard_clause) | 指定したリテラルのうち少なくとも 1 つが真になることを要求します。 |
| [`add_soft_clause`](#maxsatsolveradd_soft_clause) | いずれかのリテラルが真なら、非負整数の重みをスコアに加えます。 |
| [`solve`](#maxsatsolversolve) | 厳密な最適解を返します。ハード節が矛盾する場合は、真偽値として評価すると偽になる結果を返します。 |

### `MaxSatSolver.add_hard_clause`

[MaxSatSolver のメソッド](#maxsatsolver-メソッド) · [ソース](../sat.py#L588)

```python
add_hard_clause(literals: Iterable[tuple[int, bool]]) -> None
```

指定したリテラルのうち少なくとも 1 つが真になることを要求します。

### `MaxSatSolver.add_soft_clause`

[MaxSatSolver のメソッド](#maxsatsolver-メソッド) · [ソース](../sat.py#L592)

```python
add_soft_clause(literals: Iterable[tuple[int, bool]], weight: int = 1) -> None
```

いずれかのリテラルが真なら、非負整数の重みをスコアに加えます。

### `MaxSatSolver.solve`

[MaxSatSolver のメソッド](#maxsatsolver-メソッド) · [ソース](../sat.py#L598)

```python
solve() -> MaxSatResult
```

厳密な最適解を返します。ハード節が矛盾する場合は、真偽値として評価すると偽になる結果を返します。
