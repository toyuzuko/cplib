<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.tools.benchmark

[English](benchmark.md)

[パッケージガイド](../README.ja.md) · [ソース](../benchmark.py)

[`BenchmarkTarget`](#benchmarktarget) · [`Measurement`](#measurement) · [`BenchmarkReport`](#benchmarkreport) · [`benchmark`](#benchmark)

## `BenchmarkTarget`

[メソッド](#benchmarktarget-メソッド) · [ソース](../benchmark.py#L21)

解答ファイルとインタプリタの組です。

```python
BenchmarkTarget(solution: str = 'main.py', python_executable: str = sys.executable)
```

**空間計算量** — パスを除いて O(1)。

### `BenchmarkTarget` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`measure`](#benchmarktargetmeasure) | 指定した入力ファイルで 1 回計測し、出力を破棄します。 | インタプリタの起動を含むプロセス 1 回の実行時間。 |

### `BenchmarkTarget.measure`

[BenchmarkTarget のメソッド](#benchmarktarget-メソッド) · [ソース](../benchmark.py#L31)

```python
measure(path: str | Path, *, repeat_id: int = 0, timeout: float = 2.0) -> Measurement
```

指定した入力ファイルで 1 回計測し、出力を破棄します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `path` | `str \| Path` | 入力ファイル。 |
| `repeat_id` | `int` | 計測結果に記録する試行番号。 |
| `timeout` | `float` | インタプリタの起動を含む 1 試行の制限時間（正の秒数）。 |

**戻り値** — 計測結果。正常終了なら UNCHECKED、時間切れなら TLE、実行エラーなら RE となります。

**時間計算量** — インタプリタの起動を含むプロセス 1 回の実行時間。

## `Measurement`

[ソース](../benchmark.py#L95)

1 回分の計測結果です。正常終了した場合の判定は UNCHECKED です。

```python
Measurement(
    input_path: Path,
    repeat_id: int,
    verdict: Result,
    elapsed: float | None = None,
    peak_rss_bytes: int | None = None,
    diagnostic: str | None = None,
)
```

**空間計算量** — パスと診断情報を除いて O(1)。

## `BenchmarkReport`

[ソース](../benchmark.py#L111)

各試行の結果と正常終了した試行の統計です。単位は秒とバイトです。

```python
BenchmarkReport(
    target: BenchmarkTarget,
    trials: list[Measurement],
    successes: int,
    minimum: float | None,
    maximum: float | None,
    mean: float | None,
    median: float | None,
    percentiles: dict[float, float | None],
    peak_rss_bytes: int | None,
)
```

**空間計算量** — 試行数を N、分位点の数を P とすると O(N + P)。

## `benchmark`

[ソース](../benchmark.py#L129)

同じ入力ファイルを変更せず、各対象を順番に実行します。

```python
benchmark(
    targets: Iterable[BenchmarkTarget],
    inputs: Iterable[str | Path],
    *,
    repeat: int = 1,
    timeout: float = 2.0,
    percentiles: Iterable[float] = (90, 95, 99),
) -> list[BenchmarkReport]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `targets` | `Iterable[BenchmarkTarget]` | 実行順に並べた解答ファイルとインタプリタの組。 |
| `inputs` | `Iterable[str \| Path]` | 試行ごとに読み込む固定入力ファイル。 |
| `repeat` | `int` | 各対象と入力の組に対する実行回数。 |
| `timeout` | `float` | インタプリタの起動を含む 1 試行の制限時間（正の秒数）。 |
| `percentiles` | `Iterable[float]` | 0 から 100 までのパーセンタイル。位置 (N-1) p/100 で線形補間します。 |

**戻り値**

対象ごとに 1 件のレポートを返します。実行時間とピーク RSS は正常終了した試行のみを集計します。取得できない値は None です。出力は破棄します。

**時間計算量** — 実行時間に加え、対象ごとに試行数 N、分位点数 P に対して O(N log N + P)。

**使用例**

```pycon
>>> from cplib.tools.benchmark import BenchmarkTarget, benchmark
>>> targets = [BenchmarkTarget(), BenchmarkTarget('other.py', 'pypy3')]
>>> reports = benchmark(targets, ['case.in'], repeat=3)  # doctest: +SKIP
```
