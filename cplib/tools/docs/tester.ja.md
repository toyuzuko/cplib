<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.tools.tester

[English](tester.md)

[パッケージガイド](../README.ja.md) · [ソース](../tester.py)

[`Result`](#result) · [`OutputType`](#outputtype) · [`Output`](#output) · [`CaseData`](#casedata) · [`MainRun`](#mainrun) · [`CaseResult`](#caseresult) · [`RunReport`](#runreport) · [`TesterError`](#testererror) · [`Tester`](#tester) · [`run_tester`](#run_tester) · [`record_cases`](#record_cases)

## `Result`

[ソース](../tester.py#L81)

``Tester`` によって実行された 1 つのテストケースの結果。

AC と UNCHECKED は成功扱いです。正しさを確認済みなのは AC のみです。WA、RE、TLE、QLE は解答側の失敗を示します。GENERATOR_ERROR、REFERENCE_ERROR、JUDGE_ERROR はそれぞれ生成器、参照解、判定器の異常を示します。

```python
class Result(Enum)
```

**空間計算量** — O(1)

**使用例**

```python
from cplib.tools.tester import Result

Result.TLE.name  # => 'TLE'
```

## `OutputType`

[ソース](../tester.py#L108)

テストケース実行時に捕捉されたログ断片の種類。

入力、解答プログラムの出力、期待出力、標準エラー出力などの診断情報を分けて記録します。エラーログの有無だけでは成否は決まりません。この列挙型で各ログ断片のラベルを指定します。

```python
class OutputType(Enum)
```

**空間計算量** — O(1)

**使用例**

```python
from cplib.tools.tester import Output, OutputType

entry = Output(OutputType.error, 'invalid answer')
entry.type is OutputType.error  # => True
```

## `Output`

[ソース](../tester.py#L133)

テストケースの実行中に収集された、種別付きのログ断片 1 件。

```python
Output(type: OutputType, value: str)
```

| 属性 | 説明 |
| --- | --- |
| `type` | ログ断片の種類。 |
| `value` | ログに書き込まれた生のテキスト。 |

このクラスのインスタンスは、ケースごとのログバッファに追加されます。その後、保存されたテストケースログに出力されます。

**空間計算量** — O(1)

**使用例**

```python
from cplib.tools.tester import Output, OutputType

entry = Output(OutputType.output, '42')
entry.type.name, entry.value  # => ('output', '42')
```

## `CaseData`

[ソース](../tester.py#L158)

非対話型テストケースの入力と、必要に応じて指定する期待出力。

```python
CaseData(inp: str, expected: Optional[str])
```

| 属性 | 説明 |
| --- | --- |
| `inp` | ``main.py`` に入力されるテキスト。 |
| `expected` | 正解として使う期待出力。妥当性、タイムアウト、実行時エラーだけを確認する場合は None。 |

**空間計算量**

入力の長さを N、期待出力がある場合はその長さを M とすると O(N + M)。

**使用例**

```python
from cplib.tools.tester import CaseData

case = CaseData(inp='2 3', expected='5')
case.expected  # => '5'
```

## `MainRun`

[ソース](../tester.py#L182)

解答プロセスを 1 回実行した結果です。

```python
MainRun(
    out: str,
    elapsed: float,
    res: Result,
    logs: List[Output],
    stderr: str = '',
    diagnostic: str | None = None,
)
```

| 属性 | 説明 |
| --- | --- |
| `out` | 取得した標準出力。失敗するまでの部分出力も含みます。不正な UTF-8 は診断用に置換し、実行が完了しても RE と判定します。 |
| `elapsed` | 実行時間（秒）。TLE の場合は ``timeout``、RE の場合は NaN。 |
| `res` | ジャッジによる判定前の実行結果。サブプロセスが正常に終了した場合は ``AC``、それ以外は ``TLE`` または ``RE``。 |
| `logs` | サブプロセスの実行処理が生成したログ断片。 |
| `stderr` | 解答の標準エラー出力。 |
| `diagnostic` | 実行処理の診断情報（任意）。 |

**空間計算量** — O(N)、ここで N は捕捉された出力またはエラーの文字数です。

**使用例**

```python
from cplib.tools.tester import MainRun, Result

run = MainRun(out='5', elapsed=0.01, res=Result.AC, logs=[])
run.res is Result.AC and run.out.strip() == '5'  # => True
```

## `CaseResult`

[メソッド](#caseresult-メソッド) · [ソース](../tester.py#L214)

1 ケースの判定結果、入出力、任意の計測値です。

時間は秒単位で、未取得の値は None です。対話履歴は送信元と本文の組を時系列に並べたリストです。診断情報と解答の標準エラー出力は別々に保持します。

```python
CaseResult(
    case_id: int,
    verdict: Result,
    solution: str,
    python_executable: str,
    mode: str,
    random_seed: int,
    case_seed: int | None = None,
    filename: str | None = None,
    elapsed: float | None = None,
    input_data: str | None = None,
    expected_output: str | None = None,
    output: str | None = None,
    stderr: str = '',
    stage: str | None = None,
    diagnostic: str | None = None,
    timed_out: bool = False,
    peak_rss_bytes: int | None = None,
    query_count: int | None = None,
    query_limit: int | None = None,
    final_answer: str | None = None,
    dialogue: list[tuple[str, str]] = field(default_factory=list[tuple[str, str]]),
)
```

**空間計算量** — 取得したテキストの長さを L とすると O(L)。

### `CaseResult` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`passed`](#caseresultpassed) | 正しさを未検証のストレステストも含めて実行が成功したかどうか。 | O(1). |

### `CaseResult.passed`

[CaseResult のメソッド](#caseresult-メソッド) · [ソース](../tester.py#L247)

```python
passed: bool
```

正しさを未検証のストレステストも含めて実行が成功したかどうか。

**時間計算量** — O(1).

## `RunReport`

[メソッド](#runreport-メソッド) · [ソース](../tester.py#L257)

集計結果と、実行順に保持したケースです。

結果を保持しない場合も、実行した全ケースを集計します。

```python
RunReport(
    planned: int,
    executed: int = 0,
    counts: dict[Result, int] = field(default_factory=lambda: {r: 0 for r in Result}),
    cases: list[CaseResult] = field(default_factory=list[CaseResult]),
    elapsed: float = 0.0,
    slowest_case: int | None = None,
    slowest_elapsed: float = 0.0,
    stop_reason: str | None = None,
    json_dir: str | None = None,
    query_cases: int = 0,
    query_min: int | None = None,
    query_max: int | None = None,
    query_mean: float | None = None,
    query_total: int = 0,
)
```

**空間計算量** — O(1) に加えて保持したケースの結果が必要です。

### `RunReport` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`failures`](#runreportfailures) | 保持している失敗ケースを返します。 | 保持するケース数を N とすると O(N)。 |
| [`passed`](#runreportpassed) | Tester.run() と同じ成功判定を返します。 | O(1). |
| [`add`](#runreportadd) | 完了した 1 ケースを集計に加えます。 | 償却 O(1)。 |

### `RunReport.failures`

[RunReport のメソッド](#runreport-メソッド) · [ソース](../tester.py#L282)

```python
failures: list[CaseResult]
```

保持している失敗ケースを返します。

**時間計算量** — 保持するケース数を N とすると O(N)。

### `RunReport.passed`

[RunReport のメソッド](#runreport-メソッド) · [ソース](../tester.py#L291)

```python
passed: bool
```

Tester.run() と同じ成功判定を返します。

**時間計算量** — O(1).

### `RunReport.add`

[RunReport のメソッド](#runreport-メソッド) · [ソース](../tester.py#L302)

```python
add(case: CaseResult, retain: str) -> None
```

完了した 1 ケースを集計に加えます。

**時間計算量** — 償却 O(1)。

## `TesterError`

[ソース](../tester.py#L324)

補助処理の失敗を表す例外です。判定、発生箇所、時間超過の有無を保持します。

```python
TesterError(verdict: Result, stage: str, cause: BaseException)
```

**空間計算量** — 診断情報の長さを L とすると O(L)。

## `Tester`

[メソッド](#tester-メソッド) · [ソース](../tester.py#L378)

自動生成したケース、固定ケース、対話型ケースをローカルで実行します。

補助ファイルには信頼できる Python コードを使ってください。ファイル指定ではテスト一式の実行ごとに再読み込みし、ドット区切りのモジュール名では通常のインポートキャッシュを使います。既定では呼び出し元で実行します。個別の制限時間を設定すると、その補助処理は専用のプロセスで実行され、初回はモジュールの読み込み時間も含みます。時間超過時にはその状態を破棄します。

```python
Tester(
    *,
    num_of_cases: int = 100,
    solution: str = 'main.py',
    python_executable: str = sys.executable,
    timeout: float = 2.0,
    generator_timeout: float | None = None,
    reference_timeout: float | None = None,
    random_seed: int = 0,
    independent_case_seeds: bool = False,
    comparison: Comparison = 'auto',
    abs_tol: float = 1e-09,
    rel_tol: float = 1e-09,
    verbose: bool = False,
    stop_on_failure: bool = False,
    interactive: bool = False,
    generator: str = 'generator.py',
    naive: str = 'naive.py',
    naive_script: bool = False,
    judge: str = 'judge.py',
    judge_timeout: float | None = None,
    log_dir: str = 'log',
    log_format: Literal['text', 'json', 'both'] = 'text',
    log_scope: Scope = 'all',
    mode: Mode = 'random',
    cases_dir: str = 'cases',
)
```

テストの実行条件を設定します。補助モジュールは run() の呼び出し時に読み込みます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `solution` | `str` | 作業ディレクトリを基準とした Python 解答ファイルのパス。 |
| `python_executable` | `str` | 解答だけに使うインタプリタ。 |
| `num_of_cases` | `int` | ランダムテスト、ストレステスト、対話型テストで実行するケース数（0 以上）。固定ケースモードではこの値を無視し、すべての入力ファイルを使います。 |
| `timeout` | `float` | 起動を含む解答ごとの制限時間（正の秒数）。対話式では判定、パイプ待ち、終了処理も含みます。 |
| `generator_timeout` | `float \| None` | 生成器の呼び出しごとの制限時間（秒、任意）。 |
| `reference_timeout` | `float \| None` | 参照解の制限時間（任意）。スクリプトの既定値は timeout です。 |
| `judge_timeout` | `float \| None` | 判定器の呼び出しごとの制限時間（秒、任意）。対話の残り時間が上限です。 |
| `independent_case_seeds` | `bool` | 生成するケースごとに独立したシードを求めます。 |
| `comparison` | `Comparison` | auto は is_accepted または完全一致を使います。明示した比較方法は is_accepted より優先されます。 |
| `abs_tol` | `float` | 数値比較で許容する絶対誤差。 |
| `rel_tol` | `float` | 期待値の絶対値を基準とする相対誤差。 |
| `log_dir` | `str` | テキストログと実行ごとの JSON ディレクトリの保存先。 |
| `log_format` | `Literal['text', 'json', 'both']` | テキスト、JSON、または両方を保存します。 |
| `log_scope` | `Scope` | 全件、失敗のみ、保存なしを選択します。 |
| `random_seed` | `int` | ランダムなテストケース生成のためのシード値。 |
| `verbose` | `bool` | 失敗時に加えて、正解時にもログを表示するかどうか。 |
| `stop_on_failure` | `bool` | 最初の失敗で停止します。UNCHECKED では停止しません。 |
| `interactive` | `bool` | mode の代わりに judge.InteractiveJudge を使用するかどうか。 |
| `generator` | `str` | テストケース生成用の .py ファイルまたはドット区切りのモジュール名。 |
| `naive` | `str` | 参照解を求める .py ファイルまたはドット区切りのモジュール名。naive_script が True の場合はスクリプトのパスを指定します。 |
| `naive_script` | `bool` | 参照ソルバーをサブプロセスとして実行するかどうか。 |
| `judge` | `str` | 判定用の .py ファイルまたはドット区切りのモジュール名。 |
| `mode` | `Mode` | 非対話型の実行モード。random、stress、cases のいずれかを指定します。 |
| `cases_dir` | `str` | .in ファイルと、必要に応じて対応する .out ファイルを置くディレクトリ。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mode が未対応の場合、num_of_cases が負の場合、または timeout が正の有限値でない場合。 |

**構築時間** — O(1).

**構築時の空間計算量** — O(1)、参照される文字列は含まない。

**空間計算量**

最大のケースログの長さ L と固定ファイルのパス一覧のサイズ F に対して O(L + F)。加えて保持する結果の領域が必要です。

**使用例**

main.py、judge.py、および cases/*.in ファイルが含まれるディレクトリから実行します。

```pycon
>>> from cplib.tools.tester import Tester
>>> tester = Tester(mode='cases', timeout=3.0, stop_on_failure=True)
>>> passed = tester.run()  # doctest: +SKIP
```

### `Tester` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`run`](#testerrun) | 全ケースを実行して結果を表示します。 | 各ケースの実行と判定にかかる時間の合計。 |
| [`run_report`](#testerrun_report) | 集計を表示せずにテストを実行して結果を取得します。 | 各ケースの実行と判定にかかる時間の合計。 |
| [`run_case`](#testerrun_case) | 先行ケースを実行せず、ログを保存せずに、生成ケースまたは固定ケースを 1 件再実行します。 | 1 ケース分の実行時間と、固定ケースの場合はディレクトリの列挙時間。 |
| [`run_input`](#testerrun_input) | 入力生成、参照解の実行、ログ保存を省き、保存済みの非対話入力を判定します。 | 解答の実行と出力の判定を各 1 回。 |
| [`run_reference`](#testerrun_reference) | 参照解の出力を返します。失敗時は TesterError が発生します。 | 参照解の実行 1 回。 |
| [`validate_input`](#testervalidate_input) | generator.is_valid_input を呼び、未定義なら None を返します。 | 入力検査 1 回。 |
| [`check_output`](#testercheck_output) | 指定した出力を判定します。 | 出力判定 1 回。 |

### `Tester.run`

[Tester のメソッド](#tester-メソッド) · [ソース](../tester.py#L507)

```python
run() -> bool
```

全ケースを実行して結果を表示します。未検証の実行も成功として扱います。

**時間計算量** — 各ケースの実行と判定にかかる時間の合計。

### `Tester.run_report`

[Tester のメソッド](#tester-メソッド) · [ソース](../tester.py#L525)

```python
run_report(
    *,
    retain: Scope = 'all',
    on_case: Callable[[CaseResult], None] | None = None,
) -> RunReport
```

集計を表示せずにテストを実行して結果を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `retain` | `Scope` | メモリに保持する範囲を全件、失敗のみ、保持なしから選びます。 |
| `on_case` | `Callable[[CaseResult], None] \| None` | 保持の有無にかかわらず、ログ処理後に各結果を受け取ります。 |

**時間計算量** — 各ケースの実行と判定にかかる時間の合計。

**使用例**

```pycon
>>> from cplib.tools.tester import Tester
>>> report = Tester().run_report(retain='failures')  # doctest: +SKIP
```

### `Tester.run_case`

[Tester のメソッド](#tester-メソッド) · [ソース](../tester.py#L578)

```python
run_case(case_id: int = 0, *, case_seed: int | None = None) -> CaseResult
```

先行ケースを実行せず、ログを保存せずに、生成ケースまたは固定ケースを 1 件再実行します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `case_id` | `int` | 0 始まりのケース番号。 |
| `case_seed` | `int \| None` | 直接指定するシード。生成ケースで省略する場合は independent_case_seeds を有効にしてください。 |

**時間計算量** — 1 ケース分の実行時間と、固定ケースの場合はディレクトリの列挙時間。

### `Tester.run_input`

[Tester のメソッド](#tester-メソッド) · [ソース](../tester.py#L599)

```python
run_input(input_data: str, *, expected_output: str | None = None) -> CaseResult
```

入力生成、参照解の実行、ログ保存を省き、保存済みの非対話入力を判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `input_data` | `str` | 解答に渡す入力そのもの。 |
| `expected_output` | `str \| None` | 信頼できる期待出力。None の場合は is_valid による検査または UNCHECKED になります。 |

**時間計算量** — 解答の実行と出力の判定を各 1 回。

### `Tester.run_reference`

[Tester のメソッド](#tester-メソッド) · [ソース](../tester.py#L614)

```python
run_reference(input_data: str) -> str
```

参照解の出力を返します。失敗時は TesterError が発生します。

**時間計算量** — 参照解の実行 1 回。

### `Tester.validate_input`

[Tester のメソッド](#tester-メソッド) · [ソース](../tester.py#L623)

```python
validate_input(input_data: str) -> bool | None
```

generator.is_valid_input を呼び、未定義なら None を返します。

**時間計算量** — 入力検査 1 回。

### `Tester.check_output`

[Tester のメソッド](#tester-メソッド) · [ソース](../tester.py#L632)

```python
check_output(input_data: str, output: str, expected_output: str | None = None) -> bool | None
```

指定した出力を判定します。未検証なら None を返し、判定処理が失敗すると TesterError が発生します。

**時間計算量** — 出力判定 1 回。

## `run_tester`

[ソース](../tester.py#L645)

キーワード引数を指定して `Tester` を実行します。

```python
run_tester(**kwargs: Any) -> bool
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `**kwargs` | `Any` | `Tester` に渡される設定です。 |

**戻り値** — すべてのテストケースが通過した場合は True、それ以外の場合は False を返します。

**時間計算量** — `Tester.run` と同様です。

**空間計算量** — `Tester.run` と同様です。

**使用例**

main.py、generator.py、naive.py、judge.py があるディレクトリで実行します。

```pycon
>>> from cplib.tools.tester import run_tester
>>> passed = run_tester(num_of_cases=20, random_seed=42)  # doctest: +SKIP
```

## `record_cases`

[ソース](../tester.py#L669)

``cases`` モードで使用する固定入力/出力ファイルを作成します。

```python
record_cases(
    *,
    num_of_cases: int = 100,
    solution: str = 'main.py',
    python_executable: str = sys.executable,
    timeout: float = 2.0,
    generator_timeout: float | None = None,
    reference_timeout: float | None = None,
    random_seed: int = 0,
    independent_case_seeds: bool = False,
    generator: str = 'generator.py',
    naive: str = 'naive.py',
    naive_script: bool = False,
    cases_dir: str = 'cases',
    record_with: RecordWith = 'naive',
    overwrite: bool = False,
) -> None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `solution` | `str` | 作業ディレクトリを基準とした Python 解答ファイルのパス。 |
| `python_executable` | `str` | 解答だけに使うインタプリタ。 |
| `num_of_cases` | `int` | 記録するケース数（0 以上）。 |
| `timeout` | `float` | 解答をスクリプトとして実行するときの、ケースごとの制限時間（秒）。 |
| `generator_timeout` | `float \| None` | 生成器の呼び出しごとの制限時間（秒、任意）。 |
| `reference_timeout` | `float \| None` | 参照解の呼び出しごとの制限時間（秒、任意）。 |
| `random_seed` | `int` | 同じケースを再現するための乱数シード。 |
| `independent_case_seeds` | `bool` | 生成するケースごとに独立したシードを求めます。 |
| `generator` | `str` | テストケース生成器モジュールのパスまたはドット区切りの名前。generate_max_testcase 関数が存在する場合はそちらを、存在しない場合は generate_testcase 関数を使用します。 |
| `naive` | `str` | 参照解として信頼できる愚直解のモジュールまたはスクリプトのパス。 |
| `naive_script` | `bool` | ``naive`` をスクリプトとして実行するかどうか。 |
| `cases_dir` | `str` | ``case_*.in`` および ``case_*.out`` が作成されるディレクトリ。 |
| `record_with` | `RecordWith` | 信頼できるソルバーで、``naive`` または ``main`` のいずれかを指定します。 |
| `overwrite` | `bool` | True の場合、中身のある cases_dir も置き換えます。このディレクトリはテストケース一式の保存専用です。新しい入出力の組をすべて生成し終えた後で、既存の内容をすべて置き換えます。 |

| 例外 | 説明 |
| --- | --- |
| `FileExistsError` | ``cases_dir`` が存在して中身があり、``overwrite`` が False の場合。 |
| `ValueError` | record_with がサポートされていない場合、num_of_cases が負の値、timeout が有限かつ正の値でない場合、または cases_dir がシンボリックリンクまたはファイルシステムのルートディレクトリである場合。出力ディレクトリを変更する前にチェックされます。 |
| `NotADirectoryError` | cases_dir が存在し、かつディレクトリでない場合。 |
| `Exception` | テストケース生成時や参照解の計算時の例外はそのまま呼び出し元に伝わり、既存のテストケースは保持されます。main.py が失敗した場合は診断情報を含む RuntimeError が発生します。 |

**戻り値**

None。同じ親ディレクトリ内の一時ディレクトリで生成するため、生成に失敗しても以前のケースは残ります。保存時はディレクトリ名を 2 回変更し、失敗したら元に戻します。クラッシュ時の原子性は保証されません。復元にも失敗した場合は、例外の注記に示す一時ディレクトリに以前のケースが残ります。同じディレクトリへ同時に記録しないでください。

**時間計算量** — ``num_of_cases`` の値と、使用する生成器および信頼できるソルバーに依存します。

**空間計算量**

最大の入力サイズを N、最大の出力サイズを M として O(N + M)。新しいテストケース一式を配置するまでは以前の一式も保持するため、新しい一式の保存に O(total new corpus size) の追加ディスク領域を使います。

**使用例**

generator.py と naive.py でテストケース一式を生成し、main.py と judge.py で同じケースを再実行して判定します。

```pycon
>>> from cplib.tools.tester import record_cases, run_tester
>>> record_cases(num_of_cases=10, cases_dir='samples')  # doctest: +SKIP
>>> passed = run_tester(mode='cases', cases_dir='samples')  # doctest: +SKIP
```
