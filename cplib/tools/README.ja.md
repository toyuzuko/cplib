<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.tools

[English](README.md)

`cplib.tools` には、I/O、テスト、共通型のためのユーティリティが含まれています。

シグネチャ、使用例、計算量については[API リファレンス](#api-リファレンス)を参照してください。

各機能は対応するモジュールから直接インポートします。これにより、PyPy 専用の入出力機能を読み込まずに、ほかの Python 環境でも共通の機能を使えます。

## コンテスト用 I/O

[`FastIO`](docs/fastio.ja.md#fastio) はクラスメソッド間でバッファを共有します。入力が `3 10 20 30` の場合、以下の PyPy コードは `60` を出力します。

```python
from cplib.tools.fastio import FastIO

n = FastIO.read_int()
values = FastIO.read_ints(n)
FastIO.writeln(str(sum(values)))
FastIO.flush()
```

`FastIO` を使うときは、標準入力を独自にバッファリングするほかの読み取り処理と併用しないでください。トークンの直後にある区切り文字は未読のまま残るため、続けて `read_line()` を呼ぶと同じ行の残りを取得できます。真偽値を Yes/No に変換するには [`yneos`](docs/misc.ja.md#yneos) を使います。

```python
from cplib.tools.misc import yneos

assert yneos(7 in {3, 7}) == "Yes"
```

## ローカルテスト

[`Tester`](docs/tester.ja.md#tester) または [`run_tester`](docs/tester.ja.md#run_tester) を使って、次のいずれかのモードでテストを実行します。

| モード | 入力 | 結果の確認方法 |
| --- | --- | --- |
| `random` | 自動生成した小さなテストケース | テスト対象の出力と参照実装の出力を比較します。 |
| `stress` | 自動生成した大きなテストケース | 実行時間と実行時エラーの有無を確認します。`judge.is_valid` を指定した場合は出力の妥当性も検査します。 |
| `cases` | 保存済みの `*.in` ファイル | 対応する `*.out` ファイルがあれば、その内容と出力を比較します。なければ `stress` モードと同じ検査を行います。 |

[`record_cases`](docs/tester.ja.md#record_cases) でテストの入力を保存しておくと、同じ条件で再実行できます。[`Comparable`](docs/type.ja.md#comparable) は、さまざまな型のキーを扱うアルゴリズムで必要になる比較演算を定義します。

## API リファレンス

### [`fastio.py`](docs/fastio.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`FastIO`](docs/fastio.ja.md#fastio) | class | PyPy で動く競技プログラミング用のバッファ付き入出力。 |

### [`misc.py`](docs/misc.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`yneos`](docs/misc.ja.md#yneos) | function | 真偽値を ``'Yes'`` または ``'No'`` に変換します。 |

### [`tester.py`](docs/tester.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Result`](docs/tester.ja.md#result) | class | ``Tester`` によって実行された 1 つのテストケースの結果。 |
| [`OutputType`](docs/tester.ja.md#outputtype) | class | テストケース実行時に捕捉されたログ断片の種類。 |
| [`Output`](docs/tester.ja.md#output) | class | テストケースの実行中に収集された、種別付きのログ断片 1 件。 |
| [`CaseData`](docs/tester.ja.md#casedata) | class | 非対話型テストケースの入力と、必要に応じて指定する期待出力。 |
| [`MainRun`](docs/tester.ja.md#mainrun) | class | ``main.py`` サブプロセスの実行結果。 |
| [`Tester`](docs/tester.ja.md#tester) | class | 自動生成したケース、固定ケース、対話型ケースをローカルで実行します。 |
| [`run_tester`](docs/tester.ja.md#run_tester) | function | キーワード引数を指定して `Tester` を実行します。 |
| [`record_cases`](docs/tester.ja.md#record_cases) | function | ``cases`` モードで使用する固定入力/出力ファイルを作成します。 |

### [`type.py`](docs/type.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Comparable`](docs/type.ja.md#comparable) | class | 厳密な弱順序を定義する型のためのプロトコル。 |
