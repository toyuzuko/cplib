<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic

[English](README.md)

`cplib.heuristic` には、ヒューリスティック探索や最適化に使う機能が揃っています。

シグネチャ、使用例、計算量については[API リファレンス](#api-リファレンス)を参照してください。

## 探索戦略の選び方

- 解を段階的に組み立てる場合は [`BeamSearch`](docs/beam_search.ja.md#beamsearch) を使います。各深さで、評価の高い候補を指定したビーム幅まで残します。幅を広げると、評価回数とメモリ使用量が増えます。
- 完成した解に変更を加えられる場合は [`SimulatedAnnealing`](docs/simulated_annealing.ja.md#simulatedannealing) を使います。スコアが悪化する変更の受理しやすさは、温度の推移によって変わります。
- 差分評価には [`Move`](docs/neighborhood.ja.md#move) を実装します。[`Annealer`](docs/simulated_annealing.ja.md#annealer) と [`HillClimbing`](docs/simulated_annealing.ja.md#hillclimbing) では、同じ引数で `run_moves` を呼び出せます。

## 提出用テンプレート

[焼きなましのテンプレート](../../test/local/heuristic/templates/annealing.py) と [ビーム探索のテンプレート](../../test/local/heuristic/templates/beam.py) はどちらも、入力したビット列に解を近づける例です。ファイルを 1 つコピーし、入出力、状態、評価、操作を問題に合わせて書き換え、制限時間を設定してください。リポジトリのルートで `./expander.sh main.py submission.py` を実行すると、提出用の単一ファイルができます。

取り消し可能な操作の例は [AHC001](../../test/local/heuristic/ahc001/main.py)、経路復元の例は [AHC002](../../test/local/heuristic/ahc002/main.py)、2 種類の近傍で経路長を最小化する例は [AHC006](../../test/local/heuristic/ahc006/main.py) を参照してください。手元の入力で比較するには、比較・調整スクリプトの `--input-dir` に `0000.txt`、`0001.txt` などが入ったディレクトリを指定します。各実行で入力シードに対応するファイルを文字列として読み込みます。

## クイックスタート

0 と 1 からなる文字列を 1 文字ずつ作ります。これまでに決めた文字のうち、目標の文字列と同じ位置で一致する文字の数をスコアとします。既定では高いスコアを優先するので、深さ 3 では 3 文字すべてが一致する候補が最良の解になります。

```python
from cplib.heuristic import BeamSearch

target = "101"
solver = BeamSearch(
    expand=lambda prefix: (prefix + "0", prefix + "1"),
    evaluate=lambda prefix: float(sum(a == b for a, b in zip(prefix, target))),
    beam_width=2,
)
result = solver.search(initial_states=[""], max_depth=len(target), return_last=True)
assert result.best_state == target
assert result.best_score == 3.0
```

既定では、より短い接頭辞が最良解になることもあります。`return_last=True` を指定すると、候補が残った最も深い層から解を選べます。必要な長さに達したかは `depth_reached` で確認してください。`keep_frontier=True` を指定すると最終層の候補を局所探索に引き継げます。[色列の実装例](../../test/local/heuristic/beam_search/main.py)では [`Trace`](docs/beam_search.ja.md#trace) で接頭辞を共有しています。

`state_key` を指定すると、既定では各層で同じキーの最初の候補を残します。以降に選べる操作とゴール判定が同じで、スコアが異なる候補には `dedup="best"` が使えます。[`ZobristHash`](docs/zobrist.ja.md#zobristhash) では盤面のキーを変更したマスごとに定数時間で更新できます。ハッシュが衝突すると異なる候補を捨ててしまうことがあります。

## ビーム幅と時間の配分

`beam_width=lambda depth: 8 if depth < 3 else 32` のように関数を渡すと、深さ 0 から層ごとに幅を指定できます。有限の制限時間を設定すると、[`AdaptiveBeamWidth`](docs/beam_search.ja.md#adaptivebeamwidth) は直前の層で親 1 件の展開にかかった時間をもとに、残りの各層に時間を配分します。候補を最大 `max_width` 件保持し、そのうち展開する件数を調整します。最後の層の処理、経路の復元、出力にかかる時間を見込んでください。

`group_key` と `group_limit` で、重複排除後に似た候補を残す数を制限できます。例えば、同じ位置で終わる経路を 2 本までに絞れます。ビーム幅に空きが出ることもあります。ゴール判定はこの制限を適用する前に行います。

```python
from cplib.heuristic import AdaptiveBeamWidth, BeamSearch, TimeManager

walk = BeamSearch(
    expand=lambda path: (path + (path[-1] + step,) for step in (-1, 1)),
    evaluate=lambda path: len(set(path)),
    beam_width=AdaptiveBeamWidth(32, reserve=0.01),
    group_key=lambda path: path[-1], group_limit=2,
)
result = walk.search([(0,)], 20, timer=TimeManager(0.5), return_last=True)
assert len(result.best_state) == result.depth_reached + 1
```

盤面のコピーが重い場合は [`IncrementalBeamSearch`](docs/incremental_beam_search.ja.md#incrementalbeamsearch) を使います。入力の盤面を元に戻し、再適用できる操作列を返します。操作前にスコア差分が分かる場合は `precomputed_delta=True` を指定します。キーの計算やゴール判定に子の盤面を使わない場合、候補ごとに操作を試す処理を省けます。[グリッド上を移動する例](../../test/local/heuristic/grid_beam/benchmark.py) では両方式を実装しています。

[`ChokudaiSearch`](docs/chokudai_search.ja.md#chokudaisearch) は深さごとにキューを持ち、最初の周回で見送った候補を後の周回で展開できます。`passes` または有限の制限時間を指定します。親を 1 件展開する前に毎回時間を確認し、全周回で最良のゴールを返します。ゴールがない場合は、既定では最も深い層から選びます。全ての深さで比較するには `return_last=False` を指定します。

## 取り消し可能な操作

1 回に 1 ビットを反転し、1 の個数を最大化します。差分は、最小化の場合も「変更後のスコア − 変更前のスコア」です。

```python
from dataclasses import dataclass
from cplib.heuristic import Annealer, Neighborhood, XorShift

@dataclass(slots=True)
class Flip:
    index: int
    delta: int

    def apply(self, state):
        state[self.index] ^= 1

    def revert(self, state):
        state[self.index] ^= 1

    def score_delta(self):
        return self.delta

def propose(state, rng):
    i = rng.randrange(len(state))
    return Flip(i, 1 - 2 * state[i])

current = Neighborhood([0] * 10, 0)
solver = Annealer(2.0, 0.01, rng=XorShift(0))
result = solver.run_moves(current, propose, iterations=500, copy_state=list.copy)
assert result.best_score == sum(result.best_state)
assert current.score == sum(current.state)
```

ソルバーは `current` を直接変更し、初期解と最良解が更新された時点の解をコピーします。二重リストでは操作で変化する行もコピーしてください。複数の頂点を変更する操作は[重み付き Max-Cut の実装例](../../test/local/heuristic/simulated_annealing/main.py)を参照してください。

## ビーム探索から局所探索へ

[`hybrid_search`](docs/hybrid_search.ja.md#hybrid_search) は初期解を構築してから `Annealer` または `HillClimbing` の `run_moves` を呼び出します。この例では先頭 4 ビットをビーム探索で決め、残りを 0 で埋めて解全体を採点します。近傍の生成には前の例の `propose` を使います。

```python
from cplib.heuristic import BeamSearch, hybrid_search

def construct(phase):
    beam = BeamSearch(lambda p: (p + [0], p + [1]), sum, beam_width=2)
    prefix = beam.search([[]], 4, timer=phase, return_last=True).best_state
    bits = prefix + [0] * (10 - len(prefix))
    return Neighborhood(bits, sum(bits))

refined = hybrid_search(
    construct, Annealer(2.0, 0.01, rng=XorShift(42)), propose,
    iterations=500, copy_state=list.copy,
)
assert refined.best_score == sum(refined.best_state) >= 4
```

有限の制限時間がある場合、`reserve` 秒を差し引いた残り時間のうち `construction_ratio` の割合（既定は 0.3）を構築に割り当てます。焼きなましは進捗 0 から開始し、構築後の残り時間を使います。構築用の時間を使い切った場合も、構築関数は必ず実行可能な解を返してください。反復回数の上限と統計の対象は局所探索だけです。

[Max-Cut の比較用コード](../../test/local/heuristic/simulated_annealing/benchmark.py) は `beam_width` や `start_temp` などのキーワード引数を受け取ります。[tune_heuristic.py](../../scripts/tune_heuristic.py) に [JSON 形式の候補一覧](../../test/local/heuristic/simulated_annealing/hybrid.json) を渡すと、全ての入力で採点に成功した設定を平均点順に並べます。`--validation-cases` で選定に使っていない入力での比較も行えます。選んだ設定を再利用するには、生成された `best.json` を [compare_heuristic.py](../../scripts/compare_heuristic.py) の `--candidate-params` に指定します。

## 複数の近傍とマルチスタート

前の例の `Flip` と `propose` を使い、ランダムな反転と、0 があれば先頭の 0 を反転する操作を組み合わせます。[`NeighborhoodSelector`](docs/search.ja.md#neighborhoodselector) は 2 つの近傍を 4 対 1 の重みで選びます。`adapt_interval=256` を指定すると、直近 256 回の試行で改善率の高かった近傍の重みを増やします。既定では重みを固定します。

```python
from cplib.heuristic import MultiStart, NeighborhoodSelector, SearchStats

def first_zero(state, rng):
    if 0 in state:
        return Flip(state.index(0), 1)
    return propose(state, rng)

stats = SearchStats()

def search(seed, iterations, timer):
    rng = XorShift(seed)
    bits = [rng.randrange(2) for _ in range(10)]
    moves = NeighborhoodSelector({"random": (4, propose), "first": (1, first_zero)})
    return Annealer(2.0, 0.01, rng=rng).run_moves(
        Neighborhood(bits, sum(bits)), moves, iterations,
        timer=timer, copy_state=list.copy, stats=stats,
    )

best = MultiStart(4, seed=42).run(search, iterations=1000)
assert best is not None and best.best_score == sum(best.best_state)
assert best.iterations == stats.total.attempts == 1000
assert sum(s.attempts for s in stats.by_name.values()) == 1000
```

[`MultiStart`](docs/multi_start.ja.md#multistart) は総反復回数や制限時間を複数の探索に配分します。内側と外側のソルバーで最大化・最小化の指定をそろえてください。制限時間内に一度も開始できなかった場合は `None` が返ります。[`SearchStats`](docs/search.ja.md#searchstats) は試行回数、受理した悪化遷移の回数、改善回数などを記録します。悪化後にスコアが回復しても最良値を更新するとは限りません。集計が不要なら `stats` を省略できます。

## 時間配分

同じ条件で比較するには、乱数のシードと反復回数を固定します。`run` と `run_moves` には `timer=TimeManager(1.9)` も指定できます。制限時間が有限なら経過時間から進捗率を求め、反復回数も指定すればその回数を上限とします。`check_interval=64` なら 64 回の試行ごとに時計を読みます。最後のバッチと出力に必要な時間を確保してください。ビーム探索では層の切り替え時に時刻を確認します。

自分で探索ループを書く場合は、操作の前にスコアを保存します。タイマーを使い回すとバッチをまたいで冷却を続けられます。次の例では上のコードで定義した変数と関数を使います。

```python
from cplib.heuristic import TimeManager

timer = TimeManager(0.02)
while (progress := timer.progress()) < 1:
    move = propose(current.state, solver.rng)
    previous = current.score
    delta = current.apply_delta(move)
    if not solver.accept(delta, progress):
        current.revert(move, previous_score=previous)
```

## API リファレンス

### [`beam_search.py`](docs/beam_search.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Trace`](docs/beam_search.ja.md#trace) | class | 操作と共有する接頭辞を結び、反復処理で経路を復元できるようにします。 |
| [`AdaptiveBeamWidth`](docs/beam_search.ja.md#adaptivebeamwidth) | class | 残り時間を、これから展開する各層に均等に配分します。 |
| [`BeamSearchResult`](docs/beam_search.ja.md#beamsearchresult) | class | ビーム探索の実行結果の概要。 |
| [`BeamSearch`](docs/beam_search.ja.md#beamsearch) | class | 再利用可能なビーム探索ソルバー。 |

### [`chokudai_search.py`](docs/chokudai_search.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`ChokudaiSearch`](docs/chokudai_search.ja.md#chokudaisearch) | class | 深さごとの優先度付きキューを使って、有望な別の候補を後の周回で試します。 |

### [`hybrid_search.py`](docs/hybrid_search.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`hybrid_search`](docs/hybrid_search.ja.md#hybrid_search) | function | 完全な解を構築し、取り消し可能な操作で改善します。 |

### [`incremental_beam_search.py`](docs/incremental_beam_search.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`IncrementalBeamResult`](docs/incremental_beam_search.ja.md#incrementalbeamresult) | class | 元の盤面で再現できる、選択された経路。 |
| [`IncrementalBeamSearch`](docs/incremental_beam_search.ja.md#incrementalbeamsearch) | class | 1 つの盤面で操作の適用と取り消しを繰り返してビーム探索を行います。 |

### [`multi_start.py`](docs/multi_start.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`MultiStartResult`](docs/multi_start.ja.md#multistartresult) | class | 完了した各探索の最良解と集計結果。 |
| [`MultiStart`](docs/multi_start.ja.md#multistart) | class | 総反復回数や制限時間を独立した複数の局所探索に配分します。 |

### [`neighborhood.py`](docs/neighborhood.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Move`](docs/neighborhood.ja.md#move) | class | 局所探索で取り消し可能な操作を定義するプロトコル。 |
| [`Neighborhood`](docs/neighborhood.ja.md#neighborhood) | class | 変更可能な状態と現在のスコアを一緒に管理します。 |

### [`random.py`](docs/random.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`SplitMix64`](docs/random.ja.md#splitmix64) | class | 64 ビット版の SplitMix64 擬似乱数生成器。 |
| [`XorShift`](docs/random.ja.md#xorshift) | class | xorshift128+ 擬似乱数生成器。 |
| [`XorShift32`](docs/random.ja.md#xorshift32) | class | 周期が 2**32 - 1 の Marsaglia xorshift32 アルゴリズム。 |

### [`search.py`](docs/search.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`MoveStats`](docs/search.ja.md#movestats) | class | 近傍別または探索全体の統計。 |
| [`SearchStats`](docs/search.ja.md#searchstats) | class | 複数の局所探索にわたって統計を集計します。 |
| [`NeighborhoodSelector`](docs/search.ja.md#neighborhoodselector) | class | run_moves で使う名前付き近傍を重みに応じて選びます。 |

### [`simulated_annealing.py`](docs/simulated_annealing.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`AnnealingSchedule`](docs/simulated_annealing.ja.md#annealingschedule) | class | 焼きなまし法の冷却スケジュール。 |
| [`AnnealingResult`](docs/simulated_annealing.ja.md#annealingresult) | class | 焼きなまし法の実行結果。 |
| [`Annealer`](docs/simulated_annealing.ja.md#annealer) | class | 自分で書いた焼きなましのループで、操作ごとに受理するかを判定します。 |
| [`HillClimbing`](docs/simulated_annealing.ja.md#hillclimbing) | class | 取り消し可能な操作で解を改善する山登り法。同点の遷移も許可できます。 |
| [`SimulatedAnnealing`](docs/simulated_annealing.ja.md#simulatedannealing) | class | 再利用可能な焼きなまし法のソルバー。 |

### [`time_manager.py`](docs/time_manager.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`TimeManager`](docs/time_manager.ja.md#timemanager) | class | 制限時間を設定し、経過時間を管理します。 |

### [`zobrist.py`](docs/zobrist.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`ZobristHash`](docs/zobrist.ja.md#zobristhash) | class | 盤面の 1 マスの変更に合わせて 64 ビットのハッシュ値を更新します。 |
