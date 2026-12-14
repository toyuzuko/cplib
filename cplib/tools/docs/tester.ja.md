<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.tools.tester

[English](tester.md)

[パッケージガイド](../README.ja.md) · [ソース](../tester.py)

[`Result`](#result) · [`OutputType`](#outputtype) · [`Output`](#output) · [`CaseData`](#casedata) · [`MainRun`](#mainrun) · [`Tester`](#tester) · [`run_tester`](#run_tester) · [`record_cases`](#record_cases)

## `Result`

[ソース](../tester.py#L109)

``Tester`` によって実行された 1 つのテストケースの結果。

この列挙型は、コンソール出力の要約とケースごとのログファイルの両方で使用されます。名称は標準的な競技プログラミング検証ツールの用語体系に準拠しています。各テストケースは、これらの結果のいずれか一つに分類されます。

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

[ソース](../tester.py#L130)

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

[ソース](../tester.py#L154)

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

[ソース](../tester.py#L179)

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

[ソース](../tester.py#L203)

``main.py`` サブプロセスの実行結果。

```python
MainRun(out: str, elapsed: float, res: Result, logs: List[Output])
```

| 属性 | 説明 |
| --- | --- |
| `out` | 取得した標準出力。失敗するまでの部分出力も含みます。不正な UTF-8 は診断用に置換し、実行が完了しても RE と判定します。 |
| `elapsed` | 実行時間（秒）。TLE の場合は ``timeout``、RE の場合は NaN。 |
| `res` | ジャッジによる判定前の実行結果。サブプロセスが正常に終了した場合は ``AC``、それ以外は ``TLE`` または ``RE``。 |
| `logs` | サブプロセスの実行処理が生成したログ断片。 |

**空間計算量** — O(N)、ここで N は捕捉された出力またはエラーの文字数です。

**使用例**

```python
from cplib.tools.tester import MainRun, Result

run = MainRun(out='5', elapsed=0.01, res=Result.AC, logs=[])
run.res is Result.AC and run.out.strip() == '5'  # => True
```

## `Tester`

[メソッド](#tester-メソッド) · [ソース](../tester.py#L235)

自動生成したケース、固定ケース、対話型ケースをローカルで実行します。

補助ファイルは独立したモジュールとして読み込み、sys.modules に登録します。ドット区切りのモジュール名には通常の Python のインポートキャッシュが適用されます。各ケースのログを記録し、失敗時は標準出力にも表示します。失敗後も続行するかどうかは stop_on_failure で指定します。補助ファイルには信頼できる Python コードを使用してください。

```python
Tester(
    *,
    num_of_cases: int = 100,
    timeout: float = 2.0,
    random_seed: int = 0,
    verbose: bool = False,
    stop_on_failure: bool = False,
    interactive: bool = False,
    generator: str = 'generator.py',
    naive: str = 'naive.py',
    naive_script: bool = False,
    judge: str = 'judge.py',
    mode: Mode = 'random',
    cases_dir: str = 'cases',
)
```

テストの実行条件を設定します。補助モジュールは run() の呼び出し時に読み込みます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `num_of_cases` | `int` | ランダムテスト、ストレステスト、対話型テストで実行するケース数（0 以上）。固定ケースモードではこの値を無視し、すべての入力ファイルを使います。 |
| `timeout` | `float` | 解答プログラムのサブプロセスごとの制限時間（秒単位の正の有限値）。対話型ではパイプの待ち時間、プロセスの終了処理、ジャッジのコールバックの実行時間も含みます。Python のコールバックは強制中断されないため、必ず終了するようにしてください。非対話型の生成・参照解計算・判定用のコールバックには制限時間が適用されません。参照解をスクリプトとして実行する場合は別途制限時間があります。 |
| `random_seed` | `int` | ランダムなテストケース生成のためのシード値。 |
| `verbose` | `bool` | 失敗時に加えて、正解時にもログを表示するかどうか。 |
| `stop_on_failure` | `bool` | AC 以外の結果が 1 つ出た時点で処理を停止するかどうか。 |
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

O(L + F)。L は 1 ケース分の入出力ログの最大サイズ、F は cases モードで読み込む固定ケースの入出力テキストの合計サイズです。ほかのモードでは F は 0 です。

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
| [`run`](#testerrun) | すべてのテストケースを実行して結果の概要を出力します。 | ``num_of_cases`` と、指定したテストケース生成器、解答プログラム、参照解プログラム、ジャッジの実行コストに依存します。 |

### `Tester.run`

[Tester のメソッド](#tester-メソッド) · [ソース](../tester.py#L330)

```python
run() -> bool
```

すべてのテストケースを実行して結果の概要を出力します。

**戻り値** — すべてのテストケースが通過した場合は True、それ以外の場合は False を返します。

**時間計算量**

``num_of_cases`` と、指定したテストケース生成器、解答プログラム、参照解プログラム、ジャッジの実行コストに依存します。

**空間計算量** — 生成されるテストケース、出力ファイル、およびログファイルのサイズによって異なります。

## `run_tester`

[ソース](../tester.py#L361)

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

[ソース](../tester.py#L385)

``cases`` モードで使用する固定入力/出力ファイルを作成します。

```python
record_cases(
    *,
    num_of_cases: int = 100,
    timeout: float = 2.0,
    random_seed: int = 0,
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
| `num_of_cases` | `int` | 記録するケース数（0 以上）。 |
| `timeout` | `float` | 解答をスクリプトとして実行するときの、ケースごとの制限時間（秒）。 |
| `random_seed` | `int` | 同じケースを再現するための乱数シード。 |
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
