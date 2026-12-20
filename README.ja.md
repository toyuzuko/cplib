<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib

[English](README.md)

競技プログラミング向けのアルゴリズムとデータ構造を集めた Python ライブラリです。グラフと木、データ構造、文字列、数学、幾何、数列、ヒューリスティック探索などを扱います。

API の詳細は各パッケージの README とモジュールの docstring を参照してください。使用例は `test/library_checker/` と `test/aoj/` にあります。

[`algorithm`](cplib/algorithm/README.ja.md) · [`datastructure`](cplib/datastructure/README.ja.md) · [`geometry`](cplib/geometry/README.ja.md) · [`graph`](cplib/graph/README.ja.md) · [`heuristic`](cplib/heuristic/README.ja.md) · [`mathematics`](cplib/mathematics/README.ja.md) · [`optimization`](cplib/optimization/README.ja.md) · [`sequence`](cplib/sequence/README.ja.md) · [`string`](cplib/string/README.ja.md) · [`tools`](cplib/tools/README.ja.md)

## セットアップ

Python 3.11 以降が必要です。PyPy を推奨します。`FastIO` を使う場合は PyPy が必須です。リポジトリのルートで次のコマンドを実行してください。

```sh
uv python install
uv sync --locked --group dev
```

## 使い方

```python
from cplib.datastructure.dsu import DisjointSetUnion

uf = DisjointSetUnion(5)
uf.merge(0, 1)
assert uf.same(0, 1)
```

提出用に、解答とそれが使うライブラリのコードを 1 つのファイルにまとめます。

```sh
./expander.sh main.py
```

既定では `./tmp/main.expanded.py` に出力されます。第 2 引数に出力先のパスを指定できます。`-` を指定すると標準出力に書き込みます。

```sh
./expander.sh main.py submission.py
./expander.sh main.py -
```

展開後のファイルの冒頭に `# Library: https://github.com/toyuzuko/cplib` と出典を記載します。`--include-original` を指定すると、出典行の直後に、元のコメントを含む展開前のコード全体を行ごとにコメントとして挿入します。

```sh
./expander.sh --include-original main.py submission.py
```

`--strip-comments` を指定すると、展開したライブラリと解答本体から、目印のないコメント、docstring、単独の文として書かれた文字列リテラルを削除します。データとして使う文字列、シバン、文字コード宣言、リポジトリの URL、`--include-original` で挿入した原文は残ります。型チェッカーへの指示コメントも削除され、`__doc__` の値が変わることがあります。

```sh
./expander.sh --strip-comments main.py submission.py
./expander.sh --include-original --strip-comments main.py submission.py
```

出典やライセンス表示など、残したいコメントは各行を `# keep:` または `#keep:` で始めてください。独立した行にも、コードの行末にも書けます。

```python
# keep: https://oeis.org/A000041
initial = [1, 1, 2, 3, 5, 7]  # keep: p(0) through p(5)
```

解答中の目印付きコメントはできるだけ元の位置に残します。書き換えで位置が失われるものは、展開後のコードの先頭にまとめます。定義を取り込んだライブラリファイルの目印付きコメントも、ファイル単位ですべて先頭にまとめます。

## 検証

`verify.sh` から `online-judge-verify-helper`（`oj-verify`）を呼び出して解答を検証します。

```sh
./verify.sh run test/library_checker/unionfind.test.py
```

登録されたすべての問題を検証するには `./verify.sh all` を実行します。ケースごとの時間制限や並列実行など、使い方とオプションを確認するには `./verify.sh -h` を実行してください。展開オプションについては `./expander.sh -h` を参照してください。

検証を実行すると、`oj test` が報告した判定結果、経過時間、メモリ使用量のピーク値を `tmp/verify/<timestamp>/results.json` に保存し、ファイルごとの概要を `summary.md` に記録します。コンソールに表示した測定値をそのまま使うため、テストを再実行したり、ケースごとに別途計測したりすることはありません。時間は秒単位、メモリ使用量は MiB 単位で保存します。メモリ使用量の計測には GNU time（macOS では `gtime`）が必要です。計測できない値は `null` として記録します。検証キャッシュによりスキップしたファイルは計測しません。

### ローカルプロセスの管理

macOS と Linux では、`verify.sh` が `python3` を使って検証プロセスを監視します。既定のワーカー数は 1 で、制限時間は 1 ケースあたり 60 秒です。`--tle` で制限時間を変更できます。`--timeout` は GitHub Actions でのみ適用されます。

ベンチマークで入力を 1 件だけ試す場合も、リポジトリのルートから同じガードを通して実行します。複数の実装を比較するときも、実装ごと、ケースごとにこのコマンドを実行してください。

```sh
python3 scripts/run_guard.py --status
PYTHONPATH=. python3 scripts/run_guard.py --tle 10 -- .venv/bin/python solution.py < case.in > result.out
```

ガードは標準入力・標準出力・標準エラー出力をそのまま引き継ぎ、ベンチマークがタイムアウトすると終了コード 124 を返します。同じ作業ツリーでロックを取得できるのは同時に 1 件だけです。ロック中に別の実行や状態確認を行うと 75 が返ります。終了後もロックファイルが残ることがあるため、ファイルの有無だけでは実行中かどうかを判断できません。

中止するには Ctrl+C でランチャーを中断します。別の監視プロセスが、実行中のプロセスグループと登録済みのジャッジ・解答のプロセスグループを停止し、必要に応じて SIGKILL を送ります。正常終了時にも各グループにプロセスが残っていないか確認します。無関係なプロセスや、独自の未登録セッションに移ったプログラムはガードの管理対象外です。監視プロセス自体が強制終了した場合も管理を続けられません。

## ライセンス

このライブラリ独自の成果物は [CC0 1.0 Universal](LICENSE) に基づいてパブリックドメインに提供されています。実装で参照した資料は該当するソースファイルに記載しています。
