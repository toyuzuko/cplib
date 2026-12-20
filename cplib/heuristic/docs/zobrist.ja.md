<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.zobrist

[English](zobrist.md)

[パッケージガイド](../README.ja.md) · [ソース](../zobrist.py)

[`ZobristHash`](#zobristhash)

## `ZobristHash`

[メソッド](#zobristhash-メソッド) · [ソース](../zobrist.py#L8)

盤面の 1 マスの変更に合わせて 64 ビットのハッシュ値を更新します。

位置と値の組ごとに、シードから決まる乱数を 1 つ割り当てます。ハッシュは衝突することがあるので、厳密な一致判定には元の状態も比較してください。

```python
ZobristHash(positions: int, values: int, seed: int = 0)
```

各組の乱数を前計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `positions` | `int` | マスの数。0 も指定できます。 |
| `values` | `int` | 各マスが取りうる値の個数。値は 0 からの連番です。 |
| `seed` | `int` | SplitMix64 のシード。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | positions が負の場合、または values が正でない場合。 |

**構築時間** — O(positions * values)

**空間計算量** — O(positions * values)

**使用例**

```python
from cplib.heuristic import ZobristHash

table = ZobristHash(3, 2, seed=42)
h = table.hash([0, 1, 0])
table.update(h, 2, 0, 1) == table.hash([0, 1, 1])  # => True
```

### `ZobristHash` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`hash`](#zobristhashhash) | 盤面全体について、各マスに対応する乱数の排他的論理和を計算します。 | O(positions) |
| [`update`](#zobristhashupdate) | 1 マスを書き換えた後のハッシュ値を返します。 | O(1) |

### `ZobristHash.hash`

[ZobristHash のメソッド](#zobristhash-メソッド) · [ソース](../zobrist.py#L46)

```python
hash(board: Sequence[int]) -> int
```

盤面全体について、各マスに対応する乱数の排他的論理和を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `board` | `Sequence[int]` | 添字の順に並べた各マスの値。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 盤面の長さまたはマスの値が不正な場合。 |

**時間計算量** — O(positions)

### `ZobristHash.update`

[ZobristHash のメソッド](#zobristhash-メソッド) · [ソース](../zobrist.py#L67)

```python
update(h: int, index: int, old_value: int, new_value: int) -> int
```

1 マスを書き換えた後のハッシュ値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `h` | `int` | 変更前のハッシュ値。 |
| `index` | `int` | 0 始まりのマスの添字。 |
| `old_value` | `int` | 変更前の値。 |
| `new_value` | `int` | 変更後の値。 |

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 位置が範囲外の場合。 |
| `ValueError` | いずれかのマスの値が範囲外の場合。 |

**時間計算量** — O(1)
