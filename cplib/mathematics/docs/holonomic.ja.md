<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.holonomic

[English](holonomic.md)

[パッケージガイド](../README.ja.md) · [ソース](../holonomic.py)

[`polynomial_matrix_product`](#polynomial_matrix_product) · [`evaluate_polynomial_recurrence`](#evaluate_polynomial_recurrence)

## `polynomial_matrix_product`

[ソース](../holonomic.py#L20)

`FormalPowerSeriesMod` に設定した素数を法として、行列積 `A(start+n-1) ... A(start)` を返します。

```python
polynomial_matrix_product(
    matrix: Sequence[Sequence[Sequence[int]]],
    n: int,
    *,
    start: int = 0,
) -> list[list[int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `matrix` | `Sequence[Sequence[Sequence[int]]]` | 空でない正方行列 A。各成分には多項式の係数を昇べき順に並べたリストを指定します。 |
| `n` | `int` | 連続して掛ける行列の個数。0 の場合は単位行列を返します。 |
| `start` | `int` | 積の一番右の行列 A(start) に渡す引数。 |

**戻り値** — 列ベクトルに作用する剰余の密行列。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 長さが負、形状が不正、または法が素数でない場合。 |

**注意点**

等差数列上の補間を使ってブロックサイズを 2 倍にします。長さ p の周期を丸ごと繰り返す部分は二分累乗法で処理します。

**使用例**

```python
from cplib.mathematics import polynomial_matrix_product

polynomial_matrix_product([[[1, 1]]], 5)  # => [[120]]
polynomial_matrix_product([[[0, 1], [1]], [[1], [0]]], 2)  # => [[1, 1], [0, 1]]
```

**時間計算量**

次元と次数を固定し、``t = min(n, p)``、多項式乗算コストを M とすると、O(M(sqrt(t)) + log(n+2))。

**空間計算量** — 次元と次数が固定なら O(sqrt(t)+1)。

## `evaluate_polynomial_recurrence`

[ソース](../holonomic.py#L122)

漸化式 sum(P_i(n) a[n+i]) = 0 を使って添字 k の項を求めます。

```python
evaluate_polynomial_recurrence(
    coef: Sequence[Sequence[int]],
    init: Sequence[int],
    k: int,
) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `coef` | `Sequence[Sequence[int]]` | find_polynomial_recurrence が返す P_0 から P_d までの係数列。各多項式の係数は昇べき順に並べます。P_d は零多項式であってはなりません。 |
| `init` | `Sequence[int]` | 添字 0 から始まる既知の項の列。長さは d 以上とし、特異な添字を越えて計算を再開するには追加の項を渡してください。 |
| `k` | `int` | 求める項の添字（0 始まりの非負整数）。 |

**戻り値** — 求める項を、形式的冪級数に設定した素数の法で割った余り。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 入力が不正な場合、法が素数でない場合、または計算に 0 による除算が必要な場合。与えた先頭の項は正しいものとして扱います。 |

**使用例**

```python
from cplib.mathematics import evaluate_polynomial_recurrence

evaluate_polynomial_recurrence([[-2, -4], [2, 1]], [1], 10)  # => 16796
```

**時間計算量**

漸化式の階数と多項式の次数が固定なら、法を p、多項式乗算のコストを M として O(M(sqrt(min(k,p))) + log(k+2))。

**空間計算量** — 漸化式の階数と多項式の次数が固定なら O(sqrt(min(k,p))+1)。
