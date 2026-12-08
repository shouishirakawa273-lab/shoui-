# DECISIONS.md

仕様上の指示にない、または既存要件と衝突するために下した実装判断を記録する。
既存のコードやHypothesis/Strategyを書き換える判断は行わず、常に追記する。

---

## D0001 — 2026-08-16: `Japanese_Equity_Lab/` を既存リポジトリのサブディレクトリとして配置

**変更内容**: 提案されたトップレベル構成をリポジトリ直下に直接展開するのではなく、
`Japanese_Equity_Lab/` というサブディレクトリの下に配置した。

**理由**: リポジトリルートには既に日本株・米国株スクリーニングツール用の `CLAUDE.md` /
`README.md` / `core/` / `app.py` / `tests/` が存在する。新設計が要求する
`CLAUDE.md` / `README.md` をルート直下に上書きすると既存ツールの規約・ドキュメントが失われる。

**メリット**: 既存のスクリーニングツールをそのまま維持できる。Claude Codeはディレクトリスコープの
`CLAUDE.md` を認識するため、`Japanese_Equity_Lab/CLAUDE.md` はこのサブツリー内でのみ有効な
追加規約として機能し、ルートの規約(コーディング規約・postEdit品質ゲート等)とも両立する。

**デメリット**: 提案されたディレクトリツリーとパスが1階層深くなる(例:
`04_hypotheses/` ではなく `Japanese_Equity_Lab/04_hypotheses/`)。

---

## D0002 — 2026-08-16: 共有Pythonロジック用に `lib/` を新設

**変更内容**: 提案された `00_config` 〜 `99_archive` の番号付きディレクトリに加えて、
`Japanese_Equity_Lab/lib/`(schemas / backtest / registry)を新設した。

**理由**: 提案構成には成果物(データ・Markdown・JSON)の置き場はあるが、それらを生成・検証する
共有Pythonコードの置き場が明示されていない。`10_agents/` `11_skills/` はエージェント/Skillの
役割定義用であり、汎用のschemaクラスやBacktest Engineを置く場所として適切ではない。

**メリット**: 既存リポジトリの `core/` ↔ `tests/` という「UI非依存ロジックとテストを1対1対応させる」
規約をそのまま踏襲できる。`13_tests/` が `lib/` の各モジュールに対応する。

**デメリット**: 提案されたディレクトリツリーに存在しない階層が増える。

---

## D0003 — 2026-08-16: Phase 1のスコープを「骨格」に限定

**変更内容**: Backtest Engineは実際に価格データを読み込んで売買シミュレーションを行う実装ではなく、
インターフェース・データ構造・Point-in-Timeガード・Benchmark比較の計算ロジックのみを実装した。
Agents(10_agents/)・Skills(11_skills/)は役割定義のREADMEのみとし、実行可能なコードは実装していない。

**理由**: 依頼文中の「Ver.1で最初に作るもの」Phase 1の定義が
「フォルダ構造・schema・Backtest Engineの骨格・Benchmark比較・Experiment Registry・Provenance管理」に
限定されており、実データでの実行(Phase 2)やAgents/Skillsの本格実装(Phase 4)は明示的に後続フェーズ。

**メリット**: 一度に巨大な実装をせず、各要素を独立してレビュー・テスト可能にする。

**デメリット**: このセッションの成果物だけでは実際にバックテストを1件も実行できない
(Phase 2で価格データ取得ロジックを追加する必要がある)。

---

## D0004 — 2026-08-16: `lib/schemas/*` は `kw_only=True, frozen=True` のdataclassで統一

**変更内容**: 既存の `core/models.py` は可変(非frozen)な位置引数対応dataclassだが、
`Japanese_Equity_Lab/lib/schemas/` の全schemaは `RecordMeta` を継承し
`kw_only=True, frozen=True` で統一した。リストではなく `tuple[str, ...]` を使う。

**理由**: 本要件は「raw dataはimmutable」「Paper Tradeの理由は後から書き換えない」
「LOCKED後のHypothesisは書き換えない」など、値の不変性そのものが検証ルールの一部になっている。
frozen dataclassにすることで、誤った書き換えを実行時エラー(`FrozenInstanceError`)として
検知できる。変更は常に `dataclasses.replace()` で新しいインスタンスを作る。
`kw_only=True` はフィールド数が多いschemaで、デフォルト値の有無によるフィールド順序制約を
なくし、また誤った位置引数渡しを防ぐ。

**メリット**: 不変性が型システム・実行時エラーで保証される。テストでも
`test_paper_trade_reason_cannot_be_rewritten` のように直接検証できる。

**デメリット**: `core/models.py` とスタイルが異なる(既存コードとの一貫性は薄れる)。
このスタイル差は意図的なものとして、このファイルに明記する。

---

## D0005 — 2026-08-16: `lib/` を独立したトップレベルパッケージとしてimportする

**変更内容**: `Japanese_Equity_Lab/13_tests/conftest.py` は repo root ではなく
`Japanese_Equity_Lab/` ディレクトリ自体を `sys.path` に追加する。
そのため `lib/` 配下のコードは `from lib.schemas.idea import Idea` のように
`Japanese_Equity_Lab.` プレフィックスなしでimportする。

**理由**: `00_config` 〜 `99_archive` は先頭が数字のためPythonの正式なパッケージ名にできない
(例: `13_tests` は `import 13_tests` できない)。そのため `Japanese_Equity_Lab/` 自体を
`__init__.py` 付きのパッケージにする設計は採用せず、既存リポジトリの
`core/`(repo rootを`sys.path`に追加し `from core.models import ...` する)と同じパターンを、
1階層下の `Japanese_Equity_Lab/` を基準に踏襲した。`13_tests/` には `__init__.py` を置かない
(pytestのprepend importモードで、ディレクトリ名がPython識別子でなくても収集できる)。

**メリット**: 既存の `tests/conftest.py` と全く同じパターンで一貫性がある。

**デメリット**: `Japanese_Equity_Lab/` を独立したPythonパッケージとして
外部から `import Japanese_Equity_Lab.lib...` することはできない
(将来UI等から呼び出す場合は同様に `sys.path` 操作が必要)。

---

## Phase 1.1(2026-08-16): Phase1完了後のレビュー指摘に対する修正

Phase1完了報告に対し、東証取引時間の制度変更未反映・Close-to-Close look-ahead・
mypy対象範囲・record versioning・Corporate ActionのPIT安全性・Survivorship bias対応の
前提(Universe)の6点の指摘を受け、以下の判断を行った。

## D0006 — 東証取引時間をmarket_calendar.pyに集約し、2024-11-05の延長を反映

**変更内容**: `lib/point_in_time.py` に直書きしていた `TSE_MARKET_CLOSE = 15:00` 固定値を廃止し、
新設した `lib/market_calendar.py` に `session_close_at()` / `session_open_at()` /
`SessionSchedule` を集約した。東証現物市場の後場終了時刻は2024-11-05に15:00→15:30へ
延長されたため、`market_close_time()` は日付が2024-11-05以降かどうかで15:00/15:30を
切り替える。

**理由**: 制度変更は今後も起こりうる。ハードコードを1箇所(market_calendar.py)に
集約しておけば、次に取引時間が変わってもここだけ直せばよい。

**メリット**: `lib/backtest/engine.py` の Close-to-Close判定など、大引け時刻に依存する
全てのロジックが自動的に正しい時刻を参照するようになる。

**デメリット**: 2024-11-05より前の日付を扱うバックテストで、この日付境界の実装ミスが
あると誤ったCloseを使ってしまうリスクがある(テスト`test_session_close_before_20241105_is_1500`
/ `test_session_close_from_20241105_is_1530` で境界日を直接検証して軽減)。

## D0007 — Close-to-Close禁止のため DecisionWindow に `information_used_at` を追加

**変更内容**: `DecisionWindow` を `(decision_at, execution_at)` の2フィールドから
`(information_used_at, decision_at, execution_at)` の3フィールドに変更した。
Point-in-Timeガード(`assert_no_lookahead`)は `decision_at` ではなく
`information_used_at` を基準にするよう変更。さらに、`decision_at` がその日の
大引け時刻と一致し、かつ `execution_at` が同日中(`execution_at.date() <= decision_at.date()`)
の場合は無条件に `LookAheadBiasError` を送出するようにした。Ver.1のデフォルト
Execution Modelを体現する `build_close_to_next_open_window()` を追加し、次の取引日は
呼び出し側に明示的に渡させる(祝日カレンダーが無い状態で `+1日` を自動計算すると
休場日を執行日にしてしまうため)。

**理由**: `available_at <= decision_at` だけでは、「当日Closeの情報でシグナルを作り、
その同じClose価格で約定する」という現実には実行不可能な取引を防げない
(Close時点でその日の出来高・最終気配は既に確定しており、同じ価格で新規に
売買を成立させることはできない)。

**メリット**: Ver.1のデフォルト運用(Close情報→翌営業日Open執行)を型レベルで強制できる。
Closing Auction等の特殊なExecution Modelは `ExecutionModel` enumに列挙だけしておき、
実装はしない(将来別モデルとして追加)。

**デメリット**: `DecisionWindow` のコンストラクタが3引数必須になり、既存の呼び出し箇所
(テスト含む)を全て更新する必要があった。

## D0008 — Corporate ActionのPoint-in-Time安全性は `announced_at` 基準で判定

**変更内容**: `apply_split_adjustments_as_of(raw_bars, actions, as_of=...)` を追加。
`effective_date <= as_of` ではなく `announced_at <= as_of` を基準に、反映してよい
Corporate Actionを絞り込む。`announced_at` が無い(None)Corporate Actionは
`LookAheadBiasError` で拒否する(黙って除外しない)。

**理由**: 分割の「発表」と「効力発生(effective_date)」は別時点であり、
発表済みの将来効力発生イベントを織り込むこと自体は正当な公開情報の利用だが、
**未発表の将来イベント**で過去の調整済み価格を計算するのは典型的なlook-ahead bias
(未来の分割を知っている前提で過去のFeatureを綺麗にしてしまう)。

**メリット**: Raw priceは一切書き換えず、Adjusted OHLCVの生成ロジックだけで
PIT安全性を保証できる。

**デメリット**: `announced_at` を持たない既存の `apply_split_adjustments()`
(全件反映版)と、PIT対応版の2関数が並存する。全件反映版は「最新の調整済み系列を
表示用に作る」等、PIT安全性が要求されない用途向けとして残す。

## D0009 — UniverseProviderはPhase1.1ではInterface + synthetic実装のみ

**変更内容**: `lib/universe.py` に `UniverseProvider` Protocol、`ListingRecord` schema、
`ListingBasedUniverseProvider`(synthetic data向けの素朴な実装)を追加した。
`listings` が空の場合は `UniverseResolution.DATA_UNAVAILABLE` を返し、
「投資可能銘柄が0件だった」という架空の結論を出さない。

**理由**: 依頼は「Phase1.1ではInterface + synthetic testのみで構わない」と明示していた。
実データソース(証券コード一覧、上場/廃止日等)は現時点で疎通確認できていないため、
実装をここで急ぐと未検証のフィールド名・API仕様に依存する結果になる
(README.mdに記載の既存の制約と同じ理由)。

**メリット**: Survivorship bias対応の型・Interfaceだけ先に固定できる。Phase2で
実データソースと接続する実装を追加する際、この Protocol を満たせばよい。

**デメリット**: Phase1.1時点ではPaper Trading/Backtestからこの Universe が実際には
まだ使われていない(接続はPhase2)。

## D0010 — Record versioning(record_id/record_version/supersedes_record_id/content_hash)は見送り

**検討内容**: 全schema共通で汎用的な版管理フィールド(`record_id` / `record_version` /
`supersedes_record_id` / `content_hash`)を導入するかどうかを検討した。

**判断**: Phase1.1では導入しない。`Hypothesis` には既に専用の系譜追跡
(`parent_hypothesis_id` + `locked_terms_hash`、LOCK時のみhash確定)があり、これは
「条件を勝手に変えない」というHypothesis固有の要求から生まれた設計であって、
他のschema(Idea/Strategy/Knowledge/PaperTrade等)に同じ粒度の改訂追跡が必要かは
現時点で実運用例が無く判断できない。

**理由**: 汎用スキームを先に設計すると、(1) どの単位を「1レコード」とするか
(ファイル単位か、フィールドの論理的なまとまりか)、(2) `content_hash` の対象範囲
(全フィールドか、Hypothesisのように意味のある「terms」のみか)、(3) 既存の
append-only Experiment Registryやfrozen dataclass設計とどう整合させるか、を
決め打ちすることになり、過剰設計になるリスクが高い。

**代わりに行ったこと**: `RecordMeta` に `updated_at` の意味(このスナップショットが
最後に導出・確定した時刻。既存ファイルの書き換えには使わない)を明文化した
(`lib/schemas/base.py` docstring参照)。

**Phase2以降で再検討する条件**: Idea/Strategy/Knowledge等で実際に「同じ対象を
改訂したい」という要求が具体的に発生した時点で、`Hypothesis.revise()` のパターンを
一般化する形で導入を検討する。

---

## D0011(D0008の修正)— Corporate Actionの「known_at」と「adjustable_at」を分離

**問題**: D0008で実装した `apply_split_adjustments_as_of()` は `announced_at <= as_of`
(known_at基準)でCorporate Actionを絞り込んだ後、絞り込んだactionをそのまま
`apply_split_adjustments()` に渡していた。しかし`apply_split_adjustments()`内部の
調整ロジックは `bar.session_date < action.effective_date` のみでfactorを計算するため、
「発表済みだが、まだeffective_dateを迎えていない」Corporate Actionが、`as_of`が
`effective_date`より前であっても調整に反映されてしまうbugがあった
(例: 8/1発表・10/1効力発生の分割を、8/15時点のFeature計算で既に適用してしまう)。
これは指摘の通りlook-ahead biasである(8/15時点で実際に市場で成立していた価格を、
まだ発生していない未来の分割比率で書き換えてしまうため)。

**修正内容**: `is_known_at(action, as_of)`(= `announced_at <= as_of`)と
`is_adjustable_at(action, as_of)`(= `session_open_at(effective_date) <= as_of`)を
分離した関数として定義した。`apply_split_adjustments_as_of()` は:
1. 全actionが`is_known_at`であることを検証する(既知でなければ `LookAheadBiasError`)。
2. その上で`is_adjustable_at`なactionのみを調整対象として`apply_split_adjustments()`に渡す
   (`is_known_at`だが`is_adjustable_at`でないactionは、エラーにはせず単に除外する。
   これは意図した挙動であり、「発表は知っているが、まだ実施されていないので調整しない」
   という正しいPIT境界を表す)。

**メリット**: Event情報としての「知っている」(known_at)と、Price Series調整として
「反映してよい」(adjustable_at)が明確に分離され、テスト
(`test_apply_split_adjustments_as_of_does_not_adjust_before_effective_date` /
`test_apply_split_adjustments_as_of_adjusts_once_effective_date_has_passed`)で
両者の境界を直接検証できるようになった。

**デメリット**: 既存の `apply_split_adjustments_as_of` 呼び出し側(まだ実運用は無い)の
挙動が変わる。announced_atのみで判定していた前提のコードがあれば要修正だが、
Phase1.1〜1.2時点でこの関数の呼び出し実績は無いため影響なし。

---

## Phase 2(2026-08-16): 実データPipelineの実装

## D0012 — このセッションはJ-Quants等の外部APIに一切疎通できない(ネットワークポリシー)

**事実確認**: `api.jquants.com` / Yahoo Finance / `example.com` 等、複数のホストへの
接続を試みた結果、すべてエージェントプロキシのポリシーにより403で拒否された
(`curl: CONNECT tunnel failed, response 403`)。これはこのセッション固有の一時的な
問題ではなく、環境のネットワークポリシーによる恒久的な制限である。

**判断**(ユーザーとの確認の上で決定): `JQuantsAdapter`はJ-Quants公式ドキュメントに
基づいて完全に実装するが、実際の接続確認はこのセッションでは行わない。Pipeline全体の
動作確認は、`DataSourceAdapter` Interfaceを満たす`FixtureDataSourceAdapter`(合成データ)
で行う。合成データであることは`13_tests/fixtures/README.md`、
`lib/data_sources/fixture.py`のdocstring、Snapshot manifestの`source="fixture"`
フィールドなど複数箇所で明示し、実際のJ-Quants出力であるかのように偽装しない。

**メリット**: `DataSourceAdapter`という抽象化のおかげで、Backtest Engine側のコードは
実データか合成データかを一切区別しない。ユーザーがローカル環境で
`.env`にJQUANTS_REFRESH_TOKENを設定した上で
`python scripts/jquants_lab_pipeline.py --source jquants` を実行すれば、
同じPipelineがそのまま実データで動く設計になっている。

**デメリット**: `JQuantsAdapter`のエンドポイント・フィールド名は実レスポンスで検証できて
いない(既存の`core/providers/jquants.py`と同じ既知の制約)。本番投入前に必ず
ローカル環境で疎通確認すること。

## D0013 — TOPIX等のインデックス取得は未実装(Phase3 TODO)

**問題**: J-Quantsの個別銘柄日次株価(`/prices/daily_quotes`)とTOPIX等の指数データは
別エンドポイント(`/indices`等)で提供されている可能性が高いが、このセッションからは
実際のAPI仕様を検証できないため、確度の低い実装を「TOPIX取得」として書くことを避けた。

**判断**: `JQuantsAdapter`は個別銘柄用の`fetch_daily_quotes`のみを実装し、指数専用の
fetchメソッドは実装しない(Phase3で実データ疎通確認後に追加する)。Pipelineの
Benchmark比較機能そのものは、fixtureデータに含めた合成Benchmark系列(`TOPIX_SYNTH`、
実際のTOPIXではないことを明示)で動作確認した。

**デメリット**: `--source jquants`で実行する場合、呼び出し側が`--benchmark-code`に
実在する個別銘柄コードを指定しない限り、真のTOPIX Benchmark比較はできない
(Phase3で`/indices`相当のfetchメソッドを追加するまでの既知の制約)。

## D0014 — 🚫 BLOCKING TODO: Corporate Actionsの取得元が未実装のため、Phase2のPipelineはsplit調整なし

**判断**: `scripts/jquants_lab_pipeline.py`は`RawOHLCVBar` -> `AdjustedOHLCVBar`の変換に
`apply_split_adjustments(bars, actions=[])`を使う(=常に無調整)。理由は、
J-Quantsから「株式分割の公表時刻(announced_at)」を取得する具体的なエンドポイントを
このセッションでは検証できておらず、確度の低い実装をするより「未調整であることを
明示する」方が安全なため。RawとAdjustedを明示的に分離する変換ステップ自体は必ず通す
(=`RawOHLCVBar`をそのまま返さず、`AdjustedOHLCVBar`(factor=1.0)へ変換してから
Backtest Engineに渡す)。

**🚫 BLOCKING(Phase2.1で格上げ)**: これは単なるTODOではなく、**実際の日本株を対象にした
(投資判断に使う)Backtestを開始する前に必ず解決しなければならないBLOCKING TODO**である。
対象期間・対象銘柄に株式分割等があった場合、無調整のまま計算されたリターンは誤りになる。
`scripts/jquants_lab_pipeline.py`は`--source jquants`実行時にこの警告を必ず表示する。

**Phase3 TODO**: J-Quants(または他のソース)からCorporate Actionsを
`announced_at`付きで取得する方法を確定し、`apply_split_adjustments_as_of`を
Pipelineに組み込む。

## D0015 — Provenanceの6段階チェーンは単純な線形モデルとして実装

**内容**: 「Experiment -> Hypothesis -> Strategy -> Processed Dataset -> Raw Snapshot ->
Source Request」を、各ノードが直接の親を1つだけ持つ線形チェーンとして実装した
(`lib/registry/provenance.py`の`ProvenanceStore`は元々D0009時点でこの制約を持つ)。

**理由**: 実際には1つのExperimentが複数のRaw Snapshot(価格+カレンダー等)や
複数のHypothesis由来のIdeaに依存しうるため、真に正確なモデルは有向非巡回グラフ(DAG)
だが、Phase2の目的は「Pipelineが最後まで一本通る再現可能な経路を持つこと」であり、
完全なDAG追跡の実装は過剰設計と判断した。`trace_to_origin()`は代表的な1系統
(daily_quotes snapshot経由)のみを遡る。

**Phase3以降で再検討する条件**: 複数の親を辿る必要が実運用で生じた場合、
`ProvenanceStore.all()`で全リンクを取得した上で、DAG探索に拡張する。

## D0016 — Raw Snapshot(実データ)は`.gitignore`対象、fixture Snapshotのみ追跡

**内容**: `Japanese_Equity_Lab/01_data/raw/jquants/`を`.gitignore`に追加した。
`01_data/raw/fixture/`(このセッションで動作確認した合成データのSnapshot)は
追跡対象のまま残す(Pipelineが実際に動いた証跡として、小さく再現可能なため)。

**理由**: 実データのRaw Snapshotは銘柄数・期間が増えると容量が大きくなり、
個人の取得タイミングに依存する(誰が実行しても同じ内容にはならない)ため、
`data/*.sqlite3`が既存リポジトリでgitignoreされているのと同じ理由で追跡しない。

**Phase3Aでの追記**: `LocalSnapshotAdapter`(`--source local`)が生成するRaw Snapshot
(`01_data/raw/jquants_local/`)も同じ理由で`.gitignore`へ追加した(D0025)。このセッションで
scratch検証用に生成した`jquants_local/`配下のファイルはコミット対象から外し、ローカルの
作業ディレクトリからも削除した(実データでも合成scratch dataでもない中途半端な検証物を
恒久的な証跡として残さないため)。同じ理由で、fixture Snapshotについても、既存の
デモとメトリクスが完全に一致するだけの重複した動作確認runは追加コミットしない
(`06_backtests/experiment_registry.jsonl`・`provenance.jsonl`は既存のPhase2.2デモのままで、
Phase3Aの動作確認(D0025のリファクタリング前後比較)はDECISIONS.mdの記述と
`13_tests/`のテストで裏付ける)。

---

## Phase 2.1(2026-08-16): Backtest Sample Metrics厳密化・Execution Outcome記録・再現性強化

Phase2完了報告に対し、sample_sizeの曖昧さ・Event StudyとPortfolio Simulationの区別・
価格欠損時のsilent skip・available_at/retrieved_atの混同確認・reproducibilityへの
git_dirty追加・Corporate ActionのBLOCKING TODO明示の6点の指摘を受け、以下を実施した。

## D0017 — `BacktestMetrics.sample_size`を廃止し、signal/execution関連の指標を明示

**変更内容**: `sample_size`(意味が曖昧: 銘柄数なのかトレード数なのか不明瞭だった)を
`unique_tickers`に改名した。さらに`signal_count` / `executed_count` / `unexecuted_count` /
`execution_rate` / `unique_entry_dates` / `execution_outcomes`を新設した。
`TradeResult`に`entry_date: date`を追加(`unique_entry_dates`計算に必要)。

**理由**: 「trade_countが多い」ことと「独立した検証を多数行った」ことは同義ではない。
holding期間が重なるtradeは統計的に独立なサンプルとみなせない。`unique_entry_dates`を
`trade_count`と並べて表示することで、この違いを利用者が見落とさないようにする。
また、「シグナルは出たが執行できなかった」件数を隠さず`unexecuted_count`として
表示することも、Multiple Testingの原則(良い結果だけを見せない)をシグナル単位にも
拡張する狙いがある。

**デメリット**: `BacktestMetrics`のフィールド数が増え、`compute_metrics()`の呼び出しが
やや複雑になった(`signal_count`/`execution_outcomes`を渡さない場合は
`execution_rate=None`になる後方互換動作とした)。

## D0018 — Portfolio SimulationのデフォルトをNO_REENTRY_WHILE_POSITION_OPENとし、
Event Studyとの違いを明文化

**変更内容**: `PositionPolicy`(現時点では`NO_REENTRY_WHILE_POSITION_OPEN`のみ)を
`BacktestRunConfig`に追加し、`BacktestEngine.run()`の既定動作とした。同一銘柄で
既にポジションを保有している間に出た追加シグナルは`ExecutionOutcome.SKIPPED_POSITION_OPEN`
として記録し、新規建てしない。RESEARCH_RULES.mdに「Event StudyとPortfolio Simulationの
違い」を新設し、Event Studyでoverlapping observationsを許容する場合はその旨を明記する
運用ルールを追加した。

**理由**: `run()`が実装するのはPortfolio Simulation(実際に資金を配分する前提)であり、
同一銘柄への重複建てを黙って許すとholding期間の重複によるサンプルの疑似独立性が
生まれてしまう。Event Study的な分析(overlap許容)をしたい場合は`compute_metrics()`を
直接使う経路を用意し、`run()`とは別の関心事として明確に分離した。

## D0019 — Execution Outcomeを必ず記録し、silent skipを廃止

**変更内容**: `ExecutionOutcome`(`EXECUTED` / `UNEXECUTABLE_NO_OPEN` / `MISSING_PRICE` /
`OUTSIDE_DATA_RANGE` / `SKIPPED_POSITION_OPEN`)を導入し、`run()`内の全ての
`continue`(スキップ)経路で対応するoutcomeを`Counter`に記録するようにした。
`BacktestMetrics.execution_outcomes`として最終結果に残す。

**理由**: Phase2完了時点の実装は、価格欠損・Calendar範囲外のトレードを黙って
スキップしており、「何件のシグナルのうち何件が何の理由で執行できなかったか」が
結果から分からなかった。これは「良い結果だけを見せない」というRESEARCH_RULES.mdの
原則に反する。

**テスト時に判明した注意点**: `NO_REENTRY_WHILE_POSITION_OPEN`の下では、ある1回の
価格欠損が「その特定のトレードを消す」とは限らない(翌営業日に再試行して成功しうる)。
このためテストは`trade_count`の増減ではなく`execution_outcomes`の中身を直接検証する
形に修正した(`test_run_skips_trades_with_missing_execution_price_instead_of_fallback`)。

## D0020 — Reproducibility Fingerprintに`git_dirty`を追加

**変更内容**: `lib/reproducibility.is_git_dirty()`(`git status --porcelain`の出力有無で判定、
判定不能ならNone)を追加し、`ReproducibilityFingerprint.git_dirty`として記録するようにした。
`scripts/jquants_lab_pipeline.py`はdirtyな場合、標準出力に警告を表示する。

**理由**: `code_commit`だけでは、そのコミット以降にworking treeを変更した状態で
実行した場合に「完全に同じコードで実行した」ことを保証できない。`git_dirty=True`を
明示することで、再現性が保証されない実行だったことをExperiment記録から追跡できる。

## D0021 — available_atとretrieved_atの分離を専用テストで確認

**変更内容**: `13_tests/test_available_at_vs_retrieved_at.py`を新設し、(1)数年前の市場
データを「今日」取得しても`available_at`は当時の大引けのままであること、(2)仮に
`retrieved_at`を`available_at`として誤用した場合にLook-ahead判定が壊れることの両方を
直接確認した。`lib/data_sources/base.RawFetchResult.retrieved_at`のdocstringに
両者の違いを明記した。

**確認結果**: `BacktestEngine.run()`は`available_at`を常に`lib.market_calendar.session_close_at()`
(市場の大引け)から導出しており、`retrieved_at`を一切参照していないことをソースコード上でも
直接確認した(`test_engine_derives_available_at_from_market_close_not_retrieved_at`)。
既存実装が既にこの意味を満たしていたため、ロジック自体の修正は不要だった。

---

## Phase 2.2(2026-08-16, Phase2 FINAL微修正): Execution Metrics分離・Behavioral Test・Portfolio Scenario Fixture

Phase2.1完了報告に対し、(1)SKIPPED_POSITION_OPENがExecution Failureと同じ
「unexecuted」に丸められている、(2)available_at/retrieved_atのテストがソース読解に
留まっている、(3)Portfolio Simulation固有の挙動(Policy Skip・Execution Failure・
複数銘柄・保有中再Signal)を専用に確認するFixtureが無い、の3点の指摘を受け、
以下を実施した。この対応をもってPhase2をFINALとして扱う(ユーザー指示)。

## D0022 — Policy SkipとExecution Failureを分離した指標へ再編

**変更内容**: `BacktestMetrics.unexecuted_count` / `execution_rate`(Phase2.1で導入)を
廃止し、`policy_skipped_count` / `order_attempt_count` / `execution_failed_count` /
`signal_to_trade_rate` / `order_execution_rate`に置き換えた。`ExecutionOutcome`は
維持しつつ、`POLICY_SKIP_OUTCOMES`(`SKIPPED_POSITION_OPEN`)と
`EXECUTION_FAILURE_OUTCOMES`(`UNEXECUTABLE_NO_OPEN` / `MISSING_PRICE` /
`OUTSIDE_DATA_RANGE`)という2つの分類集合を新設し、`compute_metrics()`は
`execution_outcomes`からこれらを機械的に集計する(呼び出し側が別途カウントを
渡す必要はない)。

**理由**: Phase2.1時点の`unexecuted_count = signal_count - executed_count`は、
「Portfolio Policyにより意図的に見送った」ことと「執行しようとしたが失敗した」ことを
同じ数字に丸めてしまい、Pipelineの健全性(データ欠損がどれだけあるか)と
Portfolio Policyの効き方(重複建てをどれだけ防いでいるか)を区別できなかった。

**デメリット**: またしてもBacktestMetricsのフィールドが変わるため、Phase2.1で
一度archiveした demoデータと同様、Phase2.1時点のexperiment_registry.jsonlも
現行スキーマでは読み込めなくなる。同じ手順(archiveへ退避、コードで再実行)で対応した。

## D0023 — available_at/retrieved_atの分離をBehavioral Testで直接確認

**変更内容**: `13_tests/test_available_at_vs_retrieved_at.py`に、ソースコード読解だけでなく
実際にPipelineを動かして確認するテストを追加した。
(1) 同一payload(同一のavailable_at相当)で`RawFetchResult.retrieved_at`だけを
大きく変えた2つのSnapshotから、変換〜`BacktestEngine.run()`までの全経路を実行し、
`BacktestMetrics`が完全に一致することを確認(`test_retrieved_at_changing_alone_does_not_change_the_investment_decision`)。
(2) `available_at`だけを未来へ変更すると`BacktestEngine.build_signal_input()`が
`LookAheadBiasError`を送出することを確認
(`test_moving_available_at_into_the_future_triggers_lookahead_error_via_engine`)。

**理由**: 「ソースコードにretrieved_atという文字列が出てこない」ことの確認だけでは、
将来別の場所で誤って混同するリグレッションを検知できない。実際の挙動として
「retrieved_atを変えてもInvestment Decisionは変わらない」「available_atを変えると
PIT判定が変わる」という対称的な結果を、同じ形式のテストとして残すことで、
今後この分離が崩れた場合にテストが失敗するようにした。

## D0024 — Portfolio Scenario Fixtureを追加(System Behavior Test専用)

**変更内容**: `13_tests/fixtures/portfolio_scenario.json`を新設した。既存の
`synthetic_jquants_daily_quotes.json`(Pipeline Validation Strategy用、単調な右肩上がり/
右肩下がりデータ)とは別に、Portfolio Simulationの分岐(Policy Skip・Execution Failure・
複数銘柄・異なる日付でのSignal・正常なExecution/Exit)を1本のシナリオへ意図的に
詰め込んだ。Signalの発生日は間接的な条件(モメンタム等)ではなく、fixtureの
`_scenario.signal_dates`が示す日付そのものを使う専用のsignal_fnで直接指定する
(`13_tests/test_portfolio_scenario.py`)。

**理由**: 既存のPipeline Validation Fixtureは単調な価格推移のため、
`SKIPPED_POSITION_OPEN`や`UNEXECUTABLE_NO_OPEN`が「たまたま」発生することはあっても、
狙って発生させたものではなかった。Portfolio Simulation固有の分岐を確実にカバーする
専用のFixtureを用意し、Strategy Performance評価に使うFixtureとは目的を明確に分離した
(fixture冒頭の`_disclaimer`に明記)。

---

## Phase 3A(2026-08-16): 実J-Quantsデータ投入によるPipeline End-to-End検証

Phase2 FINAL後、「Phase2までfixtureで検証したResearch Pipelineに、実際のJ-Quants
日本株データを投入しても、既存設計を壊さずEnd-to-Endで動作するか」を確認する目的で
着手した。本セッションでもD0012同様、J-Quants等の外部APIへ一切疎通できないことを
最初に再確認した(`api.jquants.com`へのCONNECTが403で拒否、D0012時点と同一の症状)。
そのため本Phaseの実データ検証は、ユーザーがローカル環境で取得したJ-Quantsレスポンスを
読み込む`LocalSnapshotAdapter`経由の経路を新設し、その経路で「配管(pipeline plumbing)」を
検証することに主眼を置いた。「実際の市場データでの検証」そのものは、ユーザーが
ローカルでデータを取得してこのPipelineに投入するまで完了しない(Phase3A完了報告参照)。

## D0025 — `LocalSnapshotAdapter`を新設し、`--source local`でPipelineに接続

**変更内容**: `lib/data_sources/local_snapshot.py`に、ユーザーがローカル環境で
あらかじめ取得したJ-Quants JSON/CSVファイル(`daily_quotes_<code>.json`等の命名規約、
モジュールdocstring参照)を読み込み、既存の`DataSourceAdapter` Protocolを満たす
`LocalSnapshotAdapter`を実装した。`scripts/jquants_lab_pipeline.py`に
`--source {jquants,fixture,local}`と`--local-snapshot-dir`を追加し、
`_build_adapter()`で分岐させた。

**理由**: このセッションからは実際にJ-Quantsへ疎通できないため、「Pipelineが実データの
形状(フィールド名・型・欠損パターン)を正しく扱えるか」を、ネットワーク接続なしに
検証する手段が必要だった。ユーザーが自分のPC(ネットワーク制限のない環境)で
J-Quantsから取得したファイルをこのSourceへ渡すことで、Backtest Engine側のコードを
一切変更せずに実データ検証へ移行できる設計にした(`DataSourceAdapter`抽象化の
恩恵、D0012と同じ設計思想)。

**retrieved_atの扱い**: ファイルのmtimeをデフォルトの`retrieved_at`として使う
(コンストラクタで明示的に上書き可能)。ファイルがいつ取得されたかの正確な記録は
ユーザー自身の管理に委ねる(D0021で確認した通り、`retrieved_at`はPIT判定に使われない
ため、多少不正確でもBacktest結果自体には影響しない)。

## D0026 — `DataSourceAdapter`に`fetch_index_prices`/`fetch_listed_info`を追加

**変更内容**: `lib/data_sources/base.DataSourceAdapter` Protocolへ、指数データ
(TOPIX等)取得用の`fetch_index_prices(index_code, start_date, end_date)`と、
銘柄マスタ取得用の`fetch_listed_info(as_of=None)`を追加した。`JQuantsAdapter`
(`/indices`・`/listed/info`)、`FixtureDataSourceAdapter`(既存fixtureへの
後方互換のため`"indices"`/`"listed_info"`キーが無ければ空ペイロードを返す)、
`LocalSnapshotAdapter`の3実装すべてに追加した。

**理由**: D0013(TOPIX取得は未実装、Phase3 TODO)を解消するため。個別銘柄の
`fetch_daily_quotes`と同じ抽象化パターンをそのまま再利用することで、
Backtest Engine・Benchmark比較ロジック側の変更を発生させずに済んだ。

**未検証の前提(引き継ぎ)**: `/indices`のレスポンス形状は`/prices/daily_quotes`と
同じOpen/High/Low/Close/Volumeを持つという前提で`index_prices_payload_to_raw_bars()`を
実装したが、実レスポンスでの検証はできていない。TOPIXの`index_code`も
`"0000"`と仮定しているが未検証(公式ドキュメントからの推測)。ユーザーがローカルで
実際に`/indices`を叩いた結果、形状やコードが異なる場合は、この関数だけを修正すれば
Pipelineの他の部分には波及しない設計になっている。

## D0027 — Corporate Action Hint検出を「前日比の変化」ベースに修正(バグ修正)

**問題**: `detect_split_hints_from_daily_quotes()`の初期実装は、`AdjustmentFactor != 1.0`
であるすべての行を分割候補として抽出していた。手元で用意したJ-Quants形状の
scratch dataで検証したところ、「分割後もAdjustmentFactorが同じ値を保持し続ける」
という(ありうる)convention下で、1回の分割に対し100件以上の重複したhintが
生成されることが判明した。これは実際のJ-Quantsデータでも同様に誤発火しうる
実バグと判断した(単なるテストデータの偶然ではない)。

**変更内容**: 銘柄コードごとに前日の`AdjustmentFactor`を追跡し、
「前日から値が変化し、かつ1.0でない」日だけをhintとして抽出するよう修正した
(`Japanese_Equity_Lab/lib/data_sources/convert.py`)。この方式は、
「変化した初日だけ1.0以外になる」実装・「変化後も同じ値を保持し続ける」実装の
どちらのconventionでも重複なく効力発生日候補を抽出できる。回帰テスト
(`test_detect_split_hints_deduplicates_when_factor_stays_elevated_across_many_days`)
を追加した。

**このhint自体の位置づけ(変更なし)**: `announced_at=None`のまま抽出するため、
既存のPIT-safe変換`apply_split_adjustments_as_of()`に渡すと`LookAheadBiasError`で
拒否される(意図した挙動)。D0014のBLOCKING TODO(announced_at付きCorporate Action
取得元が未実装)は本Phaseでも未解決のまま。このhintは「事後的な参考情報の表示」
以外の用途では使用禁止であることを`_SPLIT_HINT_NOTE`とRESEARCH_RULES.mdに明記する
(Phase3A完了報告参照)。

## D0028 — Universeへ`/listed/info`を接続し、Survivorship Bias自動検出を追加

**変更内容**: `listed_info_payload_to_listing_records()`(`lib/data_sources/convert.py`)で
`/listed/info`ペイロードを`ListingRecord`へ変換し、`scripts/jquants_lab_pipeline.py`が
実データSource(`jquants`/`local`)実行時にこれを`ListingBasedUniverseProvider`へ渡して
`as_of()`を呼ぶようにした。`lib/universe.py`の`UniverseSnapshot`に
`survivorship_bias_unresolved: bool`フィールドを追加し、`ListingBasedUniverseProvider`が
「全listingにdelisting_dateが無い」場合に自動的にTrueを立てるようにした
(`_auto_detect_survivorship_bias()`)。

**理由**: `/listed/info`が(未検証の限りでは)ある時点でのスナップショットに過ぎず、
`listing_date`/`delisting_date`に相当するフィールドを含むかどうかが不明なため、
含まれない場合は正直に`None`のままにし(数値を推測で埋めない方針)、その結果として
「現在の上場銘柄だけを過去へ遡らせている」状態(Survivorship Bias未解消)を
機械的に検出してBacktest結果に警告として残せるようにした。

**この結果に基づくBacktestの解釈上の制約**: Phase3Aで検証した`--source local`経路の
scratch実行では`survivorship_bias_unresolved=True`が常に立った(scratch dataに
delisting_dateを含めなかったため)。実際のJ-Quants `/listed/info`が
delisting_dateを含むかどうかは未検証であり、ユーザーがローカルで実データを
取得した際に確認が必要(Phase3A完了報告のTODO参照)。

## D0029 — 実際の日本の祝日を手動検証したTradingCalendarテストを追加

**変更内容**: `13_tests/test_trading_calendar_real_holidays.py`を新設し、2024年の
実際の祝日・年末年始休場(元日・成人の日・振替休日群・ゴールデンウィーク・
海の日・敬老の日・秋分の日・スポーツの日・文化の日振替・年末休場)を手動で
検証した上で`TradingCalendar`を構築し、(1)平日かつ祝日でない日は取引日、
(2)土日は非取引日、(3)平日だが祝日である日は非取引日(単純な曜日判定では
検出できないケース)、(4)ゴールデンウィークを挟んだ`next_trading_session`/
`previous_trading_session`の解決、(5)範囲外の日付は「平日だから取引日だろう」と
推測せず例外を送出すること、(6)2024-11-05の取引時間変更境界、をそれぞれ確認した。

**理由**: このセッションからは実際のJ-Quants `/markets/trading_calendar`
レスポンスを取得できないため、「機械的な曜日判定ではなく、実際の祝日・休場日を
正しく扱える」ことを、広く確認可能な公知の祝日情報を使って独立に検証した。
このテストは網羅的な祝日カレンダーの提供や祝日判定ロジックの実装ではなく、
既存の`TradingCalendar`(データ駆動、内部にロジックとして祝日を持たない設計)が
正しいtrading_datesさえ与えられれば正しく動くことの確認である。本番運用では
必ずJ-Quants等の実データからTrading Calendarを構築すること(テストファイル冒頭に
明記)。

## D0030 — `scripts/fetch_jquants_local_snapshot.py`を新設し、`LocalSnapshotAdapter`用の
取得手順をコードとして提供

**変更内容**: `JQuantsAdapter`をそのまま再利用してJ-Quants実APIへ接続し、結果を
`LocalSnapshotAdapter`が読める命名規約・JSON形状(`daily_quotes_<code>.json`等)で
`Japanese_Equity_Lab/01_data/raw/local_snapshot_input/`(新規`.gitignore`対象)へ
保存する取得専用スクリプトを追加した。ユーザー向け手順は
`Japanese_Equity_Lab/LOCAL_DATA_FETCH_GUIDE.md`にまとめた。

**理由**: 「ユーザーが手作業でcurl等を叩いてJSONを整形する」手順書だけでは、
エンドポイント名・パラメータ名・認証フローの知識が`JQuantsAdapter`とドキュメントの
2箇所に重複し、どちらかが将来ズレる(ドキュメントの記載が古くなる)リスクがある。
既存の`JQuantsAdapter`をそのまま呼び出すスクリプトにすることで、エンドポイント・
パラメータの唯一の情報源(single source of truth)を`lib/data_sources/jquants.py`に
保つ。取得したペイロード(市場データ)のみをファイルへ書き出し、リフレッシュ
トークン・IDトークンはいかなるファイルにも出力しない(既存の認証情報保護方針を維持)。

**このスクリプトの出力の位置づけ**: `01_data/raw/local_snapshot_input/`は
「ユーザー手元の作業コピー」であり、`lib.snapshot.RawSnapshotStore`が管理する
Immutable Raw Snapshot(`01_data/raw/local/`)そのものではない。正式なSnapshotは
Pipeline実行時(`--source local`)に別途生成される。この区別を明確にするため、
出力先ディレクトリ名を`01_data/raw/jquants/`(D0016で追跡除外済みの、Pipelineが
生成する正式なRaw Snapshot置き場)とは別にした。

---

## Phase 3A.1(2026-08-16): J-Quants API V2 Migration

Phase3A完了報告に対し、ユーザーから「現在の契約プランはLight」「`JQuantsAdapter`が
現行API V2ではなく旧V1仕様をかなり含んでいる」という指摘を受けた。Phase3Bには進まず、
V1依存を全面的に削除しV2へ移行することをPhase3A.1として実施した。

## D0031 — J-Quants API V1依存を全面的に削除し、V2(ユーザー提示仕様)へ移行

**変更内容**: `lib/data_sources/jquants.py`を全面書き換えし、認証方式を
`token/auth_refresh`(リフレッシュトークン→IDトークン)から`x-api-key` Header方式
(環境変数`JQUANTS_API_KEY`)へ変更した。Endpointを以下へ全面差し替えた。

| 旧(V1、削除済み) | 新(V2) |
|---|---|
| `/prices/daily_quotes` | `/v2/equities/bars/daily` |
| `/markets/trading_calendar` | `/v2/markets/calendar` |
| `/indices`(`code="0000"`推測) | `/v2/indices/bars/daily/topix`(TOPIX専用) |
| `/listed/info` | `/v2/equities/master` |
| (無し) | `/v2/indices/bars/daily`(一般指数、既定Pipelineでは未使用) |

Field名も`Open/High/Low/Close/Volume`から`O/H/L/C/Vo`(+`Va`/`AdjFactor`/`AdjO`〜`AdjVo`/
`UL`/`LL`/`MktCap`/`ExRT`)へ、Trading Calendarの`HolidayDivision`から`HolDiv`へ変更した。
レスポンスは`{"data": [...], "pagination_key": ...}`形式を前提とし、`pagination_key`が
返る限り追加リクエストして結合する処理を`JQuantsAdapter._get_all_pages()`に実装した。
`DataSourceAdapter` Protocolのメソッド名も`fetch_daily_quotes`→`fetch_equity_bars`、
`fetch_index_prices`→`fetch_topix_bars`(+`fetch_general_index_bars`)、
`fetch_listed_info`→`fetch_equities_master`へ改名し、`FixtureDataSourceAdapter`・
`LocalSnapshotAdapter`双方も同じInterfaceへ揃えた。V1形状のfixtureファイル
(`synthetic_jquants_daily_quotes.json`・`portfolio_scenario.json`)は
`99_archive/13_tests/fixtures/`へ退避し(削除しない)、V2形状の新fixture
(`synthetic_jquants_v2_bars.json`・`portfolio_scenario_v2.json`)と、Endpoint別の
小さなGolden Fixture(`equities_bars_daily_v2.json`等4種)を新設した。

**Endpoint・Field名の情報源についての重要な注記**: このセッションはJ-Quants公式API・
公式ドキュメント(`jpx.gitbook.io`)のいずれにもネットワークポリシーにより疎通できない
(`WebFetch`でも同一の`EGRESS_BLOCKED`を確認、D0012/D0025と同じ制約)。したがって
上記のV2 Endpoint・Field名は、**ユーザーがこのセッション内のメッセージで明示した仕様を
Canonical Specificationとしてそのまま実装したものであり、このセッション自身が公式資料や
実APIで検証したものではない**。`HolDiv`の値("1"が取引日、等)の意味は特にユーザーからも
明示されなかったため、V1時代の理解(未検証)を暫定的に引き継ぎつつ、
`trading_calendar_payload_to_calendar()`に`trading_hol_div_values`引数を追加し、
実データ確認後に呼び出し側で上書きできるようにした(推測を恒久的な既定値として
固定しないための設計)。ローカル環境での疎通確認後、Field名や値の意味が異なると
判明した場合は`lib/data_sources/jquants.py`・`lib/data_sources/convert.py`のみを
修正すればよい(`BacktestEngine`側は無変更)。

## D0032 — Corporate Actionを「Case A(Announcement Signal)」と「Case B(Price
Series連続化)」に分離し、Case Bはannounced_at無しでもPIT-safeに扱えると判断

**問題**: 既存の`apply_split_adjustments_as_of()`は、`announced_at`が無いCorporate
Actionを一律`LookAheadBiasError`で拒否していた。V2の`AdjFactor`/`ExRT`は公表時刻を
伴わないため、この設計のままではPrice Series連続化(株価が分割で不連続になることを
防ぐ用途)すら一切できなかった。

**判断**: Corporate Actionの用途を以下の2つに明確に分離した。

- **Case A(Announcementを取引Signalとして使う)**: 「将来分割される」という情報を
  事前に知って売買判断に使う用途。これには本物の公表時刻(`announced_at`)が必須であり、
  V2の`equities/bars/daily`にはこの情報が無い(公表時刻を返す別のDisclosure系Endpointが
  必要だが、今回は対象外)。既存の`apply_split_adjustments_as_of()`はこのCase A専用として
  そのまま維持した(挙動・シグネチャとも変更なし)。
- **Case B(Price Seriesの連続化)**: 過去のPrice Featureが分割によって不連続にならない
  ようにする用途。V2の`AdjFactor`/`ExRT`はEvent当日のBar行そのものに機械的に付与される
  (=事前の公表を経由しない)。したがって、その日のBarデータ自体が取得可能になる時刻
  (`session_close_at(effective_date)`、既存のRawOHLCVBarのavailable_atと同じ導出元)を
  過ぎていれば、このEventも同時に「知り得る」情報であり、別途`announced_at`を要求する
  必要は無いと判断した。新設した`build_provider_derived_adjusted_bars()`
  (`lib/schemas/price_data.py`)がこのCase Bを担う。`as_of`時点でまだ取得可能でないはずの
  Eventが混入していれば`LookAheadBiasError`で拒否する(Case Aの「未公表」ケースと同様、
  黙って除外しない)。

**Event検出ロジックの変更(V1→V2)**: `detect_split_hints_from_daily_quotes()`
(前日との差分を見る、Phase3AでD0027として一度修正した実装)を廃止し、
`detect_corporate_action_events_from_equity_bars()`に置き換えた。V2では
「AdjFactorはCorporate Actionの権利落ち日のrecordそのものに記録される」という
ユーザー提示仕様に基づき、前日比較ではなく「その行が`AdjFactor != 1`または`ExRT`が
設定されているか」だけでEvent当日を判定する(ユーザー指定のsynthetic test: Day1
`AdjFactor=1` / Day2 `AdjFactor=0.5,ExRT="1"` / Day3 `AdjFactor=1` →Day2の1件のみ認識、
`test_convert_phase3a.py`で確認)。検出したEventは新設の
`CorporateActionType.ADJUSTMENT_EVENT`(分割か併合かを断定しない汎用型)として扱う。

**未解決のまま残した点(重要)**: `build_provider_derived_adjusted_bars()`は
`raw_adj_factor`をRaw価格へ「乗算」する慣習(`adjusted = raw × Π(未来イベントのfactor)`)を
仮定しているが、この向き(掛けるか割るか)はJ-Quants V2公式ドキュメントで確認できて
いない(このセッションは疎通できない)。誤った向きで適用すると価格を桁違いに歪める
リスクがあるため、`scripts/jquants_lab_pipeline.py`は**この関数を実際のBacktest実行には
まだ組み込まず**(`apply_split_adjustments(bars, [])`のまま、無調整)、Corporate Action
Eventの検出・件数表示のみ行う。したがって、D0014のBLOCKING TODOは実データBacktestに
ついて実質的に残ったままである(理由がCase A/B未分離からAdjFactorの向き未検証へ変わった)。
`LOCAL_DATA_FETCH_GUIDE.md`に、実データ入手後にAdjFactorの向きをJ-Quants自身の`AdjC`と
突き合わせて検証する手順を追記した。

## D0033 — `DataSourceCapabilities`の導入とUniverse/Company Nameまわりの修正

**変更内容**:

1. `lib/data_sources/base.DataSourceCapabilities`を新設し、`daily_prices` /
   `trading_calendar` / `topix` / `listed_master` / `general_indices`の利用可否を
   表現できるようにした。既定値`LIGHT_PLAN_ASSUMED`はユーザー申告のLightプランを
   踏まえた**未検証の推測**であり、契約状況の確認はユーザー自身に委ねる。
   Adapterの`fetch_*`は、この構造体を理由に事前ブロックはしない(実際のAPI呼び出しに
   任せ、利用不可なら本物のエラーがそのまま`DataSourceError`として伝わる設計。
   他Providerへのsilent fallbackは行わない、RESEARCH_RULES.md参照)。
2. Universeを`/listed/info`から`/v2/equities/master`へ接続先変更した
   (`equities_master_payload_to_listing_records()`)。
3. `ListingRecord`に`company_name`フィールドを追加し、`lib.universe`に
   `check_company_name_consistency(expected_names, listings)`を新設した。手入力の
   Ticker→会社名対応をCanonical Dataとして扱わず、Masterと矛盾する場合に警告文字列を
   返す(例外にはしない)。`scripts/jquants_lab_pipeline.py`は実データSource利用時に
   これを呼び出し、警告があれば標準出力に表示する。
4. **誤りの訂正**: `LOCAL_DATA_FETCH_GUIDE.md`等で「3626 = TOKAIホールディングス」と
   誤って記載していた。正しくは3626 = TIS株式会社、TOKAIホールディングス = 3167。
   ユーザーからの指摘を受けて全箇所を修正した。今後はコード上の会社名ラベルも
   手入力ではなく`equities_master`から解決することを推奨する
   (`check_company_name_consistency`参照)。

---

## Phase3A.1 追補(2026-08-16): HolDiv/AdjFactorの公式仕様確定

Phase3A.1完了報告に対し、ユーザーからHolDivの値の意味とAdjFactorの公式計算方法を
確定情報として提示された。D0031〜D0033で「未検証の推測」としていた箇所のうち、
この2点は確定情報へ差し替えた。

## D0034 — HolDiv/AdjFactorを公式仕様(確定)へ差し替え、Price Continuity Adjustmentを
PIT-safeに実装

**HolDiv(確定)**: `lib/data_sources/convert.py`に公式の値と意味を定数として明記した。

```
0 = Non-business day
1 = Business day
2 = Day of TSE Half-Day Trading Sessions
3 = Non-business day (with holiday trading)
```

日本株現物Backtestのデフォルトを`tradable = {1, 2}`(`_TRADING_HOL_DIV_DEFAULT`)、
`non_tradable = {0, 3}`とした(現物Cash Equity Pipelineでは3も非取引日として扱う、
ユーザー確定仕様)。`trading_hol_div_values`引数によるConfigurable設計は維持しつつ、
既定値はもはや「未検証の推測」ではなく確定仕様として扱う。HolDiv 0/1/2/3それぞれの
Test(`test_trading_calendar_payload_to_calendar_uses_official_hol_div_semantics`)を追加した。

**AdjFactor(確定)**: J-Quants V2のAdjFactorはCorporate Actionのex-dateのrecordに
記録され、以下の計算方法が公式仕様であることが確定した。

```
Adjusted Price  = Raw Price  × Π(そのバー日より後にeffectiveなAdjFactor)
Adjusted Volume = Raw Volume ÷ Π(そのバー日より後にeffectiveなAdjFactor)
```

ユーザー提示の例(2024-01-10 C=980,AdjFactor=1.0 / 2024-01-11 C=480,AdjFactor=0.5(ex-date)
/ 2024-01-12 C=500,AdjFactor=1.0 → Adjusted Closeは01-10=490, 01-11=480(ex-date当日は
無調整), 01-12=500)で確認したところ、D0032で実装した`build_provider_derived_adjusted_bars`
の「イベント効力発生日より前のバーにのみ乗算する」ロジックは、既にこの公式仕様と
**一致していた**(「乗算慣習」という一般論からの推測だったが、結果的に正しい向きだった)。
したがって計算式自体の変更は無く、ドキュメント上の「未検証」という表現を確定仕様の説明へ
差し替えた。出来高の除算(`volume / cumulative_factor`)も同様に既存実装のまま確定した。
公式の3ケース(as_of=ex-date前日・ex-date当日close・ex-date翌日)をそれぞれ
`test_build_provider_derived_adjusted_bars_scenario_{before,at,after}_ex_date`として
`13_tests/test_convert_phase3a.py`に追加し、ユーザー提示の数値と完全一致することを確認した。

**PIT-safe gateの挙動変更(重要)**: これまで`build_provider_derived_adjusted_bars`は、
as_of時点でまだ効力発生日のBarが取得可能でないはずのEventが混入していた場合
`LookAheadBiasError`で拒否していた(Case Aの「未公表」ケースを模した設計)。しかし
ユーザーの提示したCase A(as_of=2024-01-10、1/11の未来Eventが存在しても例外にならず、
単に無調整のまま980を返す)を踏まえ、**エラーではなく黙って調整対象から除外する**
挙動へ変更した。理由: Case Bのイベントには「発表済みだがまだ効力未発生」という
Case A的な中間状態が無く、単に「まだ効力発生日のBarが取得可能になっていないだけ」
という通常の時系列進行にすぎない。Backtest Pipelineがある時点までの全Raw/Event Dataを
保持したまま複数のdecision_atで繰り返しこの関数を呼ぶ運用を想定すると、「まだ知り得ない」
Eventが渡された集合に含まれること自体はむしろ通常の状態であり、それをエラー扱いすると
実用上扱いづらい。異常なのは「未来のEventを適用してしまう」ことであり、本関数は
それを構造的に防ぐことで安全性を担保する。

**ExRTとの役割分離**: `AdjFactor != 1`のみをPrice Adjustmentの対象とし、`ExRT`が
設定されているだけの行(`AdjFactor == 1`)は独自の補正係数を推測して適用しない
よう明示的にガードした(数学的には1.0を掛けても無害だが、設計意図を明示するため)。
`ExRT`はCorporate Action / ex-right eventのmetadataとして`CorporateAction`に
保持され続ける(`detect_corporate_action_events_from_equity_bars`は引き続き
`AdjFactor != 1`または`ExRT`ありの行をEventとして検出する)。

**依然として実Backtestへ適用しない理由(BLOCKING TODOの性質が変化)**:
`build_provider_derived_adjusted_bars`自体は上記の通りPIT-safeに実装済みだが、
`scripts/jquants_lab_pipeline.py`はまだこれを`price_history`の構築へ組み込んでいない。
理由は新たに判明した設計上の制約: `BacktestEngine.run()`(`lib/backtest/engine.py`)は
`price_history`を**1回だけ事前計算**し、各`decision_at`ではそこから
`session_date <= decision_date`のスライスを取り出すだけの設計になっている。仮に
`build_provider_derived_adjusted_bars`を単一の固定`as_of`(例えば実行時点や対象期間の
終端)で事前計算すると、Walk-Forwardで複数のdecision_atを横断する場合、**一部の
decision_atにとっては「まだ知り得ないはずの将来のCorporate Actionで調整された価格」を
見てしまう**(=事前計算時のas_ofより前の全decision_atに対して一律に同じ調整後価格を
渡すことになるため)。これは関数自体のバグではなく、「事前計算1回+スライス」という
既存Engineアーキテクチャと「decision_atごとに異なるAs-of Adjusted Seriesが必要」という
Case Bの要件が噛み合わないことによる、より上位の設計課題である。この配線変更
(price_historyをdecision_atごとに再計算する、あるいはEngine内でCorporate Action
イベントを直接扱えるようにする等)は、既存Backtest Engineの構造変更を伴うため、
「必要性がない限り変更しない」というPhase3Aの指示を踏まえ、Phase3A.1では見送り、
Phase3B以降の検討事項とした。したがって`scripts/jquants_lab_pipeline.py`は引き続き
`apply_split_adjustments(bars, [])`(無調整)のままである。

---

## Phase3A.2(2026-08-16): PIT-safe Corporate Action AdjustmentのEngine配線

Phase3A.1をFINALとした上で、D0034で特定した「全期間共通の事前計算済みAdjusted
price_historyを使い回すため、Walk-Forwardの一部decision_atが未来のCorporate Actionで
調整された価格を見てしまいうる」という問題**だけ**を解消することをPhase3A.2として
実施した(新機能追加はせず、この問題の修正に限定)。

## D0035 — `PriceHistorySource` Protocolを導入し、`BacktestEngine`をdecision_atごとの
As-of Adjustmentへ対応させる

**変更内容**: `lib/backtest/price_history.py`を新設し、以下を実装した。

- `PriceHistorySource`(Protocol): `bars_up_to(code, as_of)` /
  `bar_on(code, session_date, as_of=...)`の2メソッドのみを持つ。`BacktestEngine`は
  このInterfaceにしか依存せず、Corporate Action Adjustmentの具体的な実装
  (Provider固有ロジック含む)を一切知らない(ユーザー要求のとおり)。
- `StaticPriceHistory`: 既に確定したBar列をそのまま返す(Corporate Action調整をしない)。
  Phase3A.1以前の`price_history`引数(plain dict)と完全に同じ挙動を再現する
  (fixture・株式分割を扱わないテスト向け)。
- `AsOfAdjustedPriceHistory`: Raw Price History + Corporate Action Eventsから、
  呼び出しのたびに(=decision_atごとに)`build_provider_derived_adjusted_bars`を
  呼び出してPIT-safeなAdjusted Bar列を構築する。銘柄ごとに独立して計算するため、
  Ticker間の影響が構造的に混入しない。

`lib/backtest/engine.py`の`BacktestEngine.run()`は、`price_history`引数の型を
`Mapping[str, Sequence[AdjustedOHLCVBar]]`から`PriceHistorySource`へ変更した。
内部の実装は、以前は`price_history`(dict)を一度だけ`code`でスライスして
`bars_for_code`を作り、それをループ全体で使い回していたが、これを廃止し、
decision_dateごとに`price_history.bars_up_to(code, as_of=session_close_at(decision_date))`
を呼ぶよう変更した。全期間共通の事前計算済みSeriesを保持する変数は存在しない。

**Trade Entry/Exit価格の扱い(スコープ拡張の必要性)**: Feature/Signal計算だけでなく、
Entry/Exitの約定価格取得(旧`bars_by_date.get(execution_date)`)も同じ`price_history`
(廃止された単一の全期間Series)から取っていたため、これも`price_history.bar_on()`
経由に変更する必要があった。Entry/Exitは両方とも`trade_as_of = session_close_at(exit_date)`
という同一のas_ofで取得する(保有期間中にCorporate Actionが発生していても、Entry/Exitを
同じ基準で調整することでReturn計算の連続性を保つ。これはdecisionのPIT制約とは別の関心事:
「未来の情報を意思決定に使う」のではなく、「既に確定した実現ReturnをEntry/Exit間で
正しく測定する」ための処理であり、Look-ahead Biasには当たらない)。これは
「新機能追加」ではなく、旧アーキテクチャで暗黙に存在した「単一の全期間Series」を
削除する以上、Entry/Exit価格の取得元も必然的に何らかのas_of基準を持つ必要があった
ための、D0034問題の修正に不可欠な変更として扱った。

**Future Eventの扱い(仕様変更)**: D0032/D0034時点の`build_provider_derived_adjusted_bars`
は、as_of時点でまだ取得可能でないはずのEventが渡されると`LookAheadBiasError`を
送出していた。しかしユーザー提示のTest A(as_of=2024-01-10、1/11の未来Splitが存在しても
例外にはならず980を返す)を踏まえ、**Raw Dataset自体にdecision_atより未来のCorporate
Action Eventが存在することは正常**という理解に立ち、例外を送出せず黙って調整対象から
除外する挙動へ既に変更済み(Phase3A.1追補、DECISIONS.md参照)。Phase3A.2ではこの挙動を
そのまま利用し、Engine配線側で追加のフィルタリングは行っていない(Dataset自体に未来情報が
存在することと、それをdecisionに使うことを区別する、という設計をEngineレベルでも維持)。

**Provenance**: `lib/schemas/experiment.PriceAdjustmentProvenance`
(`adjustment_method` / `as_of_policy` / `corporate_action_source` /
`raw_snapshot_ids`)を新設し、`Experiment.price_adjustment`(Optional、既定None)に
記録する。`adjustment_method`はバージョン識別子として扱う
(`PIT_AS_OF_ADJFACTOR_V1` = decision_atごとのPIT-safe調整、`NONE` = 無調整)。
既存の`ExperimentRegistry`は`price_adjustment`キーが無い過去のレコードも
問題なく読み込める(Optionalフィールドの既定値、後方互換テストで確認)。

**Pipeline統合**: `scripts/jquants_lab_pipeline.py`に`--price-adjustment {none,pit}`
(既定`pit`)を追加した。`pit`は`AsOfAdjustedPriceHistory`(V2 AdjFactor Eventから
生成したPIT-safe As-of Adjustment)を、`none`は`StaticPriceHistory`(無調整、
Phase3A.1以前と同じ)を使う。Corporate Action Announcementを取引Signalとして使う
機能(Case A)は、`announced_at`付きデータSourceが無いため引き続き未実装のまま
(Price Series連続化=Case Bとは独立)。

**Performance**: 正確性を優先し、`AsOfAdjustedPriceHistory`はdecision_atごとに
その銘柄のRaw bars/Eventsをas_ofで絞り込んで`build_provider_derived_adjusted_bars`を
再計算する(as_of単位のcacheや累積factorの差分更新は行わない)。銘柄ごとの事前index
(コンストラクタで`session_date`昇順にソート済みのリストを保持)により、将来
最適化を追加しやすい構造にはしているが、Phase3A.2では最適化自体を主目的としていない。

**Regression確認**: Corporate Actionが存在しないDatasetでは、`StaticPriceHistory`経由と
`AsOfAdjustedPriceHistory`(空Events)経由とでBacktestMetricsが完全一致し、かつ両者とも
Phase3A.1時点で確認済みの値(`13_tests/test_pit_as_of_adjustment.py`の
`test_G_no_corporate_action_dataset_matches_pre_phase3a2_metrics_exactly`)と一致することを
確認した。既存の`test_backtest_engine.py`等の呼び出し箇所は`price_history`引数を
`StaticPriceHistory(...)`でラップするよう機械的に更新したのみで、テストの意図・
アサーションは変更していない。

---

## Phase3A.2 追補(2026-08-16): 実SmokeTestで判明したProvider Code(5桁)の正規化

ユーザーがローカル環境で実際にJ-Quants API V2への最小Smoke Testに成功し、以下の
事実を確認した: 内部Code(普通株、例: "7203")をrequestすると、Provider側の
responseでは``"Code": "72030"``(5桁)として返る。その他のField(equity_bars/
equities_master)は現在の実装の想定と一致していた。

## D0036 — Provider Code(5桁)とResearch Lab内部Code(4桁)を明確に分離し、安全に
正規化する

**変更内容**: `lib/data_sources/ticker_codes.py`を新設し、
`normalize_provider_code_to_internal(provider_code)`を実装した。

- 5桁の数字文字列で末尾が"0"(普通株、実データで確認済みの唯一のパターン) ->
  先頭4桁を内部Codeとして返す。
- 4桁の数字文字列(Endpointによっては4桁のまま返る可能性への保守的なフォールバック) ->
  そのまま返す。
- 数字のみで構成されているが上記に当てはまらない場合(5桁だが末尾が"0"でない=
  優先株等の可能性、3桁・6桁等)は、実際のProvider Codeの可能性があるあいまいな
  ケースとして`TickerCodeNormalizationError`を送出する(無条件に末尾を削る実装は
  しない、というユーザー指示を反映)。
- 数字以外の文字を含む場合(fixture/testの合成ラベル、"TOPIX_SYNTH"等)は、実際の
  J-Quants Provider Code(数字のみ)ではありえないため、そのまま変更せず返す
  (合成データの識別子は正規化対象ではない)。

`RawOHLCVBar` / `CorporateAction` / `ListingRecord`に`provider_code: str | None`
フィールドを追加し、`code`(内部Code)とは別に、Providerが実際に返した生の値を
保持できるようにした(provider_codeとinternal_codeを混同しないというユーザー要求)。
`lib/data_sources/convert.py`の`equity_bars_payload_to_raw_bars` /
`detect_corporate_action_events_from_equity_bars` /
`equities_master_payload_to_listing_records`は、`row["Code"]`を正規化した上で
`code`(内部)と`provider_code`(生値)の両方をセットする。

**Raw Snapshotは変更しない**: `RawSnapshotStore`が保存する`RawFetchResult.payload`
(Raw Snapshot)は、Provider APIが返したJSONそのものであり、この正規化とは無関係
(Raw Snapshotには常にProviderの生の値"72030"がそのまま残る)。正規化は
`convert.py`がRaw PayloadをInternal Schema(`RawOHLCVBar`等)へ変換する段階でのみ
適用される。

**Master解析はエラーではなく警告でスキップ(非対称な扱い)**: `equity_bars_payload_to_raw_bars`
等(ユーザーが明示的に指定した少数の銘柄コードのみを対象とする)は、正規化に失敗すると
例外を送出しPipeline全体を止める(想定外のデータ不整合の可能性が高いため)。一方、
`equities_master_payload_to_listing_records`は全上場銘柄(ETF・優先株等、確認済み
パターンに一致しないProvider Codeを含みうる)を対象とするため、正規化に失敗した行は
例外にせず`logging.warning`でスキップする(Phase3Aは普通株のみを対象とするため、
無関係な銘柄種別でMaster全体の解析が止まることを避ける。黙って無視するのではなく、
ログで追跡可能にする)。

**テスト**: `13_tests/test_ticker_codes.py`(正規化関数の単体テスト、確認済みパターン・
あいまいなケースでの例外送出・合成ラベルのpass-through・Provider Code集合からの
index構築とcollision検知)、`13_tests/test_convert_phase3a.py`の
`test_provider_code_72030_and_internal_code_7203_join_correctly_in_backtest_and_universe`
(Provider Code "72030"由来のequity_bars/equities_masterが、内部Code "7203"を使う
`BacktestRunConfig.universe_codes`・`UniverseProvider`と正しくjoinし、価格系列を
実際に見つけられることを直接確認)を追加した。`--source local`の手動scratch検証
(equity_bars/equities_masterの"Code"を全て5桁化したデータ)でも、4桁のみのデータと
完全に同じBacktestMetricsが得られることを確認済み(正規化が透過的であることの
実行時確認)。

**この確認をもって、実データ取得(`LOCAL_DATA_FETCH_GUIDE.md`の手順)を継続してよい
状態とする。** equity_bars/equities_masterのField名自体は既存の想定(V2 Canonical
Specification)と一致していたため、Provider Code正規化以外の追加修正は不要。

---

## Phase3B前の修正(2026-08-16): 実データ初回E2E Backtestで判明したEnd-of-Sample Censoring

ユーザーがローカル環境で実J-Quantsデータによる初回End-to-End Backtest
(RUN_20260816T162453577518、2022-01-04〜2024-12-30、4銘柄)に成功した。Pipeline自体は
最後まで完走したが、`OUTSIDE_DATA_RANGE`(execution_failed_countに算入)の内訳を
確認したところ、その多くがBacktest期間終了間際のSignalによるものと判明した。

## D0037 — Right Censoring(`CENSORED_END_OF_SAMPLE`)をExecution Failureから分離する

**問題**: `BacktestEngine.run()`は、holding_period_days(60営業日)分のExit Dateが
Trading Calendarの範囲(`TradingCalendarResolutionError`)を解決できない場合、
`ExecutionOutcome.OUTSIDE_DATA_RANGE`として記録し、これを`EXECUTION_FAILURE_OUTCOMES`
(真の執行失敗)に分類していた。しかし、`decision_date`は常に`trading_calendar.
trading_dates`由来(`TradingCalendar.__post_init__`で`range_start`〜`range_end`内で
あることが保証済み)であり、`next_trading_session` / `nth_next_trading_session`が
この経路で`TradingCalendarResolutionError`を送出しうるのは「dより後の取引日が
`range_end`(実運用では`BacktestRunConfig.end_session`と一致)を超えて存在しない」
場合に限られる(`lib/market_calendar.py`の実装より、他の失敗モードは無い)。
すなわちこれは「Backtest期間終了によりExit Dateをまだ観測できていないだけ」という
Right Censoringであり、「執行を試みたが失敗した」という真のExecution Failureとは
性質が異なる。両者を同じ`execution_failed_count`へ合算すると、期間終端付近に
Signalが集中する戦略・短い評価期間ほど「執行失敗が多い」という誤った印象を生む。

**変更内容**:

1. `ExecutionOutcome.CENSORED_END_OF_SAMPLE`を新設し、`run()`内の該当箇所
   (`next_trading_session`/`nth_next_trading_session`の`TradingCalendarResolutionError`)
   はこれを記録するよう変更した。`OUTSIDE_DATA_RANGE`はEnum・
   `EXECUTION_FAILURE_OUTCOMES`には引き続き残す(過去に記録されたExperimentとの
   互換性のため)が、`run()`はもうこれを送出しない。
2. `CENSORING_OUTCOMES`(`CENSORED_END_OF_SAMPLE`のみ)を新設し、
   `POLICY_SKIP_OUTCOMES` / `EXECUTION_FAILURE_OUTCOMES`と並ぶ第3の分類とした。
3. `BacktestMetrics`に`censored_count`(Right Censoringされた件数)・
   `eligible_order_attempt_count`(`order_attempt_count - censored_count`、
   評価可能期間内で実際に成否を判定できた注文数)を新設した。
   `execution_failed_count`の分母を`order_attempt_count`から
   `eligible_order_attempt_count`へ変更し(= `eligible_order_attempt_count -
   executed_count`)、Censoringを含まない真の失敗率になるよう修正した。
   `order_execution_rate`も同様に分母を`eligible_order_attempt_count`へ変更した
   (`executed_count / eligible_order_attempt_count`、「評価可能だった注文の約定率」)。
   `order_attempt_count`・`signal_to_trade_rate`の定義・分母は変更していない
   (Policy Skip・Censoringどちらも「シグナルからトレードへの転換」という文脈では
   実際に起きた事実であり、隠す必要が無いため)。
4. `signal_count == policy_skipped_count + censored_count + execution_failed_count +
   executed_count`という会計恒等式が常に成り立つことを
   `13_tests/test_backtest_engine.py`の
   `test_signal_accounting_identity_across_policy_skip_censoring_and_execution_failure`
   で直接確認した(Policy Skip・Censoring・真のExecution Failureが同時に発生する
   1本のシナリオで4分類すべてが独立に集計されることを確認)。

**BacktestMetricsスキーマ変更に伴うアーカイブ**: 既存の`06_backtests/
experiment_registry.jsonl` / `provenance.jsonl`(合成データによるデモ)は新フィールド
無しでは読み込めなくなるため、`99_archive/06_backtests/*_pre_d0037_censoring_split.jsonl`
へ退避し、最新コードで再実行したデモへ差し替えた(D0017/D0022と同じ手順)。

**Before/After確認(合成fixtureデータ)**: 同じfixtureデータで修正前後を比較したところ、
`trade_count`(2件)・各tradeの`net_pretax_return`(`average_return=
0.03208160645601388`等)は完全に一致し、`execution_failed_count`のみ88→0、
新設の`censored_count`が0→88、`order_execution_rate`が0.0222→1.0(評価可能だった
2件は両方EXECUTEDだったため)へ変化した。これはSignal/Executionの判定ロジック自体を
一切変更せず、ExecutionOutcomeの分類方法のみを修正したことの直接的な証拠である。

**実データSnapshotでの確認について(既知の制約)**: このセッションはネットワーク
ポリシーにより実J-QuantsデータのRaw Snapshotへアクセスできない(ユーザーの
RUN_20260816T162453577518はユーザー自身のローカル環境で生成されたもので、
`01_data/raw/jquants/`はgitignore対象のためこのセッションには存在しない)。
そのため実データでのBefore/After比較は、ユーザー自身が同一コマンド(同一期間・
同一銘柄)をこの修正後のコードで再実行し、`trade_count`・トレードごとのReturnが
修正前と一致すること、`execution_outcomes`の内訳(特に`CENSORED_END_OF_SAMPLE`の
出現と`execution_failed_count`の減少)を確認する必要がある(完了報告参照)。

**Multiple Testingへの影響**: 2022-01-04〜2024-12-30・当該4銘柄・当該固定Strategyの
組み合わせは、このInfrastructure Validation Runで結果を観測済みのため、今後
Hidden Test(未見のOut-of-Sample期間)として扱わないことをRESEARCH_RULES.mdへ記録した
(「Infrastructure Validation Runと戦略性能Testを区別する」節)。

---

## Phase3C(2026-08-16): 固定4銘柄からPoint-in-Time Universeへ

Phase3Bの実J-Quants E2E Validation(RUN_20260816T164133244945)完了後、ユーザーより
Phase3Cの開始指示があった。目的は「固定4銘柄ではなく、日本株のPoint-in-Time Universeを
安全に扱えるようにすること」であり、特に`survivorship_bias_unresolved=True`
(D0028で自動検出のみ導入済みだったが、未解消のまま放置されていた)の解決を最優先とする。

## D0038 — Point-in-Time Universe: `PARTIAL` Resolutionの明示、普通株Universeの
明示的な定義、`BacktestEngine`のdecision_atごとのUniverse再解決

**問題**: それまでの`ListingBasedUniverseProvider`は、`survivorship_bias_unresolved`を
自動検出(全listingに`delisting_date`が無ければTrue)するところまでは実装済み
(D0028)だったが、(1)この場合でも`UniverseSnapshot.resolution`は`RESOLVED`のままで、
「Survivorship Biasが残ったままRESOLVEDと自称する」矛盾した状態だった。また
(2)ETF・REIT・優先株等(普通株以外)を明示的に除外する経路が無く、(3)
`BacktestEngine.run()`は`universe_codes`(呼び出し側が指定したCode一覧)をそのまま
使うのみで、`UniverseProvider`をdecision_atごとに問い合わせて銘柄の適格性を
判定する経路が無かった(=Universeの観点ではPIT-safeではなかった)。

**変更内容**:

1. `UniverseResolution`に`PARTIAL`(RESOLVEDとUNRESOLVEDの間)を新設した。
   `ListingBasedUniverseProvider.as_of()`は、`survivorship_bias_unresolved=True`の
   場合(自動検出 or 明示指定)は`resolution=PARTIAL`を返すよう修正した
   (以前は`RESOLVED`のままだった)。`note`には「delisting_dateが無いlistingのみのため、
   廃止銘柄を捕捉できていない可能性がある(Survivorship Bias未解消、Universe下限のみ判明)」
   という理由を明記する。`survivorship_bias_unresolved=False`の場合のみ`RESOLVED`。
2. `build_common_stock_universe()`を新設し、呼び出し側が明示的に渡す
   `common_stock_market_codes`(MarketCodeの許可リスト)に基づいて普通株Universeを
   構築するようにした。**このモジュール自身は実際のJ-Quants MarketCodeの値・意味を
   検証しておらず、値を推測で決め打ちしない**(許可リストが空、またはMarketCodeが
   不明な場合は安全側=除外側に倒す)。除外した銘柄とMarketCode別件数は
   `CommonStockFilterResult.excluded_market_codes`で必ず追跡できるようにした
   (監査可能性)。
3. `BacktestEngine.run()`に`universe_provider: UniverseProvider | None = None`を
   追加した(省略時は従来通り`config.universe_codes`をそのまま使い、完全後方互換)。
   指定した場合、`decision_date`ごとに`universe_provider.as_of(decision_at)`を
   再解決し(D0035の`PriceHistorySource.as_of()`と同じ設計思想:全期間分を
   一度だけ事前計算して使い回すと、Universeの観点でLook-ahead biasを生みうるため)、
   その時点のUniverseに含まれないCodeについては`signal_fn`自体を呼ばない
   (Signal評価対象から除外する)。decision_dateごとの重複解決を避けるため、
   実行1回あたりの`dict[date, frozenset[str]]`キャッシュのみ保持する
   (Provider自体は毎回問い合わせる)。
4. `scripts/jquants_lab_pipeline.py`は、実データSource(`jquants`/`local`)利用時に
   `/v2/equities/master`から構築した`universe_provider`を、**表示用のSnapshot取得**
   だけでなく`engine.run(..., universe_provider=universe_provider)`として実際の
   Backtest実行にも渡すよう修正した(修正前はSnapshotを取得・表示するのみで、
   Backtestの銘柄適格性判定には使われていなかった)。

**普通株Universeフィルタ(`build_common_stock_universe`)をPipelineへまだ接続していない
理由**: 実際のJ-Quants MarketCodeの値・意味(どの値がPrime/Standard/Growth=普通株で、
どの値がETF/REIT/優先株か)はこのセッションでは未検証。要件上「値を推測で決め打ちしない」
ため、確認できていない値を許可リストとして決め打ちしてPipelineへ組み込むことはしない。
関数自体はTest済み・利用可能な状態にしてあるので、ユーザーがローカル環境で実際の
MarketCode値を確認した後、その確定値を許可リストとして渡す形でPipelineへ接続する
(D0038、下記「未確認事項」参照)。

**未確認事項(推測で埋めていない項目、DECISIONS.mdとして明示)**:

- `/v2/equities/master`の`date`パラメータ(`fetch_equities_master(as_of=...)`)が、
  指定日時点の真のPoint-in-Time上場状況(当時存在したが現在は廃止済みの銘柄を含む)を
  返すのか、単に「現在の上場状況」を返すだけなのかは未検証。後者であれば、
  Masterから`delisting_date`を持つ`ListingRecord`は原理的に得られず、
  Survivorship Biasを構造的に解消できない(`survivorship_bias_unresolved=True`の
  ままになる)。
- Masterが上場廃止銘柄を(過去日付を指定した場合であっても)そもそも一切含まないか
  どうかも未検証。
- MarketCodeの実際の値・意味(どれが普通株の市場区分か)は未検証。
- 2022年4月のTSE市場再編前後で、単一時点のMasterスナップショットから過去の市場区分を
  復元することは構造的にできない(`lib/universe.py`のモジュールDocstring参照)。

**ローカル環境での確認方法(ユーザー向け、実行推奨)**: 上記の未確認事項のうち
「Masterの`date`パラメータが真のPIT Snapshotを返すか」は、少量のリクエストで
安全に確認できる。過去に上場廃止されたことが分かっている銘柄コードを1つ選び、

```
python scripts/fetch_jquants_local_snapshot.py \
    --master-pit-check <廃止前の日付> <廃止後の日付> --master-pit-check-code <銘柄コード>
```

のように前後の日付でMasterを取得し、廃止前の`as_of`ではその銘柄が含まれ、廃止後の
`as_of`では含まれなくなるかを確認する。含まれる場合は真のPIT Snapshotとみなせるが、
含まれない場合(=常に「現在の状態」しか返らない)は、Light Planでは
`/v2/equities/master`単体ではSurvivorship Biasを解消できないと結論できる
(その場合、`resolution=PARTIAL`が恒常的な状態になる。これは仕様上の制約であり、
コード側の不具合ではない)。**この確認は実際にD0039で実行され、確認済みとなった
(下記D0039参照)。**

**このPhaseでやらないこと**: 全市場規模でのUniverse実データ取得・普通株許可リストの
決め打ち・戦略パラメータの探索や最適化は行っていない(要件どおり、Infrastructure
Validationとしての固定20営業日Momentum/60営業日Hold Strategyのみを対象とする)。

---

## D0039 — Phase3Cを閉じる: Master date paramのPIT実データ確認、Universe Resolutionの
RESOLVED経路追加、Instrument Type/Market Scopeの分離、Rate Limit訂正、Bulk取得方針の明文化

**背景**: ユーザーがローカル環境で`scripts/fetch_jquants_local_snapshot.py
--master-pit-check 2023-12-19 2023-12-21 --master-pit-check-code 6502`を実行し、
6502(東芝)がas_of=2023-12-19では含まれ(4330件中)、as_of=2023-12-21では含まれない
(4331件中)ことを実データで確認した。これは`/v2/equities/master`の`date`パラメータが
真のPoint-in-Time上場状況を返すことの直接的な証拠であり、D0038で「未検証」としていた
最重要の未確認事項が解消された。あわせて、J-Quants Light Planの実際のレート制限が
60リクエスト/分であること(D0038時点で暫定採用していた「5リクエスト/分」相当の
安全マージンは古い前提だった)もユーザーから確認情報として提供された。

**変更内容**:

1. **Master date paramのPIT性: 未確認 → 確認済み**。`lib/universe.py`の
   モジュールDocstringおよびD0038の該当記述を「未検証」から「6502実データ確認済み」へ
   更新した。ただし、この確認結果が保証するのは「decision_atごとにその日付を指定して
   Masterへ再問い合わせした場合」のみである点に注意が必要(下記2参照)。単一の
   Masterスナップショット(例: 期間末日1回分)を全decision_atへ使い回す
   `ListingBasedUniverseProvider`の既存の使い方(`scripts/jquants_lab_pipeline.py`の
   現状の配線)は、この確認結果だけでは`RESOLVED`にならない
   (Survivorship Biasは依然として残る、`PARTIAL`のまま)。
2. **Universe ResolutionにRESOLVED経路を追加**: 新設した`PitCoverage`
   (`confirmed_from`/`confirmed_until`、実データで確認できた範囲を呼び出し側が明示的に
   渡す)と`PitMasterUniverseProvider`(`lib/universe.py`)により、decision_atごとに
   `master_fetcher`(通常は`adapter.fetch_equities_master(as_of=decision_date)`)を
   実際に再呼び出しし、その結果を`_is_tradable_on`でフィルタして`RESOLVED`を返す経路を
   新設した(D0035の`PriceHistorySource.as_of()`と同じ「全期間を一度だけ事前計算して
   使い回さない」設計)。`confirmed_coverage`の範囲外のas_ofについては、Master自体への
   問い合わせを行わず(不要なAPI呼び出しを避ける)、安全側の`PARTIAL`を返す。
   `master_fetcher`が空集合を返した場合は`DATA_UNAVAILABLE`とする。
   **`scripts/jquants_lab_pipeline.py`はまだ`PitMasterUniverseProvider`へ切り替えていない**
   (下記5「このDecisionでやらないこと」参照。切り替えるとdecision_atの数だけMasterへ
   実際に問い合わせることになり、これは全市場規模データ取得と同種の「大規模な実データ
   取得」に該当するため、Phase3Cの停止点を越える)。
3. **Instrument TypeとMarket Scopeの分離**: `ListingRecord`に`instrument_type`
   (商品区分、普通株/ETF/REIT/優先株等)を新設し、`market`(投資対象の市場Scope、
   Prime/Standard/Growth等)とは別概念として扱うようにした。`build_common_stock_universe`
   のフィルタ基準を`listing.market`から`listing.instrument_type`へ変更し
   (`CommonStockFilterResult.excluded_market_codes`は`excluded_instrument_types`へ改名)、
   `common_stock_market_codes`パラメータは`common_stock_instrument_types`へ改名した。
   `equities_master_payload_to_listing_records`(`lib/data_sources/convert.py`)は
   `row.get("ProdCat") or row.get("ProdCatName")`から`instrument_type`を取る
   (Field名はユーザー提供情報に基づく想定であり、正確な値の列挙・Field名の最終確認は
   ローカル環境での実データ確認が必要。MarketCodeの実際の値と同様、依然として
   `build_common_stock_universe`の実データPipelineへの接続は保留する。下記5参照)。
4. **Rate Limitの訂正**: `lib/data_sources/jquants.py`の`_RATE_LIMIT_INTERVAL_SEC`を
   「5リクエスト/分」想定の`12.5`秒から、確認済みの「60リクエスト/分」に基づく`1.05`秒へ
   変更した。**この変更は`Japanese_Equity_Lab/lib/data_sources/jquants.py`
   (Research Lab独自のV2 Client)にのみ適用する。ルート`CLAUDE.md`が言及する
   「J-Quants: 5リクエスト/分」は既存Screening Toolの`core/providers/jquants.py`
   (別実装、V1)についての記述であり、これは別システムのため変更していない**
   (既存Screening Toolを変更しない方針を厳守)。
5. **全市場日次株価取得の方針(ポリシーとして明文化、実装はしない)**: 数千銘柄規模の
   `equity_bars`取得は、銘柄ごとに`/v2/equities/bars/daily`を逐次呼び出す方式を
   Defaultにせず、Light Plan以上で利用可能なFile Download/Bulk取得エンドポイントを
   優先する方針をRESEARCH_RULES.mdへ記録した。**ただし、実際のBulk/File Download
   エンドポイントの仕様(URL・パラメータ・レスポンス形式)はこのセッションでは
   未確認であり、推測でのクライアント実装は行っていない**(値を推測で決め打ちしない
   方針)。Bulk取得したデータであっても、Raw Snapshotの不変性・hash・provenanceという
   既存原則(`lib.snapshot.RawSnapshotStore`)は変更せずそのまま適用し、PIT Universeは
   引き続きdecision_atごとに解決してBacktestへ投入する構造(`UniverseProvider.as_of()`)
   を維持する方針を明記した。実際のBulk Endpoint接続はPhase3Dの設計時に扱う。

**このDecisionでやらないこと(Phase3Cの停止点を維持)**:

- `scripts/jquants_lab_pipeline.py`を`PitMasterUniverseProvider`へ切り替えることは
  していない(decision_atの数だけMasterへ実際に再問い合わせすることになり、これは
  「大規模な実データ取得」の一種であるため、Phase3Cの停止点を越える)。
- `build_common_stock_universe`(instrument_type基準)を実データPipelineへ接続することは
  していない(実際のinstrument_type値がこのセッションでは未確認のため)。
- 全市場規模のBulk/File Download Endpointの実装はしていない(仕様未確認、Phase3Dで扱う)。
- 戦略パラメータの探索・最適化は行っていない。既存Screening Tool(`core/` `app.py`
  `tests/`)は無変更。

**回帰確認**: `pytest`(Lab 180件、既存Screening Tool 37件)・`ruff check`・
`ruff format --check`・`mypy`(52ファイル)いずれもclean。`git diff --stat`で
`core/` `app.py` `tests/`への変更が無いことを確認済み。

---

## Phase3D(2026-08-16): Multi-Source Data Foundation

Phase3C完了後、ユーザーより「J-Quantsだけに依存しない、日本株投資研究所の情報基盤を
作ること」を目的にPhase3Dの開始指示があった。最優先は実データの大量収集ではなく、
Data Lake → Source Catalog → Normalization → Point-in-Time/Provenance →
Relevant Retrieval → Evidence Packet → 将来のAgent/Hypothesis/Backtestという
共通基盤を作り、将来Sourceが増えても研究所本体を作り直さずに済む構造にすること。

## D0040 — Multi-Source Data Foundationの共通Schema/Architectureを新設する
(J-Quants以外のSourceへは接続しない)

**背景**: これまでの実装はJ-Quants(株価・Master)専用だった。将来EDINET/TDnet/
Company IR/日本マクロ統計/Global Market Data/News/Consensus/Idea Source等を
追加接続する際、Source固有の実装が研究所本体(BacktestEngine/Universe等)へ
直接染み出すと、Source追加のたびに本体を作り直すことになる。また、情報源の
性質(FACT/CLAIM/OPINION等)を区別せず「Evidence」として一律に扱うと、
Confirmation Bias(仮説を支持する情報だけを集めてしまう)を構造的に防げない。

**変更内容(新設モジュール、`Japanese_Equity_Lab/lib/`配下)**:

1. **`lib/sources/catalog.py`**: `DataCapability`(MARKET_PRICE/FUNDAMENTAL/
   DISCLOSURE/POSITIONING/EXPECTATIONS/MACRO/GLOBAL_MARKET/NEWS/IDEA)、
   `SourceAuthorityClass`(PRIMARY_OFFICIAL/COMPANY_PRIMARY/VERIFIED_SECONDARY/
   SECONDARY/SOCIAL/USER_SUPPLIED)、`SourceMetadata`(source_id/source_type/
   provider_name/source_authority_class/primary_or_secondary/retrieved_at/
   published_at/available_at/effective_at/source_url/license_or_usage_note/
   content_hash/provenance_id)、`DatasetDescriptor`(Coverage・更新頻度・PIT可否・
   `ImplementationStatus`等)、`SourceCatalog.find()`(capability/code/country/
   sectorで検索)。**`SourceAuthorityClass`が高いからといって内容の解釈まで
   正しいとは限らない**ことをDocstringで明示する(「会社が発表した数字」と
   「経営陣の将来見通し」は別、後述Evidence Type参照)。
2. **`lib/sources/providers.py`**: Capability-based Design。1つの巨大Interfaceへ
   詰め込まず、`MarketDataProvider`/`FundamentalDataProvider`/`DisclosureProvider`
   (EDINET/TDnet/Company IRを1つのProtocolでまとめる、文書という共通の形のため)/
   `MacroDataProvider`/`GlobalMarketDataProvider`/`NewsProvider`/
   `ConsensusProvider`/`IdeaSourceProvider`の8Protocolへ分割し、各Providerは
   `ProviderCapabilities`で自己申告する。**既存`lib.data_sources.jquants.
   JQuantsAdapter`は一切変更していない**が、`MarketDataProvider`と同じ
   メソッド名・シグネチャで設計したため、`isinstance(adapter, MarketDataProvider)`
   が構造的に成立する(`13_tests/test_source_providers.py`で確認)。
3. **`lib/sources/entity_registry.py`**: Canonical Entity Registry。J-Quants Code・
   EDINET Code・法人番号・社名/旧社名を直接joinせず、`issuer_id`を介して対応付ける。
   `EntityIdentifierMapping`(issuer_id/security_id/provider_identifiers/aliases/
   canonical_name/valid_from/valid_until/mapping_provenance/mapping_confidence)、
   `EntityRegistry.resolve(provider_name, provider_identifier, as_of)`はPIT対応
   (社名変更・コード変更等で有効期間が異なる複数Mappingを登録でき、有効期間外は
   `None`、重複一致は`ValueError`とし、黙ってどちらかを選ばない)。
4. **`lib/evidence/model.py`**: `EvidenceType`(FACT/CLAIM/INTERPRETATION/
   OPINION/IDEA。`Hypothesis`は別schemaのためEvidence Typeに含めない)、
   `DataLayer`(RAW/NORMALIZED/DERIVED)、`EvidenceRelation`(SUPPORTS/
   CONTRADICTS/ALTERNATIVE_EXPLANATION/NEUTRAL/UNKNOWN、Hypothesisが存在する
   場合のみ付与するDerived Relationであり、`EvidenceRecord`自体には保持しない)、
   `AvailabilityBasis`(EXACT/OBSERVED/INFERRED/UNKNOWN。UNKNOWNの場合、
   `available_at`をpublished_at等から推測補完しない)、`SourceVersion`/
   `RevisionHistory`(source_record_id/source_version_id/supersedes_version_id/
   is_correction/event_at/published_at/first_seen_at/available_at/retrieved_at/
   source_version_at。`RevisionHistory.as_of(decision_at)`は将来のRevisionを
   過去Decisionへ流用しない。既定で`availability_basis=UNKNOWN`のVersionを
   除外する安全側デフォルト、`include_unknown_availability=True`で明示的opt-in)、
   `AiDerivedProvenance`(model_provider/model_name/model_version/prompt_version/
   prompt_hash/input_evidence_ids/retrieval_plan_hash/generated_at。
   `EvidenceRecord.ai_derived_provenance`が設定されている場合、`layer`は
   `DERIVED`である必要があると`__post_init__`で強制し、AI生成DataがRaw/
   Normalizedを名乗ることを禁止する)、`EvidenceRecord.is_usable_at()`
   (`source.available_at`基準のPITフィルタ、`retrieved_at`の新しさに影響されない)。
5. **`lib/evidence/news.py`**: `NewsScope`(JAPAN/GLOBAL)、共通`NewsEvent`
   Schema(published_at/scope/country/event_type/entities/affected_sectors/
   affected_codes/source/headline/summary/confidence/provenance)。Dedup
   Semanticsとして`EXACT_DUPLICATE`/`SYNDICATED_COPY`/`SAME_EVENT_CLUSTER`/
   `DISTINCT`を区別する簡易ヒューリスティック(`classify_news_relation`)を実装し、
   `cluster_news()`は`EXACT_DUPLICATE`であっても記事情報そのものを削除せず
   クラスタとして全メンバーを保持する(Contradictory reportingを保持する)。
   Global Event → Economic Transmission → Japanese Sector → Japanese Company
   という伝播関係の推論(例: 「US Data Center Capex増 → 電力需要増 → 変圧器需要増
   → 銅需要増 → 日本の電気機器メーカー」)はPhase3Dでは実装しない
   (`NewsEvent.affected_sectors`/`affected_codes`は将来Agent/人手が設定する
   プレースホルダとしてのみ持つ)。
6. **`lib/evidence/retrieval.py`**: `ResearchQuestion`/`RetrievalDecision`/
   `RetrievalPlan`/`plan_retrieval()`/`retrieve_evidence()`。「Dataが多いほど
   全部AIに渡す」設計を禁止し、`plan_retrieval()`は`DataCapability`全種について
   含める/除外する理由を必ず記録する(空文字列の理由を許容しない、監査可能性)。
   LLMによるRetrieval Selection(「関連しそうなCapabilityをAIが選ぶ」)は
   Phase3Dでは実装しない(呼び出し側が明示的に指定した`requested_capabilities`
   に基づいて機械的に判定するのみ)。
7. **`lib/evidence/packet.py`**: `EvidencePacket`(research_question/as_of/
   included_evidence_ids/excluded_candidate_sources/retrieval_reason/
   missing_expected_sources/positive_evidence/negative_evidence/
   alternative_explanation_evidence/contradictory_evidence/unknowns/
   provenance_id)。**Conclusion/Verdict/Supportedに相当するFieldを意図的に
   持たない**(Evidence不足を自動でPositive/Negativeへ昇格させる経路が
   Schema上そもそも存在しないことを`13_tests/test_evidence_packet.py::
   test_evidence_packet_has_no_overall_verdict_field`で直接確認する)。
   `build_evidence_packet()`は呼び出し側から明示的に与えられた
   `relations: Mapping[evidence_id, EvidenceRelation]`をそのままカテゴリへ
   振り分けるだけで、件数による判定・上書きを一切行わない(情報件数の多数決禁止、
   下記Anti-Confirmation Test参照)。`conflicting_evidence_ids`を指定した
   Evidenceは`relations`での分類に関わらず`contradictory_evidence`へ入り、
   Conflicting Sourcesの自動統合(どちらか一方を機械的に選ぶこと)を避ける。
8. **`lib/evidence/decision_log.py`**: `DecisionEvidenceLog`(log_id/decision_at/
   evidence_packet_id/used_evidence_ids/not_used_or_unavailable_evidence_ids/
   main_drivers/contradictions/unknowns/predicted_outcome/actual_outcome/
   provenance_id)。**BUY/SELL Agentは一切実装しない**。
   `predicted_outcome`/`actual_outcome`は将来の検証用に空のまま保存できる
   Fieldとして用意するのみ。
9. **`lib.schemas.experiment.Experiment.used_data_capabilities`**
   (`tuple[str, ...]`、既定`()`、後方互換)を新設し、将来のAblation比較
   (例: Fundamental+Momentum vs +News vs +Macro)のため、どの`DataCapability`を
   使用したExperimentかを追跡可能にした。Ablation Engine自体はPhase3Dでは
   実装しない。既存`06_backtests/experiment_registry.jsonl`の過去Experimentは
   `used_data_capabilities=()`(「未記録」、「何も使っていない」という意味では
   ない)としてそのまま読み込める(`_experiment_from_dict`で`tuple(d.get(...)
   or ())`のように安全にdefaultへfallbackする、D0037/D0038と同じ後方互換手法)。
10. **Provenance/Lineageは新機構を作らず既存`lib.registry.provenance.
    ProvenanceStore`を再利用する**。Raw Snapshot → Normalized Evidence →
    Derived Evidence → EvidencePacket → Decision Evidence Logという新しい
    Node種別の連鎖も、既存の`trace_to_origin()`でそのまま遡れることを
    `13_tests/test_evidence_lineage.py`で確認した。

**Current Official Facts Cleanup**: J-Quants V2 `/v2/equities/master`の
Field名について、公式仕様上、市場Scopeは`Mkt`/`MktNm`、商品区分は`ProdCat`で
あることをユーザーが確認した。D0038/D0039で「ProdCat相当・Field名未確定」と
していた記述を訂正し、`lib/data_sources/convert.py`の
`equities_master_payload_to_listing_records()`を`MarketCode`/`MarketCodeName`
から`Mkt`/`MktNm`へ、`ProdCat`(単独、`ProdCatName`という架空のFallbackを削除)へ
変更した。既存Fixture(`13_tests/fixtures/equities_master_v2.json`)・テスト
(`13_tests/test_convert_phase3a.py`)の`"MarketCode"`キーも`"Mkt"`へ機械的に
置換した(値そのものは変更していない)。**ただし各Fieldが取りうる値の列挙
(どの値がPrime/Standard/Growthか、どの値が普通株か)は依然として未検証であり、
値そのものを推測で決め打ちしない**(`build_common_stock_universe`の許可リストは
引き続き呼び出し側が確認した値を渡す設計を維持、実データPipelineへの接続も
引き続き保留する)。

**Anti-Confirmation Test(`13_tests/test_evidence_packet.py`)**: 以下を直接確認した。

- Positive Evidenceしか無いFixtureでも、`missing_expected_sources`で
  「反証探索を行っていないこと」自体を明示的に表現できる(隠さない)。
- Social Opinion(SOCIAL Authority)が10件`SUPPORTS`でも、Primary Official
  Fact(PRIMARY_OFFICIAL Authority)1件の`CONTRADICTS`は消えない・上書きされない
  (件数による上書きロジックがこのモジュールのどこにも存在しないことの直接証拠)。
- `EvidencePacket`に`verdict`/`conclusion`/`supported`等に相当するFieldが
  一切存在しないことを`dataclasses.fields()`で構造的に確認した。
- Conflicting Sources(2件のFACTが矛盾する数値を報告)は、どちらか一方へ
  自動的に統合されず、両方が`contradictory_evidence`へ保持される。
- Evidence皆無(`evidence_pool=[]`)の場合でも、`positive_evidence`等へ
  自動的に何かが昇格することはない(Fieldがそもそも存在しないことと合わせて、
  構造的に不可能であることを確認)。

**Phase3Dで実装していないもの(スコープ境界、Phase5/Phase6へ送る)**: LLMによる
Retrieval Selection、Positive/Negative自動分類、News Relevance AI、
Hypothesis生成、Skeptic Agent、Ablation Engine、BUY/SELL判断、実際のBOJ/e-Stat等
Skeleton Adapter(公式仕様をこのセッションでは確認できないため、推測実装をしない
方針上、意図的に見送った)、実際のBulk/File Download Endpoint接続(仕様未確認)、
外部API Key取得・有料契約・大量Download・Web Scraping・News Crawling・TDnet
Add-on契約・Consensus契約は一切行っていない。

**回帰確認**: `pytest`(Lab 233件 = 従来180件+新規53件、既存Screening Tool
37件)・`ruff check`・`ruff format --check`・`mypy`(62ファイル)いずれもclean。
`git diff --stat`で`core/` `app.py` `tests/`への変更が無いことを確認済み。
戦略パラメータの探索・最適化は行っていない。

---

## D0041 — Phase4開始前のDocumentation/Planning Cleanup(Phase3Dは引き続きCOMPLETE)

**Phase3Dのstatusは変更しない。** 本Decisionは、Phase4着手前にユーザーから指摘された
2点の設計上の誤解・誤情報を、実装ではなくドキュメント上で正すためのCleanupである
(Phase3Dの再オープンではない)。

**変更内容**:

1. **`SourceAuthorityClass`は信頼度の単純な順位・点数ではなく、Sourceの性質を表す
   カテゴリであることを明文化した。** `PRIMARY_OFFICIAL=100点、SOCIAL=10点`の
   ような単純なスコアリングや、Authority Classに基づく多数決・重み付け投票に
   将来使ってはならないことを、`lib/sources/catalog.py`の`SourceAuthorityClass`
   Docstring、`EVIDENCE_MODEL.md`、`RESEARCH_RULES.md`(「0.5 情報収集の上位
   原則」)、`README.md`へ明記した。企業IR(`COMPANY_PRIMARY`)の例
   (「営業利益予想100億円」という発表事実=FACTは強いSourceだが、「今後も需要は
   堅調」という経営陣の見通し=CLAIMの真偽までは自動的に高信頼としない)を
   全箇所で共通の説明として使う。**Source Authority(出所の位置づけ)と
   Evidence Content(内容そのものの信頼性)は分離して扱う**ことを明示した。
   既存Schema(`SourceAuthorityClass`のEnum値自体)は変更していない
   (Docstring/ドキュメントの追記のみ)。
2. **Phase4の最初の実データ接続順を訂正した。** 完了報告で「TDnet」を最初と
   述べていたが、正しくは**J-Quants V2 Fundamentals/Financial Summaryから
   開始する**。理由: (a) J-Quants V2認証は既にPhase3Bで実データ動作確認済みであり、
   新規Provider認証という未知数を増やさずにFoundation自体を検証できる、
   (b) Raw Snapshot/PIT/Provenance/Entity Mappingとの統合を最も小さい追加
   リスクで検証できる、(c) Phase3D Foundationを本物の企業財務データで最初に
   実戦テストできる、(d) 「Foundation自体の問題」と「TDnet/EDINET等、新規Source
   固有の接続問題」を切り分けやすい。`DATA_SOURCE_ARCHITECTURE.md`へ
   「Phase4 Roadmap」節を新設し、Phase4A(J-Quants Fundamentals)→
   4B(TDnet+EDINET+Company IR)→4C(Positioning/需給)→4D(Japan Macro)→
   4E(Japan News/Global Market/Global News/Consensus)の順を明記した
   (Idea SourcesはCrawlingを伴うため引き続きPhase6)。
3. **Phase4Aで最優先する原則を明記した。** Phase4Aは「好決算銘柄を探す」ことを
   目的にしない。最優先は`J-Quants Financial Raw -> Normalized Fundamental
   Record -> Canonical Entity -> PIT -> Revision History -> Catalog ->
   Evidence -> Provenance`という経路が実データで正しく通ることであり、
   **最重要Validation項目は「後日修正された会社予想・財務データを、修正前の
   DecisionへLeakさせないこと」**(`RevisionHistory.as_of()`の実データ確認)。
   Phase4Aでは戦略探索・パラメータ最適化・BUY/SELL判断は一切行わない
   (`DATA_SOURCE_ARCHITECTURE.md`「Phase4 Roadmap」節参照)。

**Phase4Aの実装自体には、本Decisionの時点ではまだ着手していない。**

**回帰確認**: `pytest`(Lab 233件、既存Screening Tool 37件)・`ruff check`・
`ruff format --check`・`mypy`いずれもclean。`git diff --stat`で`core/` `app.py`
`tests/`への変更が無いことを確認済み。既存Schema(Enum値・Field構成)は無変更、
Docstring/ドキュメントの追記のみ。

---

## D0042 — Phase4開始前のArchitecture Cleanup(Phase3Dは引き続きCOMPLETE)

**Phase3Dのstatusは変更しない。** 目的はPhase1〜3Dを作り直すことではなく、
Phase4以降でFundamental/Disclosure/News等の実データを接続した際に、後から
高コストな設計変更が発生するのを防ぐこと。既存Schemaの破壊的変更は行っていない
(全て既定値付きのOptional Field追加、または新規クラス追加)。

**変更内容**:

1. **Source AuthorityとDelivery Providerを分離した。** `SourceMetadata`へ
   `originating_source`(情報の原典、例: `"EDINET"`)・`delivery_provider`
   (それをResearch Labへ届けたProvider、例: `"JQUANTS"`)を追加(両方Optional、
   既定`None`、既存構築箇所は無変更で動作する)。EDINET由来の情報をJ-Quants
   経由で取得した場合と直接EDINET APIから取得した場合を区別でき、Provider障害・
   遅延・変換による差異の追跡やProvenanceの正確な保持に使う。
2. **Backtest/Experimentの完全Offline原則を明文化し、`FrozenPitUniverseProvider`
   (`lib/universe.py`)を新設した。** Historical Backtestの実行中にdecision_at
   ごとに外部APIへ問い合わせる構造を本番Defaultにしない
   (`External Provider -> Acquisition -> Immutable Raw Snapshot ->
   Normalized PIT Dataset -> Frozen Dataset -> Backtest(Network無し)`)。
   `PitMasterUniverseProvider`(D0039、`master_fetcher`をdecision_atごとに
   呼び出す)は取得・診断用途として引き続き有効だが、実験本番では
   `FrozenPitUniverseProvider`(事前取得済みSnapshotのみから解決、Callable引数を
   一切持たず構造的に外部呼び出し不可能)を将来Defaultにする方針とした。
   **`scripts/jquants_lab_pipeline.py`は元々decision_atごとの外部呼び出しを
   行っていない**(D0039で`PitMasterUniverseProvider`をまだ実データPipelineへ
   接続していなかったため)ことを確認し、この原則が現状のPipelineで既に
   暗黙に守られていることをRESEARCH_RULES.mdへ明記した。
3. **market_public_atとprovider_available_atを概念上分離し、2種類のPIT研究
   (Market Information Study / Reproducible System Simulation)を区別した。**
   既存の`published_at`(market_public_at相当)/`available_at`
   (provider_available_at相当)/`retrieved_at`のField自体は増やさず、
   Semanticsを`SourceMetadata`のDocstringへ明文化した。どちらの基準を
   使用したExperimentかを追跡できるよう、`lib.evidence.model.
   AvailabilitySemantics`(MARKET_PUBLIC_AT/PROVIDER_AVAILABLE_AT)Enumと
   `Experiment.availability_semantics`(`str | None`、既定`None`)を新設した。
   このLabのPIT判定(`EvidenceRecord.is_usable_at()`等)は既定でB系統
   (`available_at`基準)であることを明記した。
4. **Revision/Correction ContractへFundamental向けの`revision_reason`を
   追加した。** `SourceVersion`に`revision_reason: str | None = None`
   (訂正理由、任意)を追加し、既存のRevision非Leak保証
   (`RevisionHistory.as_of()`)をPhase4Aの財務データでも同じ仕組みで使う
   前提を明確にした。
5. **Phase4A Fundamental Schema Contract(設計指針のみ、未実装)を
   `DATA_SOURCE_ARCHITECTURE.md`へ追記した。** Fundamental Dataを
   `code/date/sales/profit`のような単純なWide Tableへ早期に潰さず、
   actual/company_forecast/next_year_forecast、四半期区分(1Q/2Q/3Q/FY)、
   累計vs単独、連結/非連結、fiscal_period/fiscal_year、開示日時・番号、
   document_type、accounting_standard(JGAAP/IFRS/USGAAP)、Revision、
   currency/unitを区別可能であることを設計指針として明記した。
   **NULLを0へ変換しない契約を型で表現する下地**として、
   `lib.evidence.model.ValueAvailability`(NOT_YET_FETCHED/NOT_APPLICABLE)を
   予約Sentinelとして新設した(実際のFundamental Record Schema確定実装は
   Phase4Aで行う、ここでは契約のみ予約)。
6. **Storage Architecture(将来要件)を`DATA_SOURCE_ARCHITECTURE.md`へ
   予約した。** Raw(compressed JSON/CSV、既存`RawSnapshotStore`維持)→
   Normalized(Parquet)→Analytical Query(DuckDB)→Catalog/Provenance
   (SQLite/DuckDB)→Long-form Document/News(File/Object Storage +
   Metadata DB)という方向性のみ記録。現時点でのStorage Migrationは
   不要(実装していない)。Raw Provider PayloadをParquet変換後に削除しない、
   Derived/NormalizedはRawから再生成可能にする、という原則を明記した。
7. **News Licensing/Storage Policy(将来要件)を`DATA_SOURCE_ARCHITECTURE.md`へ
   予約した。** `FULL_CONTENT_ALLOWED`/`METADATA_ONLY`/`REFERENCE_ONLY`/
   `DERIVED_SUMMARY_ALLOWED`/`UNKNOWN_RESTRICTIONS`という将来のPolicy分類を
   記録(UNKNOWNの場合は安全側=保存範囲制限側に倒す)。Phase4Eで実装、
   Phase4Aでは実装しない。
8. **Hidden Test隔離(Phase5必須要件)をRESEARCH_RULES.mdへ追記した。**
   Locked Hidden TestをHypothesis Agent/Knowledge Agent/Retrieval Agent/
   Strategy Generatorから原則アクセス不能にする、Dataset Access Layer
   (RESEARCH → VALIDATION → LOCKED_TEST → FUTURE/PAPER_TRADE)による隔離が
   必要であることをPhase5のRoadmapとして明記した(Phase3D/Phase4Aでは未実装)。
9. **SourceAuthorityClassの意味の明文化(D0041で着手済み)を維持・補強した。**
   `13_tests/test_source_catalog.py`へ、`SourceAuthorityClass`が
   `IntEnum`ではないこと、モジュール内に`score`/`weight`/`rank`を含む
   スコアリング関数・定数が存在しないことを構造的に確認するテストを追加した。
10. **Anti-Confirmation原則(D0040)は維持した。** DEFAULT PROCESS =
    ADVERSARIAL、CONCLUSION = NEUTRAL UNTIL SUPPORTED。Evidenceそのものへ
    Positive/Negativeを固定せず、Hypothesisに対するRelation
    (SUPPORTS/CONTRADICTS/ALTERNATIVE_EXPLANATION/NEUTRAL/UNKNOWN)としてのみ
    扱う。`INSUFFICIENT_EVIDENCE`/`UNKNOWN`を正式な結果として維持する。変更なし。

**このDecisionでやらないこと**: Phase4A実装・Real Fundamental Data取得・
Strategy探索・Parameter Optimization・BUY/SELL判断・AI Agent実装・News取得・
全市場Bulk Downloadには着手していない。既存Screening Tool(`core/` `app.py`
`tests/`)は無変更。

**回帰確認**: `pytest`(Lab 246件 = 従来233件+新規13件、既存Screening Tool
37件)・`ruff check`・`ruff format --check`・`mypy`(62ファイル)いずれもclean。
`git diff --stat`で`core/` `app.py` `tests/`への変更が無いことを確認済み。

---

## D0043 — Phase4A: J-Quants Fundamentals / Financial Summary 統合(Field名未検証、CODE_COMPLETE_AWAITING_LOCAL_VALIDATION)

**目的**: 「好決算銘柄を探す」ことではなく、J-Quants Financial Raw ->
Immutable Raw Snapshot -> Normalized Fundamental Record -> Canonical Entity
-> Point-in-Time -> Revision/Correction History -> Data Catalog -> Evidence
-> Provenance -> Frozen Offline Dataset という経路が実データでも通ることの
検証(Infrastructure/Integration Validation)。Strategy探索・Parameter
Optimization・Factor探索・BUY/SELL判断・Rankingはこのフェーズでは行っていない。

### A. 公式仕様確認の試行結果(重要): 接続不可

本セッションは`/v2/fins/summary`の公式仕様(`jpx.gitbook.io`等)へ**一切疎通できなかった**。
証拠:

- `curl -s -m 10 -o /dev/null -w "%{http_code}\n" https://jpx.gitbook.io/j-quants-en`
  および`https://jpx-jquants.com`・`https://www.google.com` → いずれも
  `curl: (56) Recv failure`相当のconnection failed、HTTPステータス`000`。
- `WebFetch`で`https://jpx.gitbook.io/j-quants-en/api-reference/statements-1`を
  取得試行 → `{"error_type":"EGRESS_BLOCKED","domain":"jpx.gitbook.io",
  "message":"Access to jpx.gitbook.io is blocked by the network egress proxy."}`
- `curl -sS -m 10 "$HTTPS_PROXY/__agentproxy/status"` → `recentRelayFailures`に
  `jpx.gitbook.io`/`jpx-jquants.com`/`www.google.com`いずれも
  `"kind":"connect_rejected","detail":"gateway answered 403 to CONNECT
  (policy denial or upstream failure)"`が記録されている。

**これはPolicyレベルの遮断であり、一時的な障害ではない**(Phase3A以降、毎Phaseで
確認されてきたパターンと一致)。したがって`/v2/fins/summary`のField名
(`DiscNo`/`DocType`/`DiscDate`/`DiscTime`/`CurPerType`/`Sales`/`OP`/`NP`/
`FSales`/`FOP`/`FNP`/`NxFSales`/`NxFOP`/`NxFNP`/`NCSales`/`NCOP`/
`OrdinaryProfit`等)・Pagination仕様・Rate Limit・Null/空文字の意味・
Document Type一覧・会計基準の識別方法は、**このセッションでは未検証のまま**、
ユーザーがセッション内で提示した情報のみに基づく作業仮説として実装した
(既存`RESPONSE_SCHEMA_VERSION`/`_get_all_pages`ページネーションパターンを
そのまま踏襲し、新規のPagination仕様は発明していない)。

**ローカル環境での実データ検証が必須**(下記N参照)。ローカルで確認した実際の
Field名・DocType一覧・Null意味論が、以下の仮定と異なる場合はコードを直接
修正せず、本Decisionへ追記すること。

### B. 実装Architecture

新規`lib/fundamentals/`パッケージ(既存`core/` `app.py` `tests/`は無変更):

- `model.py`: `DisclosureEnvelope`(開示1件の記述的Envelope)・
  `FundamentalMetric`(指標1件、Long-form/Metric-based Schema)・
  `PeriodType`/`PeriodBasis`/`ConsolidationScope`/`ActualOrForecast`/
  `FiscalYearTarget` Enum。`NORMALIZER_VERSION`定数(Provider Schema Evolution
  追跡用)。
- `normalize.py`: Raw Payload(`list[dict]`) -> `(list[DisclosureEnvelope],
  list[FundamentalMetric])`。`_METRIC_FIELD_MAP`(metric_type ->
  Raw Field名・Actual/Forecast・当期/翌期・連結/非連結)、`_DOC_TYPE_TO_
  ACCOUNTING_STANDARD`(DocType文字列からの明示的Mapping、未知はfail closed)、
  `resolve_value_availability()`、`_build_market_public_at()`、
  `_provider_available_at_and_basis()`、`build_revision_histories()`。
- `view.py`: `fundamentals_as_of(revision_histories, decision_at,
  availability_semantics=...)` — 外部呼び出しを一切持たない純粋関数
  (`FrozenPitUniverseProvider`と同じOffline-by-construction設計)。
- `evidence.py`: `disclosure_metric_to_evidence()` — FACTのみ生成、
  解釈語なし、`EvidenceRelation`なし。
- `catalog.py`: `build_financial_summary_dataset_descriptor()` —
  `implementation_status=FIXTURE_ONLY`でCatalog登録。
- `lib/data_sources/jquants.py`/`fixture.py`/`local_snapshot.py`に
  `fetch_financial_statements()`を追加(既存`fetch_equity_bars`等と同じ
  `RawFetchResult`パターン)。`fetch_dividends()`はScope外のため未実装
  (`FundamentalDataProvider` Protocolを完全には満たさない、意図的)。

### C. Fundamental Schema

Wide Tableへ早期に潰さず、Disclosure単位(`DisclosureEnvelope`)+
Metric単位(`FundamentalMetric`、Long-form)に分離した。1つのDisclosure行から
最大12個の`FundamentalMetric`(sales/operating_profit/net_profit ×
actual/current_forecast/next_forecast、および非連結2種、経常利益1種)を生成する。
`series_id = internal_code|metric_type|fiscal_year_target|period_type|
consolidation_scope|accounting_standard`でRevision系列を識別する。

### D. ValueAvailability(Stored Value State)の最終設計

D0042での2値予約(`NOT_YET_FETCHED`/`NOT_APPLICABLE`)を、Additional Safety
Correctionsに基づき4値へ再設計した: `PRESENT` / `NOT_APPLICABLE` /
`MISSING_OR_UNSPECIFIED` / `UNKNOWN`。**`NOT_YET_AVAILABLE`は意図的に含めない**
— これはMetric Valueそのものの属性ではなく、As-of Queryの結果側
(`fundamentals_as_of()`が`None`を返すことで表現)に属する概念であるため。
Raw値が空文字列というだけでは`NOT_APPLICABLE`と断定しない
(`resolve_value_availability()`)。会計基準から明示的に確認できる場合
(現時点ではユーザー確認済みの1事実、IFRS/USGAAPの経常利益相当のみ)に限り
`NOT_APPLICABLE`とし、それ以外の空値は`MISSING_OR_UNSPECIFIED`とする。

### E. Actual/Forecast/Period/Scope

ACTUAL/COMPANY_FORECAST、CURRENT_FISCAL_YEAR/NEXT_FISCAL_YEAR、
CONSOLIDATED/NON_CONSOLIDATEDは常に別Recordとして保持し、上書きしない。
`CurPerType`は公式仕様上1Q/2Q/3Q/4Q/5Q/FYを取りうるとされ、`PeriodType`は
これに`OTHER`を加えた7値。未知の生値はException停止ではなくwarningログ+
`OTHER`へfail closedする(`_parse_period_type()`、Provider Schema Change検知)。
2Q累計をQ2単独値として扱う自動導出はPhase4Aでは一切行わない
(`PeriodBasis`は現状`CUMULATIVE`固定、Standalone導出は将来DERIVED Recordとして
別途実装)。連結/非連結の判定はDocTypeのsubstring heuristicではなく、
値をどのField群(`Sales`/`OP` vs `NCSales`/`NCOP`)から取得したかという構造的
事実で決める。

### F. PIT semantics — market_public_at

`DiscDate`+`DiscTime`の両方が確認できた場合のみ、Asia/Tokyo tz-awareな
`market_public_at`を構築し`AvailabilityBasis.EXACT`とする
(`_build_market_public_at()`)。`DiscTime`が空/不明な場合、15:00や15:30等の
推測補完は一切行わず`market_public_at=None`・`AvailabilityBasis.UNKNOWN`と
する(Fixtureの8056/BIPROGY行で確認)。

### G. Provider availability handling — provider_available_at

**実際の観測ログ(Polling Log)がこのセッションには存在しないため、
`provider_available_at`は常に`AvailabilityBasis.UNKNOWN`とする**
(`_provider_available_at_and_basis()`)。「18:00頃速報」のような
Provider Update Policyの「頃」表現をExact Timestampへ変換することを明示的に
禁止する(Additional Safety Correction #2)。構造上必須の`SourceVersion.
available_at`Fieldには保守的なAnchor(`market_public_at`、無ければ
`retrieved_at`)を入れるが、`availability_basis=UNKNOWN`である限り
`RevisionHistory.as_of()`の既定動作(UNKNOWN Version除外、D0040/D0042)により、
Reproducible System Simulation(B系統)からは自動的に除外される
(架空の「確認済み事実」として誤用されない)。

### H. Revision/Correction handling

同一`series_id`の複数Disclosureは、公式仕様でRevision Relationship
(どのDiscNoが何を訂正したか)を確認できないため、`supersedes_version_id`は
常に`None`(=関係不明)のまま独立した時系列として保持する
(`build_revision_histories()`)。`is_correction`は常に`False`
(Forecast RevisionとCorrection/Restatementは概念上別物であり、Phase4Aでは
自動でCorrectionを検出しない、Additional Safety Correction #4)。
`RevisionHistory.as_of()`は`available_at`/`availability_basis`のみで
「その時点で使えた最新Version」を安全に選択するため、明示的なsupersedes chainが
無くても正しく機能する(Toyota(7203)Fixtureの2回のForecast改定で確認)。

### I. Offline reproducibility

`fundamentals_as_of()`/`as_of_by_semantics()`は外部呼び出しを一切持たない
純粋関数(`FrozenPitUniverseProvider`と同じ設計)。統合テストで、
`RawSnapshotStore.save()` → (Session再起動を模した)`RawSnapshotStore.load()`
→ 正規化 → As-of View、を2回独立実行して結果が完全に一致することを確認した
(`test_fundamentals_integration.py::test_full_pipeline_is_reproducible_offline_from_saved_snapshot`)。

### J. Data Catalog / Evidence integration

`build_financial_summary_dataset_descriptor()`で`DataCapability.FUNDAMENTAL`
配下へ`implementation_status=FIXTURE_ONLY`として登録(実データ疎通前段階を
明示)。`disclosure_metric_to_evidence()`はFACTのみ生成し(例:
「7203: operating_profit_current_year_forecast(CURRENT_FISCAL_YEAR, FY,
COMPANY_FORECAST, CONSOLIDATED)を120000として開示」)、「好調」「Bullish」
「買い」等の解釈語を含まない。`EvidenceRelation`はHypothesisが存在しない限り
付与しない(`EvidenceRecord`自体にRelation Fieldが無いことは既存Schema設計、
D0040のまま)。`originating_source="JQUANTS_SOURCE_DATA"`/
`delivery_provider="JQUANTS"`(D0042の分離を使用)。

### K. Tests

新規45テスト(`test_fundamentals_model.py` 8件、`test_fundamentals_normalize.py`
20件、`test_fundamentals_view.py` 10件、`test_fundamentals_integration.py` 7件)、
および`test_evidence_model.py`の`ValueAvailability`再設計に伴う既存テスト1件の
更新。Lab全体は246件 → 291件。
要求された20項目Fixture Test全てを網羅(Raw Immutable・Provider/Internal
Code混同なし・Actual/Forecast混同なし・当期/翌期混同なし・連結/非連結混同なし・
2Q累計とQ2単独の混同なし・0とNULLの区別・NOT_APPLICABLEと0の区別・
IFRS経常利益blankを0扱いしない・market_public_atのtz-aware性・
provider_available_at UNKNOWN時の自動Fallback禁止・未来Disclosure/Forecast
Revision/Correctionの非Leak・Revision前後のas_of View変化・Entity Registry
Mapping・Raw→Normalized→Evidence Provenance・Frozen Dataset Offline再現性・
既存Price Backtest/Screening Tool無変更)に加え、Property/Invariant Test
(usable_records ⊆ available<=decision_at、t1<t2で未来Leakなし、Revision追加が
過去as_ofを変えない、同一Raw+同一normalizer_versionで同一Normalized Hash)を実装。

### L. 既存Screening Tool無変更の確認

`git diff --stat -- core/ app.py tests/`は空(変更なし)。既存Screening Tool
の37テストは無変更のまま全通過。

### M. 既知の限界

- `/v2/fins/summary`のField名・DocType一覧・Pagination・Rate Limit・
  Null/空文字の意味論は本セッションでは一切実データ検証できていない
  (上記A参照)。ローカル実データで異なる仕様が判明した場合、コードを
  無断で書き換えず本Decisionへ追記すること。
- `_DOC_TYPE_TO_ACCOUNTING_STANDARD`は実際のDocType文字列を含まない
  (Fixture Test専用の仮エントリ`"FYFinancialStatements_Consolidated_IFRS_SYNTH"`
  のみ)。実データでのDocType一覧確認後、正式なMapping Tableへ置き換える必要がある。
  未知のDocTypeは`accounting_standard=None`へfail closedし、warningログを残す
  (Exceptionで全処理停止しない)。
- `provider_available_at`は実データでも当面`availability_basis=UNKNOWN`の
  ままとなる(実際のPolling/Observation Logを構築するまで)。B系統
  (Reproducible System Simulation)のAs-of Queryは、明示的に
  `include_unknown_availability=True`を指定しない限り`None`を返し続ける
  (安全側デフォルト、意図的)。
- Revision Relationship(あるDiscNoが別のDiscNoをsupersedeする関係)は
  公式仕様が未確認のため一切保持しない。実データでDiscNo/DocTypeから
  安全に確認できる方法が判明した場合のみ、将来`supersedes_version_id`を
  埋める設計へ拡張する。
- Rate Limitは`min(plan_limit=60, endpoint_limit=60)=60`req/分と結論し、
  既存の共有`_RATE_LIMIT_INTERVAL_SEC=1.05秒`(~57req/分)で両方を
  満たすため追加のコード変更は行っていない(Endpoint別スロットリングの
  必要が生じた場合の拡張点としてのみ記録)。

### N. Local Real Data Validation(必須、下記PowerShellコマンド参照)

本Phase4Aは`CODE_COMPLETE_AWAITING_LOCAL_VALIDATION`とし、完全COMPLETEとは
自称しない。ユーザーのローカルPC環境(`.env`に`JQUANTS_API_KEY`設定済み)で
以下を実行し、実データでの疎通・PIT/Revision挙動を確認すること
(具体的なコマンドは完了報告(タスク#71)に記載)。

### O. Commit

このDecision自体は実装完了後にコミットする(タスク#71でCommit Hashを記録)。

**このDecisionでやらないこと**: Strategy探索・Parameter Optimization・
Factor探索・BUY/SELL判断・Ranking・「好決算」の定義・News/TDnet/EDINET/
Company IR接続・全市場Bulk Historical Fetch・Portfolio Construction・
AI Interpretationには着手していない。Phase4Bには進んでいない。

---

## D0043 追記 — Phase4A: Local Real Data Validation(7203)結果の反映

2026-08-16、ユーザーがローカルPC環境で実際に`/v2/fins/summary`(7203)へ接続し、
実Raw Responseの一部を確認した。**このセッション自体は引き続き公式ドキュメントへ
接続できない**(上記「A」の状況は不変)。以下は、ユーザー報告に基づく実観測結果を
コード・テスト・ドキュメントへ反映した記録である。「公式仕様で確認済み」と
「Local Real Dataで観測済み」は別物であり、区別して記載する。

### Local Real Dataで確認済み(公式仕様確認ではなく、実Wire Formatの観測)

1. **Field名の実在確認**: `Sales`/`OP`/`OdP`/`NP`/`EPS`/`BPS`/`NxFSales`/
   `SigChgInC`/`RetroRst`/`MatChgSub`/`CurPerSt`/`CurPerEn`/`CurFYSt`/`CurFYEn`/
   `NxtFYSt`/`NxtFYEn`が実在するField名であることを確認。従来の仮Field名
   `"OrdinaryProfit"`は誤りで、正しくは`"OdP"`(`_METRIC_FIELD_MAP`を修正、
   `lib/fundamentals/normalize.py`)。
2. **Wire Format(値の型)**: 数値(大きな整数値・小数値いずれも)、booleanに
   見える値もすべて**文字列**として返る(例: `Sales="15481299000000"`、
   `EPS="109.28"`、`MatChgSub="false"`)。欠損値は空文字列(例: `OdP=""`)。
   → `provider_declared_type`(未確認)と`observed_wire_type`(文字列)と
   `normalized_type`(`Decimal`/`bool | None`)を概念上分離した。Rawを公式型へ
   無理にcoerceしない方針は維持。`lib.fundamentals.normalize.parse_boolean_
   string()`を新設し、`"true"`/`"false"`の明示的literalのみ受理、
   Python truthiness(`bool("false")`が`True`になる罠)は使わず、未知literal
   はNone(UNKNOWN)へfail closedする。数値文字列は既存の`Decimal`Parse
   (`_parse_decimal`)がそのまま安全に扱える(大きな整数値・小数値いずれも)。
3. **DocType実在確認**: `1QFinancialStatements_Consolidated_IFRS`/
   `2QFinancialStatements_Consolidated_IFRS`/
   `3QFinancialStatements_Consolidated_IFRS`/
   `FYFinancialStatements_Consolidated_IFRS`が実在するDocType値であることを
   確認。`_DOC_TYPE_TO_ACCOUNTING_STANDARD`をこれら4件(すべてIFRS)へ更新し、
   Fixture Test専用の仮エントリ(`..._SYNTH`)を置き換えた。JGAAP/USGAAPの
   DocType値は依然未確認のため、引き続き空Mapping(fail closed)。
4. **`DiscNo`とDisclosure Dateの無関係性**: 実観測で`DiscNo=20220204580837`
   (先頭が`2022-02-04`を思わせる)だが`DiscDate=2022-02-09`(実際の開示日は
   異なる)であることを確認。**DiscNoからDisclosure Date/Timeを推測すること
   を明示的に禁止する規約をRESEARCH_RULES.mdへ追加**し、対応するテストを
   追加した(`test_disc_no_is_not_used_to_derive_disclosure_date`)。もともと
   実装はDiscNoを日付Parseに使っていなかった(構造的に安全だった)が、この
   実観測により、その安全性が「たまたま」ではなく「確認済みの理由がある」
   ことになった。
5. **Period/Coverage Semantics(重要)**: `/v2/fins/summary`への`code`指定
   クエリは、Price API(`/v2/equities/bars/daily`)とは異なり、`from`/`to`
   パラメータで期間に絞り込まれるとは**限らない**。実観測: `--start
   2024-01-01 --end 2024-12-31`を指定しても、対象Code(7203)が持つ取得可能な
   全履歴(2021-11-04〜2026-08-04、20件)が返った。

### 上記5の反映によるコード変更

- `lib.data_sources.jquants.JQuantsAdapter.fetch_financial_statements`:
  Docstringへこの事実を明記し、`RawFetchResult.data_period`の値を
  `f"requested_research_window={start}/{end}"`へ変更(「実際に返った範囲」
  ではなく「要求したResearch Window」であることを明示)。
- `lib.data_sources.local_snapshot.LocalSnapshotAdapter.fetch_financial_
  statements`/`lib.data_sources.fixture.FixtureDataSourceAdapter.fetch_
  financial_statements`: **DiscDateによる期間フィルタを削除した。**
  従来はこれらのAdapterがファイル/fixtureを読み込む際にDiscDateで
  Client-side Filteringしており、これは実データでは正しくない挙動を再現する
  だけでなく、フィルタ後の結果がそのまま`RawSnapshotStore.save()`で
  Immutable Raw Snapshotとして保存されうる構造だったため、Rawの一部
  (Research Windowの外にあるDisclosure)が「取得されなかったこと」に
  なってしまうリスクがあった(raw削除禁止原則に抵触しうる)。Research
  Windowによる絞り込みは、Normalized/As-of層(`fundamentals_as_of()`)が
  `decision_at`基準で行う、という既存原則(D0042 Offline原則)に一本化した。
- `lib.fundamentals.normalize.raw_disclosure_date_range(payload)`を新設。
  Raw Payload全体の実際のDiscDate範囲(Raw Coverage)を機械的に返す
  (Research Windowによる絞り込みは行わない)。
- `scripts/fetch_jquants_local_snapshot.py`: `--fetch-financial-summary`
  実行時に各Codeについて`financial_summary_<code>.coverage.json`
  (`query_type=CODE_HISTORY`/`requested_code`/`retrieved_at`/`record_count`/
  `raw_min_disc_date`/`raw_max_disc_date`/`research_window_start`/
  `research_window_end`)を追加保存し、標準出力にもRaw Coverageを表示する
  ようにした(共有`SnapshotManifest`データクラス自体は他Sourceへの影響を
  避けるため変更していない、Sidecar Fileとして追加)。
- `scripts/jquants_financial_summary_diagnostic.py`: `--research-window-
  start`/`--research-window-end`(任意、参考表示のみ・絞り込みはしない)を
  追加し、Raw CoverageとResearch Windowを別々に表示するようにした。Raw
  CoverageがResearch Windowを超えていてもWarningではなく正常な状態として
  扱う。

### Forecast Revision vs Correctionの扱い(変更なし、再確認のみ)

`RetroRst`(Retrospective Restatement)等の実在Field名は確認できたが、これを
`is_correction`の自動判定に使うことは今回行っていない。`RetroRst`の正確な
Semantics(どのDiscNoに対する訂正を意味するか等)は未確認であり、公式仕様で
確認できない限り、Revision Relationshipを推測で確定させない既存原則
(D0043「H」)を維持する。`ChgByASRev`/`ChgNoASRev`/`ChgAcEst`も同様に未実装
(Raw Payloadには保持されるが、Metricへは未マッピング)。

### 依然未検証(Local Real Data Validationでも確認できていない)

`TA`/`Eq`/`EqAR`/`CFO`/`CFI`/`CFF`/`CashEq`/Dividend関連Field/Share Count
関連Field/非連結詳細Field/`ROE`等のField名は実在が報告されたが、
`_METRIC_FIELD_MAP`へのMapping(Metric化)はPhase4Aのスコープとして意図的に
見送った(Raw Payloadには保持され、Normalizerも壊れない。将来必要になった
時点でMapping追加する拡張ポイントとして記録する)。Pagination仕様・Rate
Limitの実際の挙動・JGAAP/USGAAPのDocType値も未確認のまま。

### Tests

新規18テスト追加(`test_fundamentals_wire_format.py` 13件: 大きな整数値
文字列のDecimal変換・小数値文字列のDecimal変換・parse_boolean_stringの
明示的literal受理/fail closed・空文字列と0/Falseの非等価性・IFRS OdPの
NOT_APPLICABLE判定(確認済み実DocType使用)・DiscNo≠DiscDate・
raw_disclosure_date_range、`test_fundamentals_pit_real_dates.py` 5件:
実7203 Disclosure Date(2024-02-06/05-08/08-01/11-06)を用いたMARKET_
PUBLIC_AT系統のas_of境界確認、PROVIDER_AVAILABLE_AT系統のUNKNOWN
Fallback禁止の再確認)。Lab全体は291件→309件。既存45テスト(前回D0043
実装分)は無変更のまま全通過(Field名変更等の後方影響なし)。

**回帰確認**: `pytest`(Lab 309件・既存Screening Tool 37件)・`ruff check`・
`ruff format --check`・`mypy`(69ファイル)いずれもclean。`git diff --stat
-- core/ app.py tests/`で変更が無いことを確認済み。

**Status**: 引き続き`CODE_COMPLETE_AWAITING_LOCAL_VALIDATION`。今回の
Local Real Data Validationは7203の一部Fieldの単発確認であり、ユーザーが
指示した4銘柄(7203/6758/8056/3626)での本格的なValidationはまだ完了して
いない。Phase4Bへは進んでいない。

---

## D0043 追記2 — Phase4A: 4銘柄Local Real Data Validation完了、Phase4A正式COMPLETE

2026-08-16、ユーザーが4銘柄(7203/6758/8056/3626)全てでローカルPCから実際に
`/v2/fins/summary`へ接続し、Validationを完了した。

### 4銘柄Validation結果(ユーザー報告)

| Code | 確認されたDocType Pattern | 確認されたPeriod Type |
| --- | --- | --- |
| 7203 | `*FinancialStatements_Consolidated_IFRS` | 1Q/2Q/3Q/FY |
| 6758 | `*FinancialStatements_Consolidated_IFRS` | 1Q/2Q/3Q/FY |
| 8056 | `*FinancialStatements_Consolidated_IFRS` | 1Q/2Q/3Q/FY |
| 3626 | `*FinancialStatements_Consolidated_JP` | 1Q/2Q/3Q/FY |

Raw CoverageがRequested Research Windowを超える挙動(D0043追記1参照)も
4銘柄すべてで再確認された。

### JP DocType対応(重要: 名称を推測しない)

3626で確認された`*FinancialStatements_Consolidated_JP`を
`_DOC_TYPE_TO_ACCOUNTING_STANDARD`へ追加した(`1Q`/`2Q`/`3Q`/`FY`の4パターン
全て)。**ただし`"_JP"`接尾辞が公式に何を意味するか(例: 日本基準=JGAAPと
同義かどうか)は、公式ドキュメントへ接続できないため確認できていない。**
したがって`"JGAAP"`という名称をMapping先として採用せず、IFRSとは区別
できるが特定の会計基準名を主張しない中立的な識別子
`lib.fundamentals.normalize.ACCOUNTING_STANDARD_PROVIDER_SUFFIX_JP`
(値: `"PROVIDER_SUFFIX_JP"`)を新設し、これへMappingした。`IFRS`用の
Mappingは変更していない(`ACCOUNTING_STANDARD_IFRS`定数として明示化のみ)。
`_NOT_APPLICABLE_UNDER_STANDARD`には`PROVIDER_SUFFIX_JP`を追加していない
(この会計基準で経常利益が存在しない、という事実は確認できていないため)。
公式仕様で`"_JP"`の正式な意味が確認できた時点で、Mapping先のLabelのみを
変更すること(Mappingの構造自体は変更不要)。

### Tests

新規4テスト(`test_fundamentals_wire_format.py`へ追加): JP接尾辞DocTypeが
fail closed(UNKNOWN)にならないこと、IFRSとは異なる値になること、
`"JGAAP"`という名称を採用していないこと、`_NOT_APPLICABLE_UNDER_STANDARD`
へ未確認のまま登録していないこと。Fixtureの3626行のDocTypeを、これまでの
仮値(`SYNTH_DOC_TYPE`)から実在確認済みの`2QFinancialStatements_
Consolidated_JP`へ更新した(既存の「未知Field保持」テストへの影響なし、
CurPerType="2Q"との整合も取れている)。Lab全体は309件→313件。

### Remaining Known Limitations(未確認、推測実装していない)

- Non-Consolidated DocType(連結DocTypeのみ確認済み)
- USGAAPのDocType(IFRS/`_JP`のみ確認済み)
- 4Q/5Qの実データ(1Q/2Q/3Q/FYのみ4銘柄で確認済み)
- Forecast Revision専用DocType(有無・形式とも未確認)
- Correction/Restatement Relationship(DiscNo間の親子関係、未確認のため
  `supersedes_version_id`は引き続き常に`None`)
- Endpoint Paginationの実挙動(複数ページに渡る場合の`pagination_key`挙動)
- `"_JP"`接尾辞の公式な意味(上記参照)
- `TA`/`Eq`/`EqAR`/`CFO`/`CFI`/`CFF`/`CashEq`/配当関連/株式数関連/`ROE`等の
  Field(実在は報告されたがMetricへは未マッピング、Rawには保持)

### Catalog Status更新

`lib.fundamentals.catalog.build_financial_summary_dataset_descriptor()`の
`implementation_status`を`FIXTURE_ONLY`から`CONNECTED`へ更新した(4銘柄での
実データ疎通確認完了を反映)。`known_limitations`も上記Remaining Known
Limitationsへ更新した。

### 既存PIT/Revision/Offline原則(変更なし)

`RevisionHistory.as_of()`のUNKNOWN Basis除外既定、`fundamentals_as_of()`の
Offline-by-construction設計、2種類のAvailabilitySemantics、Forecast
RevisionとCorrectionの概念分離、DiscNoからの日付推測禁止(D0043追記1)、
Raw Coverage/Research Windowの分離(D0043追記1)はいずれも変更していない。

### 回帰確認

`pytest`(Lab 313件・既存Screening Tool 37件)・`ruff check`・
`ruff format --check`・`mypy`(69ファイル)いずれもclean。`git diff --stat
-- core/ app.py tests/`で変更が無いことを確認済み。既存J-Quants Price
Backtestテスト(`test_available_at_vs_retrieved_at.py`等)は無変更のまま
全通過。

### Status変更: Phase4A正式COMPLETE

4銘柄(7203/6758/8056/3626)でのLocal Real Data Validationが完了し、
J-Quants Financial Raw -> Immutable Raw Snapshot -> Normalized Fundamental
Record -> Canonical Entity -> PIT -> Revision History -> Data Catalog ->
Evidence -> Provenance -> Frozen Offline Datasetの経路が実データで機能する
ことを確認した。Field名・DocType値の一部確認、Wire Format(数値・boolean
文字列)の確認、Raw Coverage/Research Window分離の確認、DiscNo≠DiscDateの
確認を含む。上記Remaining Known Limitationsに列挙した未確認事項は残るが、
これらはPhase4Aのスコープ(Infrastructure/Integration Validation)に必須
ではなく、将来Phaseでの拡張ポイントとして記録するのみで足りる、という
ユーザー判断に基づき、**Phase4Aのstatusを`CODE_COMPLETE_AWAITING_LOCAL_
VALIDATION`から`COMPLETE`へ変更する。** Phase4Bには着手していない。

---

## D0044 — Phase4A.5: Claude Code Research Engineering Guardrails

Phase4A COMPLETE後、Phase4B(TDnet/EDINET/Company IR接続)着手前に、
Japanese Equity Labの開発品質を高める目的でClaude Codeの Skills /
Subagents / Workflowのみを整備した。**投資研究機能・Data Source自体は
一切追加していない。** 既存Research Logic(`lib/`配下)・既存Screening
Tool(`core/` `app.py` `tests/`)は無変更。

### 公式仕様確認(実施済み)

このPhaseでは`code.claude.com`(Claude Code公式ドキュメント)への接続が
可能だった(過去PhaseでJ-Quants公式ドキュメントへの接続が拒否されたのとは
異なるHostであり、Egress Policyの対象外だった)。以下を実際に確認した上で
実装した(未確認のfrontmatter fieldやTool名は使用していない):

- SKILL.mdのFrontmatter Field一覧(`name`/`description`/`when_to_use`/
  `argument-hint`/`arguments`/`disable-model-invocation`/`user-invocable`/
  `allowed-tools`/`disallowed-tools`/`model`/`effort`/`context`/`agent`/
  `background`/`hooks`/`paths`/`shell`/`metadata`/`license`/
  `compatibility`)とProject Skillsの配置場所(`.claude/skills/<name>/
  SKILL.md`)。
- Project Subagentのfrontmatter field一覧(`name`/`description`/`tools`/
  `disallowedTools`/`model`/`permissionMode`/`maxTurns`/`skills`/
  `mcpServers`/`hooks`/`memory`/`background`/`effort`/`isolation`/
  `color`/`initialPrompt`)と配置場所(`.claude/agents/`)。**Subagent
  Frontmatterは`disallowedTools`のようにcamelCase、Skill Frontmatterは
  `disallowed-tools`のようにkebab-caseであり、両者は別の命名規約である
  ことを確認した(誤って混同しない)。**
  `context: fork`はSkill側のFieldであり、Subagent自身のFrontmatter
  Fieldには存在しない(Subagent frontmatterに`context: fork`は書けない、
  誤情報を実装しないよう確認した)。
- Skillの`skills` field(Subagentへのpreload機構、`skills: [name, ...]`)。
- Hook Event一覧(`PreToolUse`/`PostToolUse`等31種)、`PreToolUse`のみが
  Tool呼び出しをBlockできること(`PostToolUse`はBlock不可)。

### 実装内容

**5つのProject Skills**(`.claude/skills/`、いずれも`paths: Japanese_
Equity_Lab/**`でLab配下作業時のみ自動起動対象、明示的な`/name`起動は
どこからでも可能):

1. `pit-audit`: PIT/Look-ahead Leakage専門監査。published_at/market_
   public_at/provider_available_at/available_at/retrieved_at/decision_at/
   execution_atの取り違え、Revision/Restatement/Corporate Action/PIT
   Universe/Survivorship/Delisting/Forward-fill Leakage、Fundamentals
   固有(Actual/Forecast、当期/翌期、累計/単独、連結/非連結、会計基準、
   Correction/Revision、Raw Coverage/Research Window)を含む。Findings
   のみ出力(Severity/Evidence/Risk/Suggested Verification)、PASSでも
   何を確認したか明示する。修正はしない。
2. `adversarial-review`: DEFAULT PROCESS = ADVERSARIAL、CONCLUSION =
   NEUTRAL UNTIL SUPPORTED(RESEARCH_RULES.md §0.5と同じ原則を実装/研究
   設計Reviewへ適用)。Hidden Assumption・Confirmation Bias・Survivorship
   Bias・Overfitting・Silent Fallback(`unknown→zero`/`unknown→false`
   等)・Origin Source/Delivery Provider混同等をChecklist化。Claim/
   Counterargument/Alternative Explanation/Evidence Needed/Severityで
   出力。Buy/Sell判断はしない。
3. `phase-close`: `disable-model-invocation: true`(User明示起動のみ)。
   Phase Scope確認からCompletion Status判定までの15Step標準Procedure。
   Completion Status候補はCOMPLETE/CODE_COMPLETE_AWAITING_LOCAL_
   VALIDATION/BLOCKED/PARTIAL。**Commit/Pushはこのskill自身では行わず、
   Task Promptで明示的に要求された場合のみ**、Phaseの自動遷移も行わない
   ことを明記。
4. `source-onboarding`: 新規Data Source接続前(Phase4B以降)の調査
   Checklist。Source Identity/Originating Source/Delivery Provider/公式
   Doc/認証/Plan・契約/Cost/License/Historical Coverage/Rate Limit/
   Pagination/Correction・Deletion・Revision Semantics/PIT Timestamp
   Semantics/Entity識別子/Null意味論/Declared vs Observed Schema/Raw
   保存Policy等。確認できない項目はUNKNOWN(推測禁止)。
   `SourceAuthorityClass`は真実度Scoreではないことを明記。
5. `local-validation`: このセッションから実APIへ接続できない場合の標準
   Procedure(Windows PowerShell)。A〜Iの出力Section(Sync/Key存在確認/
   Smoke Test/Raw Snapshot取得/Raw確認/診断/Offline再実行/期待される
   観測結果/貼り戻すべき出力)。API Key本体を絶対に表示しない(存在確認
   のみ、`if ($env:...)`Pattern)。Mass Downloadを最初から実行しない。

**3つのProject Subagents**(`.claude/agents/`、いずれも`tools`
Allowlistが`Write`/`Edit`/`Bash`を含まない、すなわち構造的にRead-only):

1. `pit-auditor`(`tools: Read, Grep, Glob`、`skills: [pit-audit]`)
2. `skeptic-reviewer`(`tools: Read, Grep, Glob`、
   `skills: [adversarial-review]`)
3. `data-source-researcher`(`tools: Read, Grep, Glob, WebFetch,
   WebSearch`、`skills: [source-onboarding]`)。ConnectorやAPI Keyの取扱い
   は禁止と明記。

**Separation of Reviewer and Author**をArchitecture Ruleとして
`CLAUDE_CODE_RESEARCH_WORKFLOW.md`(新規)へ明文化した。Reviewer Agentは
発見したIssueをMain Claudeへ返すのみで自分で修正しない(Author ==
Reviewerを避ける)。同ファイルに通常の実装変更Workflowと新規Data Source
追加時のWorkflow(`data-source-researcher` → 実装 → `pit-auditor` →
`skeptic-reviewer` → `phase-close`)を図示した。`10_agents/README.md`
(将来のResearch Pipeline内AI Agent構想)とは別物であることも明記した。

`Japanese_Equity_Lab/CLAUDE.md`へ短い常時Ruleのみ追記した(既存内容は
無変更)。長いProcedureはCLAUDE.mdへコピーせず、上記Skillsへ置いた。

`HOOKS_PROPOSAL.md`(新規)でSecret Guard/Protected Path Warning/Optional
Phase Validationの3案を提案のみ記録した。`.claude/settings.json`は
このPhaseで変更していない(既存の`PostToolUse`品質ゲートHookは無変更)。

### Structural Validation

- 5つのSKILL.md全て、Python `yaml.safe_load`でFrontmatter Parseに成功
  (`description`はColonを含むため`>-` Folded Block Scalarを使用、Plain
  Scalarでは`mapping values are not allowed here`エラーになることを
  実際に確認した上で修正)。
- Skill名(`pit-audit`/`adversarial-review`/`phase-close`/
  `source-onboarding`/`local-validation`)は互いに重複せず、既存の
  Bundled Skill名とも衝突しない。
- 3つのSubagent Frontmatter全て、同様にParse成功。Agent名
  (`pit-auditor`/`skeptic-reviewer`/`data-source-researcher`)は互いに
  重複せず、既存Built-in Agent名(`Explore`/`Plan`/`general-purpose`/
  `claude-code-guide`/`statusline-setup`)とも衝突しない。
- 各SubagentのPreload Skill名(`pit-audit`/`adversarial-review`/
  `source-onboarding`)は対応するSkillディレクトリ名と完全一致することを
  確認。
- 3つのSubagentいずれも`tools`にWrite/Edit/Bashを含まないことを機械的に
  確認(Allowlist方式のため、明示していないToolは使用不可)。
- `phase-close`のFrontmatterに`allowed-tools`でgit commit/push系の
  Bash Patternを含めていないことを確認(既定のPermission Flowに従う、
  自動Commit不可)。
- `local-validation`の本文に`echo $env:...`等、Secret値を表示する
  Patternが含まれていないことを確認(存在確認Patternのみ)。
- `git diff --stat -- core/ app.py tests/`が空であることを確認
  (既存Screening Tool無変更)。
- **LOCAL_VALIDATION_NEEDED**: Claude Code自身の`/doctor`等による
  Interactive診断は、このHeadless/非Interactiveセッションでは実行できない
  (`/doctor`はこのセッションで利用可能なSkill一覧に含まれていない)。
  Subagentのライブ再読み込み(Live Change Detection)がSkillと同様に
  Session再起動無しで反映されるかも、公式ドキュメントでSkillについてのみ
  明記されており、Subagentについては未確認。次回Session起動時、または
  Userのローカル環境での`/skills`・Agent一覧表示による目視確認を推奨する。

### 回帰確認

`pytest`(Lab 313件・既存Screening Tool 37件、変更なし)・`ruff check`・
`ruff format --check`・`mypy`(69ファイル)いずれもclean(Pythonコードは
このPhaseで一切変更していないため、件数もPhase4A完了時点から不変)。
`git diff --stat -- core/ app.py tests/`で変更が無いことを確認済み。

### このDecisionでやらないこと

Phase4B実装・TDnet/EDINET/Company IR Connector・投資判断ロジック・
Buy/Sell Logic・AI Research Agent実装・既存Backtest Logicの変更・
Screening Toolの変更・Hookの自動導入(`.claude/settings.json`変更)には
着手していない。

---

## D0045 — Phase4B-1: Disclosure Common Core

Phase4A/Phase4A.5 COMPLETE後、Phase4B(TDnet/EDINET/Company IR接続)の
最初のStepとして、それら3つを将来同じArchitecture上で扱うための
Source非依存Disclosure Common Coreを実装した。**実Sourceへは一切接続して
いない**(TDnet/EDINET/J-Quants TDnet Add-on/Company IR Crawlingいずれも
未実装)。既存Research Logic(`core/` `app.py` `tests/`、および
`lib/fundamentals/`を含む既存`lib/`配下)は無変更。詳細は
`DISCLOSURE_ARCHITECTURE.md`参照。

### 1. Source-independent Disclosure Common Core

新規`lib/disclosures/`パッケージ(`model.py`/`normalize.py`/`view.py`/
`evidence.py`/`catalog.py`)。既存Primitive(Phase3D/Phase4Aの
`SourceCatalog`/`DataCapability`/`SourceMetadata`/`originating_source`/
`delivery_provider`/`EvidenceRecord`/`EvidenceType`/`AvailabilityBasis`/
`AvailabilitySemantics`/`EntityRegistry`/`RawSnapshotStore`)を再利用し、
Disclosure専用に同じ概念を再実装していない。`DataCapability.DISCLOSURE`
は既にPhase3Dで定義済みだったものをそのまま使用。

### 2. Document/Event separation、Document publication vs content semantics

`DISCLOSURE_ARCHITECTURE.md`の「Core Principle」参照。Document公開という
事実のみをFACTとして扱い、本文の内容(Claim/Estimate/Event)はこの
Phaseでは一切抽出・解釈しない(将来Phase)。

### 3. Explicit relationship only、No inferred correction

`DocumentRelationship`(`CORRECTS`/`RESTATES`/`REPLACES`/`REFERENCES`/
`RELATED_TO`/`UNKNOWN`)はProviderが明示するか公式Metadataで確認できる
場合のみ設定する。`parse_disclosure_payload()`はDocumentRelationshipを
一切生成しない(構造的な保証、Testで確認済み)。Forecast RevisionとCorrection
の混同禁止というFundamentals Phase4Aの原則をそのまま継承した。

### 4. PIT timestamp priority

`market_public_at`/`provider_available_at`/`retrieved_at`を区別し、
`provider_available_at`は実観測ログが無い限り常に`availability_basis
=UNKNOWN`とする(D0043の原則を継承)。「公開後の市場閉場後」パターン
(同日でも時刻がdecision_atより後なら除外)を単純なDate比較ではなく
tz-aware `datetime`比較で扱うことをTestで確認した。

**設計上の拡張(意図的)**: `DisclosureDocument`は`market_public_at_basis`
と`provider_available_at_basis`を独立した2つのFieldとして持つ
(Fundamentalsの`SourceVersion.availability_basis`は1つのみだったが、
Documentでは両方の確からしさを別々に追跡する必要があるため)。

**設計上の相違点(意図的、`DISCLOSURE_ARCHITECTURE.md`に詳細記載)**:
`disclosures_as_of()`は`fundamentals_as_of()`と異なりLatest-winsではなく
Set Filter(decision_at時点で利用可能な文書の集合)を返す。Documentは
Fundamentalsの指標のような「同一Seriesの異なるVersion」ではなく、それぞれ
独立した意味を持つため。

### 5. Origin vs delivery separation

`originating_source`/`delivery_provider`をD0042の分離のまま
`DisclosureDocument`/Evidence双方へ伝播させた(TDnetのOriginをJ-Quants
TDnet Add-on経由で取得する等のケースを将来表現可能にする)。

### 6. Exact duplicate vs event cluster separation

`find_exact_content_duplicate_groups()`(Raw行のContent Hash完全一致、
`lib.reproducibility.hash_json_safe`を再利用)と`find_same_source_
document_id_signals()`(同一Provider Document ID)の2種類のみを実装した。
**Title/PublicDate/Codeのみを見たHeuristic判定は行わない**(該当関数の
入力にTitleを一切含めない構造的保証、Testで確認)。TDnet/EDINET/Company
IRの同一Eventへの束ね(Event Clustering)はこのPhaseでは実装せず、
将来Phaseへ明示的に延期した。

### 7. Event extraction deferred

本文からのClaim/Estimate/Plan抽出、Forecast Revision Eventの自動生成、
Event Clustering、News統合、Hypothesis生成は全てこのPhaseのScope外
(`DISCLOSURE_ARCHITECTURE.md`「Future Event Extraction」参照)。

### 8. Attachment Model

`DisclosureAttachment`(PDF/XBRL/HTML/CSV/XML/OTHER/UNKNOWN)をDocumentと
分離。Phase4B-1は実Downloadを行わないため`availability`既定は
`METADATA_ONLY`。未知のAttachmentKindは`UNKNOWN`へfail closed。

### 9. Provider-neutral Fixture

新規Golden Fixture`13_tests/fixtures/disclosure_common_core_v1.json`は
TDnet/EDINET/Company IRいずれの実Wire Formatも模していない、完全に
Provider-neutralな合成Schema(`_disclaimer`に明記)。実Source接続時は
`data-source-researcher` Subagentによる公式仕様確認を経てから、実際の
Field名Mappingを追加すること。

### 開発中に発見した既存コードの潜在的Issue(このPhaseでは修正していない)

`lib.disclosures.normalize.parse_disclosure_payload()`実装中、複数のRaw
行が同一`source_document_id`を共有するケース(Dedup検出Testのために意図的に
作成)で、`internal_document_id`をRaw値優先(`doc_id_raw or index`)で
生成すると衝突することを発見した。`lib/disclosures/`側はIndex優先
(`f"DOC_{internal_code}_{index}"`)へ修正済み。**`lib.fundamentals.
normalize`の`envelope_id`生成(`f"ENV_{internal_code}_{disc_no or
index}"`)も理論上同じパターンだが、このPhaseはFundamentals Research
Logicへの機能変更を行わない制約のため、意図的に未修正のまま残した。**
実データで同一`DiscNo`を持つ複数行が返る実例が確認された場合は、別途
Decisionとして記録した上で修正すること。

### Tests

新規46テスト(`test_disclosures_model.py` 7件、`test_disclosures_
normalize.py` 20件、`test_disclosures_view.py` 10件、`test_disclosures_
integration.py` 9件)。Lab全体は313件→359件。既存313件は無変更のまま
全通過(既存Fundamentals/Price Backtest Regression含む)。

**回帰確認**: `pytest`(Lab 359件・既存Screening Tool 37件)・`ruff check`・
`ruff format --check`・`mypy`(75ファイル)いずれもclean。`git diff --stat
-- core/ app.py tests/`で変更が無いことを確認済み。

### Reviewer Findings(pit-auditor / skeptic-reviewer)

Phase4A.5で新設したSubagentsを今回から実運用した(初回実運用)。両Agentとも
`.claude/agents/`のRead-only Tool制限(`Write`/`Edit`/`Bash`を持たない)通り、
コードを一切変更せずFindings ReportのみをMain Claudeへ返した。

**pit-auditor**(4件、最高Severity MEDIUM):
1. `internal_document_id`は1回の`parse_disclosure_payload()`呼び出し内でしか
   一意性を保証しない(`DISCLOSURE_ARCHITECTURE.md`の記述を訂正)。
2. 衝突修正自体を回帰確認するTestが無かった(追加)。
3. `disclosure_document_to_evidence()`が`provider_available_at_basis
   =UNKNOWN`という情報を失う(Docstring/Architecture Docへ注意書き追加、
   Fundamentals Phase4Aと同型の既存制約であるため機能変更はせず)。
4. `PublicDate`のParseが未Guardで、不正な1行が全体のParseを異常終了させうる
   (`_parse_date_or_none()`を追加しfail closed化、Test追加)。

**skeptic-reviewer**(6件、最高Severity HIGH、総合`PASS_WITH_CONCERNS`):
1. [HIGH] `internal_document_id`一意性の主張(pit-auditor Finding 1と同じ
   論点、より強く指摘)。対応済み(上記)。
2. [HIGH] `_parse_attachments()`の`is_primary=bool(row.get("IsPrimary",
   False))`が、D0043で確認済みのWire Format(`MatChgSub="false"`のような
   文字列Boolean)に対してPython truthinessの罠(`bool("false")==True`)を
   再導入していた。`_parse_is_primary()`(`lib.fundamentals.normalize.
   parse_boolean_string()`と同じ設計)を新設し置き換えた。Test追加。
3. [MEDIUM] `disclosures_as_of()`のDocstringが、A系統でも`market_public_at_
   basis=UNKNOWN`除外が適用されることを明記していなかった(現行Normalizer
   では到達しないが、手動構築されたDocumentでは到達しうる)。Docstring修正
   + Test追加。
4. [MEDIUM] 同一`source_document_id`を持つ複数文書(例: FIX-D-006の後続版)が
   Set Filterの結果へ独立した項目としてそのまま含まれ、集計時の二重計上
   リスクがある。`disclosures_as_of()`のDocstringへ注意書きを追加し、
   `find_same_source_document_id_signals()`との併用を明記。
5. [LOW] `find_same_source_document_id_signals()`の`if document.source_
   document_id:`(truthiness)。調査の結果、これは意図的に正しい実装
   (空文字列同士をGroupingすると無関係な文書間に誤ったDuplicate Signalを
   生成してしまうため)と判断し、コード変更はせず、意図を説明するComment
   のみ追加した。
6. [LOW] `internal_document_id`修正の回帰Testが無い(pit-auditor Finding 2
   と同じ論点)。対応済み(上記)。

全Findingに対応後、新規6テスト追加(cross-call ID衝突の仕様確認1件、
IsPrimary Boolean Parsing 2件、A系統UNKNOWN Basis除外1件、および前回の
pit-auditor対応分2件)。Lab全体は359件→365件。再Reviewは実施していない
(全Finding対応後の最終Regressionで機械的に確認、Severity上限MEDIUM/HIGHは
いずれもDocumentation/Test/局所修正で解消可能な性質であり、再度の
Subagent呼び出しは必要と判断しなかった)。

**最終回帰確認**(全Finding対応後): `pytest`(Lab 365件・既存Screening
Tool 37件)・`ruff check`・`ruff format --check`・`mypy`(75ファイル)
いずれもclean。`git diff --stat -- core/ app.py tests/`で変更が無いことを
再確認済み。

### このDecisionでやらないこと

EDINET/TDnet/J-Quants TDnet Add-on/Company IR Connector・PDF Parse・
XBRL Parse・OCR・LLM Summary・Event抽出・Buy/Sell判断・Strategy変更・
Backtest条件変更・Screening Tool変更には着手していない。Phase4B-2
(EDINET)には進んでいない。

## D0046 — Phase4B-2: EDINET V2 Disclosure Integration(Onboarding調査ブロック、Raw Fetchのみ実装)

### §0 Tooling修正: `phase-close`の`disable-model-invocation`問題

Phase4A.5で`.claude/skills/phase-close/SKILL.md`に設定した
`disable-model-invocation: true`は、ユーザー(`/phase-close`)からしか
呼び出せず、Main Claudeが`Skill`ツール経由で明示的に呼び出そうとしても
ハードエラーで拒否されることが判明した(「意図せず自発的に実行しない」と
「必要な時にMain Claudeも実行できる」の中間を表すFrontmatterフィールドは
存在しない、公式仕様確認済み)。`disable-model-invocation: true`を削除し
(既定=ユーザー・Claude双方から呼び出し可能)、「実際にPhaseのCloseを
求められた時のみ呼び出す」という抑制意図はBody Textのガイダンスへ移した
(Access Controlではなく行動規範として表現)。自動commit/push・自動Phase
遷移の禁止は変更していない。

### §2/§24 Source Onboarding調査: ほぼ全面ブロック

`data-source-researcher` Subagent(`source-onboarding` Skill使用)による
EDINET API V2の公式仕様調査を実施した。**結果は severe**: `WebFetch`で
試みたFSA/EDINET公式URL(仕様書PDF、`disclosure2.edinet-fsa.go.jp`、
`www.fsa.go.jp`等)は全て`EGRESS_BLOCKED`で拒否され、副次資料(ブログ・
Qiita・Zenn・Wikipedia・Web Archive等)への接続もほぼ全て同様にブロック
された。到達できたのは`github.com`(サードパーティ製OSS Wrapper)と
`pypi.org`のみで、いずれもFSA発行コンテンツではない。

**Main Claude自身によるcurlでの独立検証**(Subagent報告を鵜呑みにせず
再現確認): `curl https://api.edinet-fsa.go.jp/...`および
`curl https://disclosure2dl.edinet-fsa.go.jp/...`はいずれも
`CONNECT tunnel failed, response 403`。これはJ-Quants公式ドキュメントが
過去に到達不可だった(D0012/D0025/D0031)のと同種の制約だが、今回は
**API本体(認証前のホスト到達性)まで含めてブロックされている**点がより
厳しい — J-Quantsは少なくともユーザーがCanonical Specificationを
本セッション内で直接明示できたが、EDINETについてはユーザーからの
実仕様提示もなく、調査自体がWebSearchスニペット合成に頼らざるを得な
かった。

得られた情報の質も低い: 認証方式(`Subscription-Key`クエリパラメータ
vs `Ocp-Apim-Subscription-Key`ヘッダ)は未確定、Documents Listの
実フィールド名は複数の断片的な裏付けしかなく体系的な確認はできず、
**Document Downloadの`type`パラメータについては2つの情報源が
互いに矛盾する値を主張していた**(同じ数字が別の形式を指す)。
`submitDateTime`/`opeDateTime`の意味論(PIT判定の核心)も未確認。
詳細は`Japanese_Equity_Lab/EDINET_SOURCE_ONBOARDING.md`に、
Confirmed/Unknown/Requires Local Validationへ分けて記録した
(Confirmedに昇格した項目は実質ゼロ)。

### 実装スコープの決定: Field Mapping/Normalizerは実装しない

上記の状況を踏まえ、`data-source-researcher`自身の明示的な推奨
(「この報告内容をEDINET Adapter/Normalizer実装の根拠にすべきではない」)
に従い、**Phase4B-2ではEDINET専用のNormalizer・DocumentKindマッピング・
Form Codeマッピング・Entity解決・PIT Field Mapping(market_public_at/
provider_available_atへの反映)を一切実装しない**ことを決定した。これは
「未確認のProvider仕様を推測で埋めない」という本Lab全体の原則
(ルートCLAUDE.md・Japanese_Equity_Lab/CLAUDE.md共通)を、情報源が
実際に相互矛盾していた今回のケースで特に厳格に適用した結果である。

一方で、Phase4Aの`JQuantsAdapter`が「ユーザー明示のCanonical
Specification(未検証)に基づくRaw Fetch実装 → 後日ローカル環境で
実データ確認 → Field名を確定」という手順を踏んだ前例に倣い、
**Raw HTTP Fetchのみ**を提供する`lib.disclosures.providers.edinet.
EdinetAdapter`を実装した:

- `fetch_documents_list_raw(target_date, list_type=2)`:
  Documents List APIの候補パラメータ(`date`/`type`)でRaw JSONを取得する
  のみ。日付範囲・銘柄コードによるクエリ対応は未確認のため、そのような
  引数は意図的に持たせていない。
- `fetch_document_raw(source_document_id, *, download_type)`:
  Document Download APIのスモークテスト用。`download_type`
  (`type`パラメータ)は情報源間で矛盾する値しか無いため**既定値を
  持たせず**、呼び出し側に明示的な選択を強制する。レスポンスは
  バイナリと想定されるため、Base64エンコードして
  `lib.snapshot.RawSnapshotStore`(JSON保存)と互換な形で保持する
  (Byte-for-Byteの往復整合性はTestで確認)。
- 認証方式は`auth_style`引数(`"query_param"`/`"header"`)で明示的に
  選択できるようにし、どちらが正しいかは未確定であることをDocstringで
  明記した。
- `RawFetchResult.request_parameters`(Snapshotへそのまま記録される側)
  には認証方式にかかわらずAPIキーを一切含めない設計とし、Testで確認。
- `DisclosureDocument`/`DocumentKind`/`normalize`/`view`のいずれも
  importしないことを構造的にTestで確認(未確認Field名が正規化ロジックへ
  混入する経路自体が存在しないことを保証)。

### Source Catalog登録

`lib.disclosures.catalog.build_edinet_dataset_descriptor()`を新設し、
`implementation_status=NOT_IMPLEMENTED`(`SKELETON`ではない — Raw Fetch
用のコードは存在するが、対象Field名・Query仕様自体が未確認のため、
「実仕様に基づく骨格」とは言えない)、`authority_class=PRIMARY_OFFICIAL`、
`pit_available=False`として登録した。`originating_source=
delivery_provider="EDINET"`(直接接続、D0042のOrigin/Delivery分離を
踏襲)。`known_limitations`に`EDINET_SOURCE_ONBOARDING.md`参照を明記。
`disclosure_common_core`(Phase4B-1、Architecture自体のDescriptor)は
書き換えず、新規Descriptorとして追加した(既存Descriptor不変更の原則)。

### Entity Registry: コード変更不要と判断

`lib.sources.entity_registry.EntityIdentifierMapping.provider_
identifiers`は元々`Mapping[str, str]`の汎用設計で、Docstring自体が
`{"edinet": "E02166"}`のような形を例示していた。EDINETコード/secCode/
JCNをこのnamespace経由で登録する設計自体に新規コードは不要と判断した。
ただし、secCode形式がJ-Quantsの5桁ゼロパディング規約(D0039)と一致するか
未確認のため、実際のMapping登録(実際の値の投入)はローカル検証完了まで
行わない。

### ローカル検証手順

`local-validation` Skillの手順(A-I)に従い
`Japanese_Equity_Lab/EDINET_LOCAL_VALIDATION_GUIDE.md`を新設した。
git同期・`EDINET_API_KEY`有無確認(値非表示)・Documents List 1日分の
Smoke Test(両認証方式を順に試す)・Raw Snapshot保存・生JSON確認・
Offline再実行・期待される観測結果・貼り付けてよい/悪い内容、を明記した。
このPhaseの主目的はJ-Quants Phase3A/Phase4Aと異なり「既に実装した
Normalizerの実データ確認」ではなく「そもそもの仕様確認とField名の
発見」であるため、手順Eで実際に観測されたFieldをユーザーに報告して
もらうことを次のPhaseへのゲートとして明記した。

### Reviewer Findings(pit-auditor / skeptic-reviewer)

Phase4A.5/Phase4B-1に続き、両Subagentを今回も実運用した(§22の
Author/Reviewer分離Workflowを継続)。両Agentとも`.claude/agents/`の
Read-only Tool制限通り、コードを一切変更せずFindings Reportのみを
Main Claudeへ返した。

**pit-auditor**(5件、最高Severity MEDIUM):
1. [MEDIUM] `fetch_documents_list_raw`の`list_type=2`が暗黙の既定値を
   持ち、同じ確度で未確認な`fetch_document_raw`の`download_type`
   (既定値なし)と一貫しない。対応済み(下記)。
2. [MEDIUM] `pit_available=False`/`NOT_IMPLEMENTED`は`SourceCatalog`の
   どのコードからも読まれておらず、Runtime上の強制力を持たない
   Documentation専用のFlagである(Catalog全体に既存する設計上の制約で
   あり、本Phaseで新規導入した問題ではない)。今回のEDINETがPIT安全に
   見える実際の保護は、このFlagの値そのものではなく「EDINETデータから
   `DisclosureDocument`/`EvidenceRecord`を一切構築していない」という
   実装の不在によって成立している。既知の制約として明示的に受け入れ、
   Test(`test_edinet_pit_available_false_is_documentation_only_not_
   a_runtime_gate`)で回帰確認できるようにした。
3. [LOW] `raise ... from None`は`__suppress_context__`を立てるのみで、
   捕捉した例外オブジェクト(query_param認証方式ではAPIキーを含む
   URLを保持しうる)が新しい例外の`__context__`から依然参照可能なままに
   なる。`raise`文を`except`節の外側へ移動する形に修正し、
   `__context__`自体が`None`になることまでTestで確認するよう強化した。
4. [LOW] `test_edinet_known_limitations_references_onboarding_report`
   が文字列存在のみを確認する弱いTestだった。実際に未確認と判定された
   具体的項目名(`EGRESS_BLOCKED`/`submitDateTime`/`secCode`)を含む
   ことまで確認するよう強化した。
5. [LOW] `test_edinet_adapter_default_auth_style_is_query_param`が
   private属性(`_auth_style`)への直接assertで、`_request()`が既定値を
   無視するBugを検知できなかった。実際のHTTPリクエスト内容(`session.
   calls`)を確認する形へ書き換えた。

**skeptic-reviewer**(4件、最高Severity MEDIUM、総合`PASS_WITH_CONCERNS`):
1. [MEDIUM] `EDINET_SOURCE_ONBOARDING.md`のBottom Lineは
   「現時点の情報を**EDINETアダプタ**/Normalizerを書く根拠として使用
   すべきではない」と明記していた(「Normalizer」だけでなく「アダプタ」
   とも明記)。それにもかかわらず`EdinetAdapter`というAdapterを実装した
   ことは、この推奨を額面通りには守っていない。**この点を直接認める**:
   本Decisionが実際に踏んだ線引きは「Field-level Semanticsを持つ
   Adapter/Normalizer(=Providerの意味論を推測で埋める必要があるもの)を
   書かない」であり、「Raw HTTP Fetch(=Providerの意味論に一切依存せず、
   確認された既存Infrastructure(`RawSnapshotStore`)へそのまま渡すだけの
   コード)まで一律禁止する」ことまでは意図していなかった、という
   Main Claude側の解釈である。`data-source-researcher`自身の報告文は
   「アダプタ」を無限定に使っており、この解釈を明示的に是認したもの
   ではない。実際に生じている実害(未確認Field意味論が`DisclosureDocument`
   /PIT/Entity Registryへ混入すること)がStructural Test(`test_edinet_
   adapter_module_does_not_import_disclosures_normalize_or_view`)で
   構造的に防がれていることは事実だが、これは「推奨の文言を狭く解釈した
   ことの正当化」であって「推奨と矛盾しないことの証明」ではない、という
   Reviewerの指摘を正しいものとして記録する。今後、同種の状況
   (Onboarding Reportが「Adapterを書くな」と明確に述べた場合)では、
   Raw Fetchのみであっても実装に進む前に、この線引きの是非をユーザーへ
   明示的に確認することを今後の運用上の注意点とする(本Phaseでは
   実装後に気づいたため、事後にこの形で記録するに留める)。
2. [MEDIUM] pit-auditor Finding 1と同一の指摘(`list_type`の暗黙の既定値
   が`download_type`との一貫性を欠く)。両Reviewerが独立に同じ問題を
   検出したことは、この不整合が実際に目につきやすいものであったことの
   傍証と捉え、優先して対応した(下記)。
3. [LOW] `EDINET_API_KEY`がリポジトリルートの`.env.example`に追加されて
   いなかった(既存の`JQUANTS_API_KEY`等と並べる既存Discoverabilityの
   慣行から外れていた)。対応済み(下記)。
4. [LOW] Reviewer自身がRead-only Tool制限のため`git diff`を実行できず、
   `core`/`app.py`/`tests/`無変更の主張を`Grep`による代替確認に留めた、
   というReviewer側の制約の記録(Main Claude側でのFinding対応は不要、
   Main Claude自身が別途`git diff --stat`で確認済み)。

**対応**:
- `list_type`の既定値を削除(`download_type`と同じく必須Keyword-only
  引数化)。全呼び出し箇所(Test・`EDINET_LOCAL_VALIDATION_GUIDE.md`)を
  明示的な`list_type=2`指定に更新。新規Test
  (`test_fetch_documents_list_raw_requires_explicit_list_type`)追加。
- `_request()`の例外送出を`except`節の外側へ移動し、`__context__`が
  実際に`None`になることを確認するTestへ強化。
- `.env.example`へ`EDINET_API_KEY`エントリを追加(値取得元は
  `EDINET_SOURCE_ONBOARDING.md`/`EDINET_LOCAL_VALIDATION_GUIDE.md`参照
  で未確認である旨を明記)。
- 弱いTest2件(`known_limitations`文字列存在チェック、private属性への
  直接assert)を強化。
- `pit_available`がDocumentation専用でRuntime強制力を持たないことを
  明示するTestを新規追加。
- skeptic-reviewer Finding 1(「アダプタを書くな」推奨の文言と実装の
  乖離)は、コード変更ではなくこのDecisionへの明示的な記録という形で
  対応した(上記)。

再Reviewは実施していない(全Findingが局所的なTest強化・既定値削除・
例外Chain修正・Documentation追記で解消可能な性質であり、Severity上限
MEDIUMはいずれもField-level Semanticsの混入(このPhaseが最も警戒すべき
リスク)には至っていないため)。

**最終回帰確認**(全Finding対応後): `pytest`(Lab 384件・既存Screening
Tool 37件)・`ruff check`・`ruff format --check`・`mypy`(77ファイル)
いずれもclean。`git diff --stat -- core/ app.py tests/`で変更が無いことを
再確認済み。

### このDecisionでやらないこと

EDINET専用Normalizer・DocumentKind/Form Codeマッピング・Entity Mapping
の実値投入・Document Download本文の解析・XBRL/PDFパース・LLM要約・
Event抽出・Buy/Sell判断・Strategy変更・Backtest条件変更・Screening Tool
変更・TDnet(Phase4B-3)には着手していない。

## D0046 追記 — Phase4B-2: Local Real Data Validation結果の反映、正式実装

2026-08-17、ユーザーが`EDINET_LOCAL_VALIDATION_GUIDE.md`の手順に従い
ローカル環境から実際にEDINET API V2へ接続し、Documents List・Document
Downloadの実疎通・実Field構造を確認した(`EDINET_SOURCE_ONBOARDING.md`
「追記」参照)。以下、確認内容と、それに基づく実装変更を記録する。

### Confirmed By Official Spec(ユーザーがローカル環境で参照した公式仕様書)

**skeptic-reviewer Finding(このFinding自体への対応として本節末尾に追記)**:
「Confirmed By Official Spec」という区分は、D0043のLocal Real Data
Validation(実際のHTTP応答という再現可能な一次証拠)と同列に扱うには
確度が弱い — ユーザーが一度読んだ文書の記述の要約であり、この
Session/Repository自身が参照した仕様書の正確な版・URLを特定できていない
(`EDINET_SOURCE_ONBOARDING.md`が指摘した2024年7月版/2026年6月版のいずれか
不明)。特にDocument Downloadの`type`値は、実際にDownloadして観測したのは
`type=1`のみで、`type=2〜5`は仕様書の記述をそのまま反映したに過ぎない
(下記「Confirmed By Local Observation」との違いに注意)。誤った対応関係が
あっても、現在の成功判定(Content-Type Allowlist)はそれを検知できない。
`lib.disclosures.providers.edinet.EdinetDownloadType`のDocstring・
`build_edinet_dataset_descriptor()`の`known_limitations`へ、この区別を
明示した(`OBSERVED` vs `SPEC_CLAIM_ONLY`)。

- Document Downloadの`type`パラメータ: `1`=提出本文書及び監査報告書
  (ZIP、**OBSERVED**)、`2`=PDF、`3`=代替書面・添付文書(ZIP)、
  `4`=英文ファイル(ZIP)、`5`=CSV(ZIP)(`2`〜`5`は**SPEC_CLAIM_ONLY**、
  未Download確認)。ZIP成功時`Content-Type: application/octet-stream`、
  PDF成功時`Content-Type: application/pdf`、失敗時
  `Content-Type: application/json; charset=utf-8`。
- `withdrawalStatus`("0"=その他/"1"=取下書/"2"=取り下げられた書類)・
  `docInfoEditStatus`("0"=その他/"1"=財務局職員が修正した情報/"2"=修正
  された書類)・`disclosureStatus`("0"=その他/"1"=不開示開始情報/
  "2"=不開示中書類/"3"=不開示解除情報)・`legalStatus`("0"=閲覧期間満了等/
  "1"=縦覧中/"2"=延長期間中)の正式な列挙値。
- `submitDateTime`(提出日時)・`opeDateTime`(財務局職員による書類情報
  修正・不開示・磁気ディスク提出・紙面提出等の操作日時)・
  `processDateTime`(Documents List自体の更新日時、Document公開日時では
  ない)の区別。日時はJapan time。
- 「訂正」(提出者が新しい書類管理番号で訂正報告書を提出)と「書類情報
  修正」(財務局職員がHeader等を修正、書類管理番号は不変)は別概念。
  `parentDocID`の存在だけから`CORRECTS`を推論しない方針を維持。
- **過去日付のDocuments Listは日次更新され、縦覧期間満了・取下げ・書類
  情報修正により後から書き換わる**(最重要の発見、下記「Critical PIT
  Finding」参照)。

### Confirmed By Local Observation(実際に観測)

- `Subscription-Key`クエリパラメータ認証: 成功。
- Documents List: `date=2024-05-08&type=2` →
  `metadata.status="200"`・`metadata.message="OK"`・
  `metadata.resultset.count=239`。実Field一覧(`seqNumber`/`docID`/
  `edinetCode`/`secCode`/`JCN`/`filerName`/`fundCode`/`ordinanceCode`/
  `formCode`/`docTypeCode`/`periodStart`/`periodEnd`/`submitDateTime`/
  `docDescription`/`issuerEdinetCode`/`subjectEdinetCode`/
  `subsidiaryEdinetCode`/`currentReportReason`/`parentDocID`/
  `opeDateTime`/`withdrawalStatus`/`docInfoEditStatus`/
  `disclosureStatus`/`xbrlFlag`/`pdfFlag`/`attachDocFlag`/
  `englishDocFlag`/`csvFlag`/`legalStatus`)を確認。
- Document Download: `docID=S100TD9S`、`type=1` →
  `Content-Type: application/octet-stream`、`byte_length=16397`、
  `sha256=2515dd689d673c9dbd32148b5450fc34f0aa0ddd7ba8831f5e5c08067b2a4d1c`、
  magic bytes `50 4b 03 04`(ZIP)。公式仕様と一致。
- `secCode`実例: 7203(Toyota)で`"72030"`(5桁string)。
- `withdrawalStatus="0"`/`docInfoEditStatus="0"`/`disclosureStatus="0"`/
  `xbrlFlag="1"`/`pdfFlag="1"`/`attachDocFlag="0"`/`englishDocFlag="0"`/
  `csvFlag="1"`/`legalStatus="1"`等、いずれも文字列型であることを確認
  (Python truthinessの罠、`bool("0")==True`を再び回避する必要がある
  ことの直接的な確認)。
- `docID`のみ存在し他の多くのFieldがnullになったRecordを確認(縦覧期間
  満了・取下げ等)。
- 大量保有報告書で`filer(提出者) != issuer(発行会社)`の実例を確認。
- `docTypeCode`の実例(`"140"`=四半期報告書、`"135"`=確認書、
  `"180"`=臨時報告書、`"350"`=大量保有/変更報告、`"150"`=訂正四半期
  報告書、`"236"`=訂正内部統制報告書等)を、`docDescription`という
  Local観測時の説明文から間接的に確認。**ただしこれを根拠に
  `DocumentKind`へMappingすることはしない**(下記参照)。

### Critical Fix: HTTP 200 + `metadata.status`エラー表現の検知漏れ

Local Validation中、EDINET APIが認証失敗時(`StatusCode=401`相当)にも
HTTP 200を返し、実際のStatusを`metadata.status="401"`という形でJSON
Body内に埋め込むことが判明した。既存`EdinetAdapter`は
`requests.Response.raise_for_status()`(Transport層のHTTP 4xx/5xxのみ
検知)にしか依存しておらず、この種のApplication層エラーを検知できず、
Smoke Testが`SUCCESS`と誤表示していた。

**修正**: `fetch_documents_list_raw()`は(1) HTTP成功、(2) JSONとして
解釈可能、(3) `metadata.status == "200"`、(4) `results`がlistとして
存在、の4条件すべてを満たす場合のみ成功とし、いずれかを満たさない場合
`EdinetApiError`(新設、`DataSourceError`のサブクラス)を送出する。
`fetch_document_raw()`は(1) HTTP成功、(2) Content-Typeが
`{application/octet-stream, application/pdf}`のいずれか(Allowlist方式)、
の2条件を満たす場合のみ成功とし、`application/json`系Content-Typeは
エラーBodyとみなして`EdinetApiError`を送出、それ以外の未知Content-Type
もfail closedで拒否する。エラーメッセージには`metadata.status`/
`metadata.message`のみを含め、APIキーやRequest URLは含めない
(`_safe_error_message()`)。

### 実装スコープの拡張: Raw Fetchのみ → Normalizer実装

前回のD0046(本文冒頭)時点では、Field名・意味論が確認できなかったため
Normalizer実装を見送っていたが、上記のLocal Real Data Validationにより
確認できたField(§上記)についてのみ、`lib.disclosures.providers.
edinet_normalize`を新設して実装した。この際、以下の設計判断を行った:

**Provider-neutral Common Coreへは含めないEDINET固有情報**:
`DisclosureDocument`(Phase4B-1のProvider-neutral Schema)へEDINET固有の
Field名を持ち込まず、`EdinetDocumentMetadata`という別Dataclassへ保持し、
`document_internal_id`経由で対応付ける。理由: TDnet/Company IR接続時に
同じField名の衝突・混同を避けるため(Phase4B-1の原則をそのまま踏襲)。

**`market_public_at`/`provider_available_at`への自動反映はしない**:
`submitDateTime`が「提出日時」であることは公式仕様で確認したが、それが
市場が実際に知りえた時刻(Market Public)と一致する保証、あるいは
EDINET APIでの反映Timing(Provider Available)を示す保証はいずれも
未確認。`submitDateTime`のParse結果は`EdinetDocumentMetadata.
submitted_at`という別名で保持し、Common CoreのPIT Fieldは`None`/
`AvailabilityBasis.UNKNOWN`のまま残す。EDINET公式FAQで「開示とAPI反映
には通常1分程度の時間差があり解消される」との言及があるとのユーザー
情報提供があったが、この「1分」を機械的にhistorical provider_
available_atとして加算することは明示的に禁止する(D0043のOfficial FAQ
非機械的Anchor化の原則と同じ)。

**`document_kind`は常にUNKNOWN(このPhaseではMappingしない)**:
`docTypeCode`の意味はLocal観測時の`docDescription`という説明文から
間接的に読み取れたに過ぎず、公式別紙1(Form Code List)そのものは未確認。
Local Descriptionだけからの推測Mappingは、本Labが一貫して禁止している
Substring Heuristicと同じ危険性を持つ(「説明文にそれらしい文字列が
含まれるから」という理由でCodeの意味を決めることになる)。`doc_type_code`
はRaw値のまま`EdinetDocumentMetadata`へ保持し、将来公式Code Listが
確認できた時点で明示的Mapping Tableを追加する。

**`entity_id`は常にNone(Role-aware Entity Mappingは未実装)**:
`secCode`はFiler(提出者)の証券コードであり、大量保有報告書等では
`issuerEdinetCode`(発行会社)・`subjectEdinetCode`(公開買付対象)が
別に存在する(Local実データで`filer != issuer`を確認済み)。単一の
`entity_id`へ機械的に決め打ちすると誤ったRole混同を招くため、
`DisclosureDocument.entity_id`は常に`None`のままとし、Role別の識別子
(`filer_edinet_code`/`filer_sec_code`/`issuer_edinet_code`/
`subject_edinet_code`/`subsidiary_edinet_code`)は`EdinetDocumentMetadata`
の個別Fieldへ保持する。`lib.sources.entity_registry.
EntityIdentifierMapping.provider_identifiers`は元々`{"edinet": "E02166"}`
のような形を想定した汎用設計であり、正式なEntity Registry統合(実際の
Mapping登録)自体にコード変更は不要と判断したが、`secCode`形式が
J-Quantsの5桁ゼロパディング規約(D0039)と一致するかは別途確認が必要
なため、実際の値投入は将来Phaseへ据え置く。

**"0"/"1" Flag・Multi-state Lifecycle Statusの型安全なParse**:
`xbrlFlag`等5つのFlagは文字列`"0"`/`"1"`のみを明示的Literalとして受理し
(`bool("0")==True`という既知のPython truthinessの罠、D0043/D0045と
同じパターンをここでも回避)、`None`(欠損)は`None`のまま保持し`False`
へ変換しない。`withdrawalStatus`等4つのLifecycle Statusは、Booleanへ
落とさずTyped StrEnum(`EdinetWithdrawalStatus`等)として保持し、
未知の非null値は各EnumのUNKNOWNメンバーへfail closedする(警告ログ
付き)。**Fieldが欠損/null(`raw is None`)の場合は`None`を返し、
UNKNOWNメンバーとは区別する** — 「値が無いこと」と「値はあるが認識
できないこと」は異なる情報であり、混同しない(D0046 §13 Null
Semanticsの直接的な実装)。

### Critical PIT Finding: Historical List Is Mutable

**最重要の発見**。EDINET公式仕様では、過去分Documents Listは日次更新
され、過去の日付のFileも差し替えられる。閲覧期間満了・withdrawal・
non-disclosure・document information editによって、過去File Dateの
Record自体が後から更新される(例: 閲覧期間満了後、`docID`等以外がnull
へ更新される。取下げ後にも過去Recordが更新される)。

したがって、**`date=2024-05-08`を2026年に取得することは、2024-05-08
時点で実際に観測可能だったDocuments Listと同一である保証がない**。
これは通常のLook-ahead Bias(未来の情報が見えてしまう)とは異なる種類
のリスクであり、過去日付を指定して取得しているにもかかわらず、その
中身自体が「現在」の状態を反映してしまう。

現在取得したHistorical Listを使って「2024-05-08時点で市場が知っていた
EDINET universe」を完全再現できると主張することを明示的に禁止する。
Historical BacktestでのEDINET metadata利用には、(A) 当時取得・保存した
Immutable Snapshot、または(B) Historical Point-in-Time Snapshotを保証
するSourceが必要である。今後の運用では、日次/定期的にEDINET Documents
ListをRaw保存するForward Collection Architecture(継続的なSnapshot
蓄積)を検討できるが、このPhaseではSchedulerを実装しない。

この原則は`DISCLOSURE_ARCHITECTURE.md`「Historical List Is Mutable」
セクションへ、EDINETに限らずDisclosure Source全般に適用しうる一般原則
として記録した。

### Source Catalog更新

`build_edinet_dataset_descriptor()`の`implementation_status`を
`NOT_IMPLEMENTED`から`CONNECTED`へ更新した(実際に接続・Parseできる
ことを確認したため)。ただし`pit_available`は`False`のまま — 「取得
できる」ことと「PIT安全なAs-of Viewを提供できる」ことは別であり、後者
はまだ達成していない(`market_public_at`/`provider_available_at`は
依然`UNKNOWN`のまま)。

### Reviewer Findings(pit-auditor / skeptic-reviewer)

両Subagentを実運用した(§21で指定された重点項目に沿って)。

**pit-auditor**: `PIT AUDIT: CLEAN`。指定された6項目(Historical list
mutation、submitDateTime誤用、processDateTime誤用、Retroactive
withdrawal/nullified records、filer/issuer mapping、availability
fallback)すべてPASS、加えて今回のCritical Fix(HTTP 200 +
metadata.statusエラー検知)自体もTestが実際にその経路を演習している
ことをコード読解で確認(Tautologicalでない)。[LOW]1件: 既存(この
Round非対象)の`disclosure_document_to_evidence()`の`available_at =
market_public_at or retrieved_at`Fallbackは、将来EDINET Documentを
このEvidence変換経路へ直接(disclosures_as_of()を経由せず)投入した
場合にPIT-unsafeになりうるという既知の注意喚起(Phase4B-1から継続、
今回変更なし、対応不要)。

**skeptic-reviewer**: `PASS_WITH_CONCERNS`。[MEDIUM]2件、[LOW]2件、
[LOW/procedural]1件:
1. [MEDIUM]「Confirmed By Official Spec」の確度がD0043のLocal Real
   Data Validationと同列に扱うには弱く、特に`EdinetDownloadType`の
   `type=2〜5`は未Download確認のまま。**対応済み**(上記「Confirmed By
   Official Spec」節・`EdinetDownloadType`Docstring・Catalog
   `known_limitations`へOBSERVED/SPEC_CLAIM_ONLYの区別を明示)。
2. [MEDIUM] `test_edinet_pit_available_false_is_documentation_only_
   not_a_runtime_gate`のDocstringが「DisclosureDocument/EvidenceRecord
   を一切構築していない」という、`edinet_normalize.py`追加により事実と
   異なる説明をそのまま残していた。**対応済み**(Docstringを修正し、
   実際の保護機構(`AvailabilityBasis.UNKNOWN` + `disclosures_as_of()`
   のNoneタイムスタンプ除外)を明示する新規Test`test_edinet_pit_
   safety_comes_from_availability_basis_unknown_not_from_no_
   construction`を追加)。
3. [LOW] Catalogの`known_limitations`がValidationのSample Size(1日分・
   1文書のみ)を明示していなかった。**対応済み**(上記の通り追記)。
4. [LOW] `docDescription`欠損時のTitle Placeholder
   (`f"[EDINET docID=...: docDescription unavailable]"`)は、機械的に
   「合成された値」と判別できるStructural Signalを持たない(文字列の
   見た目のみ)。現時点でEDINET Documentを`disclosure_document_to_
   evidence()`等の実運用経路へ投入する呼び出し元は存在しないため、
   実害はまだ無い(skeptic-reviewer自身もSeverity LOW・将来のDesign
   Hygiene注意として位置づけ)。**対応**: コード変更はせず(呼び出し元が
   存在しない段階での構造追加は過剰実装と判断)、このDecisionへ既知の
   制約として明示的に記録するに留める。EDINET Documentを実際にEvidence
   Pipelineへ接続する将来Phaseで、このPlaceholder Titleを機械的に
   識別する必要が生じた場合は、Boolean Field(例: `title_is_
   placeholder`)の追加を検討すること。
5. [LOW/procedural] skeptic-reviewer自身はBash Toolを持たずgit diffを
   実行できなかった(内容Grepでの代替確認のみ)。Main Claude側で別途
   `git diff --stat -- core/ app.py tests/`を実行し空であることを確認
   済み(下記「最終回帰確認」)。

再Reviewは実施していない(全Finding対応がDocstring修正・known_
limitations追記・Test追加という局所的な変更で完結し、Field-level
Semantics自体への変更を伴わないため)。

### 最終回帰確認

(全Finding対応後): `pytest`(Lab 429件・既存Screening Tool 37件)・
`ruff check`・`ruff format --check`・`mypy`(78ファイル)いずれもclean。
`git diff --stat -- core/ app.py tests/`で変更が無いことを再確認済み。

### このDecisionでやらないこと

XBRL本文Parse・ZIP展開・財務抽出・PDF Parse・LLM本文解釈・大量保有分析・
Event Extraction・Buy/Sell判断・Strategy変更・Backtest条件変更・
Screening Tool変更・TDnet(Phase4B-3)には着手していない。

## D0046 追記2 — Phase4B-2: Document Download再取得の非決定性、Raw Artifact Identity != Document Content Identity

### A. Real Observation

同一`docID=S100TD9S`・同一`download_type=1`を2回Downloadしたところ:

- Outer ZIP SHA-256: OLD
  `2515dd689d673c9dbd32148b5450fc34f0aa0ddd7ba8831f5e5c08067b2a4d1c`、
  NEW `2a30a239deeb2beeb477443f645a2a6ea1202da813190491a507889a24d98db6`
  (Outer bytes identical = False)。
- ZIP内部比較: same member names = True、全member size一致、全member
  CRC一致、全member content SHA-256一致。
- 唯一の差: ZIP Member自体のTimestamp(OLD `2026-08-17 21:56:12` /
  NEW `2026-08-17 22:33:08`、全memberで同一Pattern)。

**原因は`OBSERVED_BEHAVIOR`として記録し、断定しない**(「EDINETが必ず
取得時刻をZIP Timestampとして再生成している」という未確認の説明を
公式仕様であるかのように書かない)。Confirmed Factは: 「same document
retrieval → outer ZIP bytes/hash changed → member contents unchanged
→ ZIP member timestamps changed」まで。

### B. Raw vs Canonical Hash設計

`lib.disclosures.providers.edinet.EdinetAdapter.fetch_document_raw()`の
Payload Fieldを`content_sha256`から`raw_retrieval_hash`へRename した
(意味を正確に表す名前へ変更、「今回のRetrievalで実際に返ってきたRaw
bytesそのもの」のHashであり、Document Content Identityではないことを
名前自体で示す)。

新設`lib.disclosures.providers.edinet_zip.compute_canonical_zip_content_hash()`:
ZIP Container Metadata(Timestamp・圧縮方式・Member順序)を除外し、
各Member(Directory Entryを除く)の`filename`・`byte length`・
`SHA-256(member raw content)`をfilenameでSortしてDeterministicに
直列化し、その全体のSHA-256を計算する。ZIP展開先へのDisk書き出しは
行わない(メモリ上でのみ読み取る)。

**A. raw_retrieval_hash**(`EdinetAdapter`が計算): Provenance・Snapshot
Integrity・「このRetrievalで実際に取得したArtifactそのもの」の識別に
使う。同じdocIDでもRetrievalごとに変わりうる。

**B. canonical_content_hash**(`edinet_zip`が計算、呼び出し側が必要な
時に別途実行): 実Document Content Identity比較に使う。Container
Metadataに依存しない。

### C. Duplicate Semantics

`lib.disclosures.model.DuplicateRelationKind`(Phase4B-1のCommon Core、
Documents ListのJSON行全体Hashを対象とする既存機能)は**このPhaseでは
変更しない**(既存Common Coreを壊さない最小変更を優先する、ユーザー
指示通り)。Outer ZIP Hash不一致は「Document内容が変わった」ことを
意味せず、Outer ZIP Hash一致は「同じRetrieval Bytes」を、Canonical
Content Hash一致は「同じ抽出済みMember内容」を意味する、という3種類の
判定を明確に区別する。将来、Container形式のAttachmentに対する正式な
Dedup/Relationship Modelingが必要になった時点で、
`EXACT_RAW_ARTIFACT_DUPLICATE`/`EXACT_CANONICAL_CONTENT_DUPLICATE`の
ような概念分離を検討する(このPhaseでは導入しない)。

### D. Snapshot Behavior

`RawSnapshotStore`は既存のAppend-only設計(同一`snapshot_id`への上書き
拒否)をそのまま踏襲する — 新規コードは追加していない。同一docIDを
複数回Downloadして保存する場合は、`snapshot_id`にRetrieval時刻・連番を
含めることで別Artifactとして共存させる設計とし、`EDINET_LOCAL_
VALIDATION_GUIDE.md`のStep Dへその慣習を追記した。Canonical Content
Hashが一致する場合の`CONTENT_UNCHANGED`的なDerived Observationは、
このPhaseでは実装しない(Lifecycle/Event Inferenceを過度に増やさない、
ユーザー指示通り)。

### E. PIT / Revision Implication

Outer Raw Hashの変化だけで「Documentが訂正・改版・変更された」と判定
することを明示的に禁止する(`edinet_zip.py`が`DocumentRelationship`/
`DuplicateRelationKind`のいずれもImportしないことを構造Testで確認、
`test_edinet_zip_module_never_constructs_document_relationship`)。
今回の観測(Outer変化・Canonical不変)自体は、`document content change
evidence = NONE`として扱う(Canonical Content Hashが一致している限り、
内容変更の証拠は無い)。

### F. Safety(Canonical Hash生成時)

ZIP展開先へのDisk書き出しをしない(メモリ上のみ)、Path Traversal対策
(絶対Path・`..`セグメントをFail Closed)、Symlink等の特殊Entryを
Fail Closed、重複Filenameを明示的にFail Closed、Malformed ZIPを
Fail Closed、暗号化ZIP(General Purpose Bit Flag bit 0)をFail Closed。
HTML/XML/XBRL内部のWhitespace・Encoding・属性順序等のSemantic
Normalizationは一切行わない(Member Raw Bytesが異なればCanonical
Content Hashも異なる。意味的同一性判定は将来Phase)。

### G. Tests

`13_tests/test_edinet_zip_canonicalize.py`(18件): Local Observationの
直接再現(同一Member内容・異なるZIP Timestamp → Outer異なりCanonical
一致)、Member Content/Filename変更・追加・削除でCanonical Hashが変わる
こと、Member順序のみ変更・圧縮方式のみ変更ではCanonical Hashが変わら
ないこと、Malformed/重複Filename/Path Traversal/Symlink/暗号化ZIPが
それぞれFail Closedすること、Directory Entry除外、Offline再現性
(Pure Function)、Raw Bytes不変性、`DocumentRelationship`/
`DuplicateRelationKind`を一切Importしないことの構造確認。

### Reviewer Findings(pit-auditor / skeptic-reviewer)

両Subagentを、ユーザー指定の重点項目(同一docID再取得によるSnapshot
上書き・後続Retrievalによる過去Evidence書き換え・Raw Hashの訂正判定
流用/Canonicalizationによる実変更の隠蔽/安全でないZIP展開/Outer Hash
不一致=訂正という思い込み/都合の良いSynthetic Fixture)に沿って実運用
した。

**pit-auditor**: `PIT AUDIT: 2 FINDINGS`(最高Severity LOW)。指定3項目
(同一docID再取得によるSnapshot上書き、後続Retrievalによる過去Evidence
書き換え、Raw Hashの訂正判定流用)すべて実害無しと確認、加えて
`compute_canonical_zip_content_hash()`のOrder非依存性・Content感応性・
各Safety Check(Path Traversal/Symlink/暗号化/重複Filename/Malformed)が
Tautologicalでない実Fixtureで演習されていることも確認。
[LOW]1件: 「`DocumentRelationship`/`DuplicateRelationKind`を一切構築
しない」ことの構造Testが`edinet_zip.py`のみを対象としており、実際に
`raw_retrieval_hash`を所有する`edinet.py`自身・`edinet_normalize.py`は
対象外だった(Grepによる独立確認では現状漏れは無し)。**対応済み**
(下記)。[LOW]1件: 構造Testが文字列一致であり厳密なAST解析ではない
(現実的なEvasionリスクは低いとpit-auditor自身も評価、対応不要と判断)。

**skeptic-reviewer**: `PASS_WITH_CONCERNS`。[MEDIUM]3件、[LOW]1件、
[PASS]複数:
1. [MEDIUM] `_is_unsafe_member_name()`のPath Traversal対策がPOSIX形式
   (先頭`/`・`..`セグメント)のみを検知し、Windows Drive Letter絶対Path
   (`C:\...`)を検知できていなかった(Diskへ展開しない設計のため現在の
   実害は無いが、Docstring/DECISIONS.mdの「絶対Pathを拒否」という主張と
   実装が一致していなかった)。**対応済み**(下記)。
2. [MEDIUM] 展開後サイズの上限(Zip Bomb対策)が存在せず、「Safety」
   節の記述が完全な脅威網羅であるかのように読める一方、実際には
   メモリ枯渇への対策が欠けていた。**対応済み**(下記)。
3. [MEDIUM/LOW] `DISCLOSURE_ARCHITECTURE.md`の「それは単にRetrieval
   ごとのContainer側の差異である可能性が高く」という一文が、1件の
   観測から一般的な確率を主張しており、ユーザー自身の「原因を断定
   しない」という指示の精神からわずかに逸脱していた。**対応済み**
   (下記)。
4. [MEDIUM/LOW] 18件のTestはすべてSynthetic Fixture(`zipfile`モジュール
   で1から構築)であり、実際の観測されたOLD/NEW ZIP bytesに対して
   `compute_canonical_zip_content_hash()`を実行した結果(実Canonical
   Hash値)は記録されていない(実Bytes自体は§16の方針により保存して
   いないため、当然そのものは再現できない)。**対応**: 今回のRound
   ではコード変更・数値の捏造はせず、次回ユーザーが再度Local
   ValidationでEDINET Document Downloadを行う機会があれば、`compute_
   canonical_zip_content_hash()`を実際のBytesに対して実行し、結果の
   Hex Digestを(Byte列自体は保存せず)記録することを今後のFollow-up
   として明示する(このDecisionへの新規追記、コード変更は伴わない)。
5. [LOW] Serialization Scheme(`\x00`区切り)自体のCollision耐性は
   Reviewer自身が独立に追跡し、実際にはCollisionが起こりえないことを
   確認(Filename中の`\x00`はSafety Checkで既に拒否されているため)。
   ただし改行文字(`\n`/`\r`)はFilenameとして許容されたままだった
   (Collisionには寄与しないが、Hygiene上望ましくない)。**対応済み**
   (下記、Path Traversal対策と合わせて拒否)。
6. [PASS] Directory Entry除外・Member順序非依存・圧縮方式非依存・
   `core`/`app.py`/`tests/`無変更・`DuplicateRelationKind`無変更、
   いずれも確認。

**対応**:
- `_is_unsafe_member_name()`へWindows Drive Letter絶対Path検知
  (正規表現`^[A-Za-z]:[/\\]`)を追加。
- 改行文字(`\n`/`\r`)を含むFilenameもfail closedへ追加。
- 展開後サイズの上限(Member単体200MB・累計500MB、公式仕様上の上限は
  未確認のため安全側の暫定値と明記)を追加し、`zf.read()`を呼ぶ前に
  宣言サイズを検査してZip Bombをfail closedする設計にした。
- `DISCLOSURE_ARCHITECTURE.md`の該当箇所を、1件の観測から一般的確率を
  主張しない表現へ修正(「Canonical Hashを使うべき」という規範自体は
  論理的必然として維持しつつ、原因についての推測を含めない)。
- 新規Test6件追加: Windows Drive Letter絶対Path・改行含みFilename・
  裸の`..`Filenameのfail closed確認、Member単体/累計サイズ上限超過の
  fail closed確認、上限内であれば正常処理される確認、`edinet.py`/
  `edinet_normalize.py`を対象とした`DocumentRelationship`/
  `DuplicateRelationKind`非構築の構造確認(pit-auditor Finding対応)。

再Reviewは実施していない(全Findingが局所的なSafety Check追加・Test
追加・Documentation表現修正で完結し、Canonicalizationの基本設計
(Sort-by-filename・Content-hash直列化)自体には変更が無いため)。

### 最終回帰確認

(全Finding対応後): `pytest`(Lab 452件・既存Screening Tool 37件)・
`ruff check`・`ruff format --check`・`mypy`(79ファイル)いずれもclean。
`git diff --stat -- core/ app.py tests/`で変更が無いことを再確認済み。

### このDecisionでやらないこと

XBRL/PDF/HTML本文の意味解析・Semantic Normalization・`CONTENT_
UNCHANGED`等のDerived Event生成・`DuplicateRelationKind`のEnum拡張・
`DocumentRelationship`の自動生成・Buy/Sell判断・Strategy変更・
Backtest条件変更・Screening Tool変更・TDnet(Phase4B-3)には着手して
いない。

## D0047 — Phase4B-3: J-Quants TDnet Disclosure Integration(Onboarding調査が二重にブロック、Adapter/Normalizerは未実装のまま停止)

### §1 Source Onboarding調査: EDINET初回Round(D0046)よりさらに深刻なブロック

`data-source-researcher` Subagentによる、J-Quants API V2のTDnet/適時開示
情報Add-onに関する公式仕様調査を実施した。**結果はEDINET初回Roundより
一段severe**:

- 本セッションから`jpx-jquants.com`・`jpx.gitbook.io`のいずれへも一切
  接続できず(`WebFetch`は`EGRESS_BLOCKED`)、得られた情報はすべて
  `WebSearch`の合成Snippetのみに基づく`SEARCH-SNIPPET-DERIVED
  (UNVERIFIED)`だった。
- **Main Claude自身によるcurlでの独立検証**(Subagent報告を鵜呑みに
  しない、D0046と同じ方針): `curl https://jpx-jquants.com/...`および
  `curl https://jpx.gitbook.io/...`はいずれも`CONNECT tunnel failed,
  response 403`。EDINET(FSA)と同種のEgressブロックが、J-Quants
  ドキュメント側にも及んでいることを確認。
- タスク上**最重要の2項目**がいずれも裏付けゼロだった:
  1. `DiscStatus`/`RevNo`の訂正・削除意味論(「Title訂正が反映され
     ない」「削除された開示も返り続ける」「`DiscStatus`は常にnull」
     「`RevNo`は常に1」という報告があるが、いずれも一次資料での
     確認が取れていない)。
  2. `DiscDate`/`DiscTime`が`market_public_at`として使える意味論を
     持つかどうか。
- **新たに判明したリスク**: WebSearch結果が「J-Quants API」(個人向け、
  今回の対象)と「J-Quants Pro」(法人向け、無関係な別契約・別Document
  Tree)を混同していた可能性がある。これにより、候補として得られた
  Endpoint名(`/v2/td/list`・`/v2/td/files`・`/v2/td/bulk`)自体が
  どちらの製品に属するかすら確定できない。`data-source-researcher`の
  検索Queryが調査対象のField/Endpoint名自体を含んでいたため、返って
  きた「確認」がQuery自体のEchoに過ぎない可能性がある(確認バイアス
  リスクとして明示的に記録)。

詳細は`Japanese_Equity_Lab/TDNET_SOURCE_ONBOARDING.md`に、EDINET版と
同じConfirmed-by-Official-Spec/Confirmed-by-Local-Observation/Unknown
の区分で記録した(Confirmedに昇格した項目は実質ゼロ、Bottom Lineで
「この報告書をTDnet Adapter/Normalizer実装の根拠として使用すべきで
ない」と明記)。

### §2 実装スコープの決定: EDINET初回Roundよりさらに保守的

上記の複合的な不確実性(公式資料アクセス不可 + 最重要2項目の裏付け
ゼロ + 製品帰属不明)を踏まえ、`data-source-researcher`自身の明示的な
推奨に従い、**Phase4B-3では`lib/disclosures/providers/tdnet.py`
(Adapter/Normalizer)を一切実装しない**ことを決定した。

これはEDINET初回Round(D0046)の判断よりさらに保守的である。EDINET
初回RoundではField名の裏付けは弱いながらも複数の断片的な情報源が
存在し、Raw HTTP Fetch専用の`EdinetAdapter`(Field Mappingを一切
行わない)を実装できた。今回のTDnetでは、それを上回る不確実性
(タスク上最重要項目の裏付けがゼロ、かつEndpoint名の製品帰属自体が
不確実)に直面したため、Raw Fetch用のコードさえ書かないという判断を
下した。**未確認のProvider仕様を推測で埋めない**という本Lab全体の
原則(ルートCLAUDE.md・Japanese_Equity_Lab/CLAUDE.md共通)を、EDINET
より厳格な状況へ厳格に適用した結果であり、Phase4B-3の進め方を
機械的にEDINETの前例通りに反復したわけではない。

このPhaseで実装したのは以下の3点のみ:

1. `lib.disclosures.catalog.build_tdnet_dataset_descriptor()`:
   `implementation_status=NOT_IMPLEMENTED`・`pit_available=False`で
   Source Catalogへ登録。`known_limitations`に上記の未確認項目を
   具体名で記録(`DiscStatus`/`DiscDate`/`DiscTime`等)。
2. `lib.disclosures.providers.tdnet_cursor.TdnetRetrievalCursorState`:
   将来Adapterを実装する際に「CursorをDocument Timestampと混同
   しない」設計を先に固定するための、純粋なArchitecture骨格(実
   Endpoint呼び出しは一切行わない)。`DisclosureDocument`/
   `AvailabilityBasis`のいずれもImportしないことを構造Testで確認。
3. `TDNET_ARCHITECTURE.md`: 実装前に固定しておくべき設計原則の文書化
   (下記§3参照、Field名の推測は一切含まない)。

### §3 ユーザー追加指示(Safety Corrections)の統合

Phase4B-3本体の指示の途中で、以下8点の追加Safety Correctionsが提示され、
すべて`TDNET_ARCHITECTURE.md`へ反映した:

- **三層分離**: `publishing_entity`(発行体)/`disclosure_system`
  (TDnet、Venue)/`delivery_provider`(J-Quants API)。D0042の
  Origin/Delivery分離をさらに1段細分化したもの。J-Quantsが観測した
  状態を、TDnet Venue上の現在の権威ある状態と同一視することを明示的に
  禁止(`DISCLOSURE_ARCHITECTURE.md`へも一般原則として追記)。EDINETの
  ように`disclosure_system`(Venue)と`delivery_provider`(配信経路)が
  同一主体(FSA)である場合は、この2つのみがcollapseして引き続き2層
  (`originating_source=delivery_provider="EDINET"`)のままで良い —
  ただし`publishing_entity`(上場会社自身、`entity_id`)は常に別軸の
  ままであり(EDINETでも`entity_id`は未解決のまま、D0046)、2層への
  収束は発行体識別の解決を意味しない。この一般原則は現時点でTDnetという
  単一の未確認事例のみに基づくため、別Sourceでの検証を待って一般性を
  再確認する必要がある(pit-auditor Finding対応、下記§5参照)。
- **Provider宣言Schema vs 現在の実装挙動**: `DiscStatus`/`RevNo`等に
  ついて、公式仕様が定義する値の範囲(Schema)と、実際に観測される
  Runtime挙動(Current Implementation Behavior)を別々に文書化する
  方針。将来Normalizer実装時は`provider_schema_version`/
  `normalizer_version`/`observed_behavior_documented_at`で
  Schema Evolutionを追跡し、Providerの実装が将来変わっても過去の
  正規化済みRecordをSilentに遡及的再解釈しない。
- **Historical Market Time vs Historical Provider Time**の再確認
  (D0043/D0045からの継続): 今日取得したBulk/List Dataから過去の
  `provider_available_at`を復元することを禁止。
- **CursorはRetrieval Stateのまま**: Timestampのいずれでもなく、
  Decodeできたとしてもそこから可用性Timestampを推測しない。
  `pagination_key`とも別概念として扱う。
- **Ephemeral File URL Safety**: `/td/files`・`/td/bulk`のDownload
  URLを`canonical_source_locator`/`permanent_attachment_url`として
  長期保存しない。長期Provenanceの中心はURLではなくdiscNo相当識別子・
  Role・Provider名・`retrieved_at`・Raw Hash・Snapshot Referenceとする。
  Offline ReplayはURL無しで成立する設計を継続する(D0042 Offline原則)。
- **Document Classification != Event Interpretation**の再確認
  (Phase4B-1の「Document != Event != Claim」原則の継続): `DiscItems`
  からRevision方向・Catalog極性・BUY/SELLをこのPhaseでは一切生成
  しない。
- **Real Validation Completion基準**(10項目チェックリスト、
  `TDNET_ARCHITECTURE.md` §7): 将来Add-onが利用可能と確認できた
  場合のみ適用する、`COMPLETE`への昇格条件。
- Reviewer(`pit-auditor`/`skeptic-reviewer`)の追加Focus項目
  (三層混同・Provider挙動の遡及的再解釈・Cursorの誤用・Ephemeral
  URLの永続化・Event方向の早期生成等)を、次回Reviewer Pass実施時の
  観点として記録(実装コード自体が存在しないため、今回のReviewer
  Passでは「未実装であることの妥当性」の確認が中心になる)。

### §4 Source Catalog / Cost・Plan Dependency

`cost_or_plan_dependency`は「J-Quants LightプランへのAdd-on、月額
11,000円[税込]」というSearch-Snippet由来の未確認情報として記録した
上で、**Current Userがこのアドオンを契約済みとは仮定しない**ことを
明記した(ユーザー指示§26「Do NOT Require Purchase」: Phase4B-3を
進めるためにユーザーへ契約を要求しない)。Add-on契約の要否・金額の
確定は今回のDecisionの対象外。

### §5 Reviewer Findings(pit-auditor / skeptic-reviewer)

`pit-auditor`・`skeptic-reviewer`(いずれもRead-only、コード自体は
変更しない)へ、Catalog登録・Cursor Provenance骨格・新規/更新済み
Documentation一式(実装コードが存在しないため、「未実装であることの
妥当性」自体の確認が中心)のReviewを依頼した。

**pit-auditor(5件、最高でMEDIUM/HIGH)**:

1. [MEDIUM] `test_tdnet_cursor_module_never_imports_disclosure_document_
   or_availability_basis`の禁止Import検知が単純な部分文字列一致であり、
   `from lib.disclosures import model`のような別の書き方や
   `importlib.import_module()`経由の動的Importを見逃す(現時点で実際の
   違反は無いが、Test自体の堅牢性が不足)。**対応済み**(下記)。
2. [MEDIUM/HIGH] `DISCLOSURE_ARCHITECTURE.md`/このDecision(§3)の
   三層分離説明が、「発行体自身が同時にDelivery Providerでもある」と
   いう誤った表現でEDINETの2層収束を説明しており、`publishing_entity`
   (発行体)と`disclosure_system`/`delivery_provider`を概念的に
   混同していた(EDINETの`entity_id`は実際には未解決[D0046]のまま
   であり、2層への収束は発行体解決を意味しない)。**対応済み**
   (`DISCLOSURE_ARCHITECTURE.md`該当箇所・本Decision §3いずれも
   修正、下記参照)。
3. [MEDIUM] `TdnetRetrievalCursorState.query_date`が、`cursor_value`/
   `previous_cursor`と同水準の「Timestampとして誤用しない」明示的
   警告を欠いていた(`date`型を持つ唯一のFieldであり、将来
   「その日Retrievalされた全Documentの`market_public_at`の代替」
   として誤用される具体的リスクがある)。**対応済み**(下記)。
4. [LOW/MEDIUM] `pit_available=False`/`NOT_IMPLEMENTED`は`SourceCatalog.
   find()`のFilter条件として一切使われておらず(Test以外での参照は
   ゼロ)、Metadata止まりで構造的な強制力が無い。ただしこれはEDINET
   Descriptorにも共通する既存の設計上のGapであり、D0047固有の新規
   問題ではないため今回は変更しない(将来、`SourceCatalog`利用側の
   Orchestrationコードが実装される時点で別途対応)。
5. [LOW] `AvailabilityBasis.INFERRED`の「15:00以降翌営業日扱い」という
   例示(`DATA_SOURCE_ARCHITECTURE.md`のTDnet行)は、`lib/evidence/
   model.py`の既存Docstringに既にある一般的な例示であり本Decisionで
   新規に主張したものではないが、`TDNET_SOURCE_ONBOARDING.md` §7の
   `DiscDate`/`DiscTime`裏付けがゼロであることと併記が薄いと誤解を
   招きうる。将来Adapter実装時に、この15:00 Ruleを未確認のまま
   `INFERRED` Basisへ暗黙に採用しないことを確認する(このRoundでは
   コード変更なし、既に`(未検証)`と明記済みのため追加対応は見送り)。

**skeptic-reviewer(PASS_WITH_CONCERNS、4件)**:

1. [MEDIUM] `TDNET_LOCAL_VALIDATION_GUIDE.md` §Eの最小Raw Probeが、
   `Authorization: Bearer`ヘッダを未確認のまま既定値として使用して
   おり、既に確認済みのJ-Quants V2 Core APIの実際の認証方式
   (`x-api-key`ヘッダ、`lib/data_sources/jquants.py`)と異なっていた。
   これにより、ヘッダ形式の誤りによる401/403を「Add-on未契約」と
   誤解する具体的なリスクがあった。**対応済み**(下記)。
2. [LOW] `test_tdnet_notes_do_not_claim_any_adapter_code_exists`が
   `descriptor.notes`内の文字列存在確認のみ(Tautologicalに近い)で、
   実際に`tdnet.py`が存在しないことを構造的に確認していなかった。
   **対応済み**(下記)。
3. [LOW] 三層分離を「一般原則」と呼ぶ根拠が、実質的にTDnet(未確認)
   というN=1の事例のみに基づいていた。**対応済み**(上記pit-auditor
   Finding 2の修正と合わせて、この限界を明記する一文を追加)。
4. [LOW] `test_tdnet_authority_class_is_primary_official_but_not_used_
   as_truth_score`がDescriptor自身のHardcoded値を再主張するに留まる
   構造的限界を持つ(EDINET側の同種Testにも共通する既存の限界であり、
   D0047固有の新規劣化ではないため変更しない)。

**対応**:

- `test_tdnet_cursor.py`の禁止Import検知Testを`ast`ベースの解析
  (`ImportFrom`/`Import`ノードを`module`・`names[].name`両方について
  検査)へ書き換え、`from lib.disclosures import model`のような分割
  記法も検知できるようにした。
- `tdnet_cursor.py`の`query_date`Field Docstringへ、`market_public_at`
  の代替として下流へ伝播させてはならないという明示的な警告を追加した。
- `DISCLOSURE_ARCHITECTURE.md`・本Decision §3の三層分離説明を、
  「`disclosure_system`と`delivery_provider`のみがCollapseする」
  という正確な表現へ修正し、`publishing_entity`/`entity_id`が常に
  別軸のまま残ること、この一般原則が現時点でTDnetというN=1の未確認
  事例のみに基づくことを明記した。
- `TDNET_LOCAL_VALIDATION_GUIDE.md` §Cへ認証方式確認項目を追加し、
  §Eの認証ヘッダ推測(既存確認済みの`x-api-key`パターンとの関係)を
  明示するコメントを追加した。
- `test_tdnet_catalog.py`の`test_tdnet_notes_do_not_claim_any_
  adapter_code_exists`を、`Path`で実際に`lib/disclosures/providers/
  tdnet.py`が存在しないことを直接確認する構造的Testへ強化した(文字列
  存在確認のみのTautologyから脱却)。

再Reviewは実施していない(全FindingがDocumentation表現修正・Test
堅牢性強化・Docstring追記で完結し、実装コード自体が存在しないため
Architecture上の新規リスクは無いと判断)。

### 最終回帰確認

`pytest`(Lab 462件・既存Screening Tool 37件)・`ruff check`・`mypy`
(TDnet関連2ファイル)いずれもclean。`git status`/`git diff --stat --
core/ app.py tests/`で変更が無いことを再確認済み(空Diff)。

### Completion Status

`CODE_COMPLETE_AWAITING_ADDON_LOCAL_VALIDATION`。以下の両方が確認
できるまで`COMPLETE`へは昇格しない:

1. J-Quants TDnet Add-onへの契約状況(未確認、契約を前提にしない)。
2. `TDNET_SOURCE_ONBOARDING.md`の最重要2項目(訂正/削除/`DiscStatus`/
   `RevNo`意味論、`DiscDate`/`DiscTime`のPIT意味論)の公式資料による
   確認、および製品帰属(J-Quants API vs J-Quants Pro)の確定。

`TDNET_LOCAL_VALIDATION_GUIDE.md`にユーザーのローカル環境から上記を
確認するための手順(仕様書の直接確認を最優先、Add-on契約済みの場合の
み最小限のRaw Probeを実行)を用意した。

### このDecisionでやらないこと

`lib/disclosures/providers/tdnet.py`(Adapter/Normalizer)の実装・
Field Mapping・DocumentKind/DiscItems Mapping・Entity Registry統合・
Forward Collection Scheduler・Company IR(Phase4B-4)・本文の意味解析・
Event抽出・Buy/Sell判断・Strategy/Backtest変更・Screening Tool変更
には着手していない。

## D0048 — Phase4B-3再開: EXTERNAL_OFFICIAL_SPEC_VERIFICATIONに基づくTDnet Adapter/Normalizer実装

### §1 経緯: D0047のBlockedを解消したユーザー申告

D0047で記録した通り、Phase4B-3のSource Onboarding調査(`TDNET_SOURCE_
ONBOARDING.md`)は本セッションから`jpx-jquants.com`・`jpx.gitbook.io`
いずれへも接続できず、タスク上最重要の2項目(`DiscStatus`/`RevNo`の
訂正・削除意味論、`DiscDate`/`DiscTime`のPIT意味論)いずれも裏付け
ゼロのまま、`lib/disclosures/providers/tdnet.py`を実装せずCatalog登録
(`NOT_IMPLEMENTED`)・Cursor Provenance骨格・設計原則文書のみで停止した。

その後、ユーザーから以下の申告があった: 「本セッションではjpx-jquants.
comへの接続が403でSource Onboardingを完了できなかったが、別のWeb-access
環境から2026-08-17時点のJ-Quants/JPX公式ページを直接確認した」として、
D0047で未確認だった項目の多くについて具体的な内容(Field名・Endpoint
仕様・現在の実装挙動)が提示された。

**Provenance(最重要)**: ユーザー自身がこの申告を、Claude自身がWebで
確認した事実として記録せず、明示的に`USER_SUPPLIED_OFFICIAL_
VERIFICATION`/`EXTERNAL_OFFICIAL_SPEC_VERIFICATION`としてProvenanceを
明示するよう指示した。この指示は本Lab全体の原則(「未確認のSource仕様を
推測で埋めない」「実際の外部Field名・意味論を推測・仮定しない」)と
完全に整合するため、そのまま厳格に適用した:

- 申告内容はすべて`EXTERNAL_OFFICIAL_SPEC_VERIFICATION`
  (`USER_SUPPLIED_OFFICIAL_VERIFICATION`と同義)としてProvenance Tag
  付けし、コード(`tdnet.py`/`tdnet_normalize.py`)・Docstring・
  `TDNET_SOURCE_ONBOARDING.md`・本Decisionのすべてに明記した。
- **Claude自身がこのSession内で一次資料をFetchして確認したものでは
  ない**ことを、既存のEDINET/J-Quants Core APIの確度分類(実データで
  疎通確認済み)とは明確に区別して記録した。
- **真の意味でのLocal Real Data Validation**(実際にAdd-on契約済みの
  API Keyで`/v2/td/list`等を呼び出し、Response実物を観測すること)は
  まだ行われていない。この申告を実装の根拠として採用しても、それだけで
  Phase4B-3を`COMPLETE`とはしない(下記§7参照)。

### §2 ユーザー申告の内容(要約、詳細は`TDNET_SOURCE_ONBOARDING.md`
「EXTERNAL_OFFICIAL_SPEC_VERIFICATION」セクション参照)

1. **Product Identity**: 対象は「J-Quants API」(個人向け)の「TDnet/
   Company Disclosure Timely Disclosure Add-on」であり、J-Quants Pro
   ではない(D0047で指摘した製品混同リスクがこの方向で解消)。JPX
   2026-05-18提供開始、Lightプラン以上、月額11,000円(税込)。
2. **`GET /v2/td/list`**: `x-api-key`認証。Response Field: `DiscNo`/
   `Code`/`Name`/`DiscDate`/`DiscTime`/`Title`/`DiscStatus`/`RevNo`/
   `DiscItems`/`Docs`/`cursor`/`pagination_key`。現在の実装挙動として
   Title訂正が反映されない・削除済み開示も返り続ける・`DiscStatus`は
   常にnull・`RevNo`は常に1(タスク上最重要項目)。Provider宣言Schema
   意味論としては`DiscStatus`(null=新規/`revision`=訂正/`delete`=
   削除)・`RevNo`(1〜99)が別途定義されており、**現在の実装挙動と
   Schema宣言意味論を混同しないこと**が明示された。開示File自体が
   訂正された場合は新しい`DiscNo`が発行され独立した新規Recordとして
   扱われる(既存`DiscNo`が更新されるわけではない)。
3. **Query Semantics**: `date`または`code`必須。`code`+`from`+`to`で
   期間クエリ。4桁Codeへの末尾ゼロパディング(既存D0036パターンと一致)。
4. **Cursor/Pagination**: `cursor`(当日差分)と`pagination_key`
   (Pagination)は同時指定不可。`cursor`をTimestampとして解釈しない。
5. **`GET /v2/td/files`**: `discNo`必須、`docs`(`g`/`s`/`x`)任意。
   Download URLは15分で失効。
6. **`GET /v2/td/bulk`**: `lastUpdated`/`url`を返す、gzip CSV、過去5年、
   URL15分失効、`lastUpdated`はDisclosure Timeではない。
7. **TDnet Market Public Time(PIT上最重要)**: TDnet開示Timeと適時開示
   情報閲覧サービスでの公衆縦覧可能時刻が同時であることをJPX公式TDnet
   Documentationが確認しているという申告に基づき、`DiscDate`+
   `DiscTime`(Asia/Tokyo)を`market_public_at`(`AvailabilityBasis.
   EXACT`)として使用できるとした。ただし`market_public_at` !=
   `provider_available_at`であることは明示的に維持され、Fallbackは
   引き続き禁止。
8. **Rate Limit**: 100リクエスト/分(通常Plan Rate Limitとは独立)。

### §3 実装スコープ

上記を根拠に、以下を新規実装した:

- `lib.disclosures.providers.tdnet.TdnetAdapter`: `fetch_documents_
  list_raw()`(`/v2/td/list`、date/code XOR必須・cursor/pagination_key
  同時指定禁止をコードレベルでfail closed検証)・`fetch_files_raw()`
  (`/v2/td/files`)・`fetch_bulk_raw()`(`/v2/td/bulk`、Metadata取得の
  みでFile本体はDownloadしない)。`x-api-key`(`JQUANTS_API_KEY`を再利用)。
  429時は`Retry-After`Headerを尊重してBack off(最大3回)、それ以外の
  HTTPエラーはTransport層(`raise_for_status()`)のみに依拠する
  (EDINETのようなHTTP-200-masks-error Patternの有無はTDnet Add-onに
  ついて未確認のため、確認されていないError Envelope形状を推測で
  コード化しない、`TdnetApiError`のDocstring参照)。
- `lib.disclosures.providers.tdnet_normalize`: `parse_tdnet_documents_
  list_payload()`(`DisclosureDocument`+`TdnetDocumentMetadata`ペアへ
  変換)。`TdnetDiscStatus`(Schema宣言値のみをParse、現在の実装挙動
  [常にnull]をLifecycle判定へ使わない)・`RevNo`(単なるRaw値保持、
  Revision回数のEvidenceとして解釈しない)・`entity_id`(既存
  `normalize_provider_code_to_internal`を再利用、失敗時は推測せず
  `None`へfail closed)・`market_public_at`(`DiscDate`+`DiscTime`から
  `EXACT` Basis、`lib.fundamentals.normalize._build_market_public_at`
  と同じ設計)・`provider_available_at`(常に`UNKNOWN`、Fallbackしない)・
  `document_kind`(`DiscItems`公式Code List未確認のため常に`UNKNOWN`)・
  `DiscItems`/`Docs`(Opaque Raw値として保持、意味論を一切解釈しない)。
  `extract_retrieval_cursor_fields()`で`cursor`/`pagination_key`を
  `DisclosureDocument`とは完全に分離したまま取り出せるようにした
  (`TdnetRetrievalCursorState`との接続点、D0047の設計をそのまま利用)。
- **最重要の禁止事項(タスク上明示)**: 新しい`DiscNo`が過去の`DiscNo`を
  訂正した、という関係性Record(`DocumentRelationship`)を一切自動生成
  しない。この型名自体を`tdnet.py`/`tdnet_normalize.py`のいずれにも
  一切記述せず(EDINETの既存Discipline、D0046を踏襲)、構造的Testで
  非出現を確認する。
- `lib.disclosures.catalog.build_tdnet_dataset_descriptor()`:
  `implementation_status=NOT_IMPLEMENTED`のまま維持(下記§7参照)。
  `cost_or_plan_dependency`・`known_limitations`・`notes`を今回の
  実装状況を反映して更新。
- Attachment実体化は行わない(`DisclosureDocument.attachments`は常に
  `()`)。`/v2/td/files`/`/v2/td/bulk`が返す15分失効のDownload URLが
  Common Coreの永続的Fieldへ紛れ込む経路が存在しないことを、`docs_raw`
  (`TdnetDocumentMetadata`側のOpaque Raw値)への隔離と回帰Testで確認
  した(`TDNET_ARCHITECTURE.md` §5「Ephemeral URL Safety」)。

### §4 BASE_URL・Envelope形状についての推論(Main Claudeによる補完、明示)

ユーザー申告は`GET /v2/td/list`等のPath形式のみで、完全なHost名や
実際のJSON構造例までは示さなかった。以下2点はMain Claudeによる妥当な
補完であり、EXTERNAL_OFFICIAL_SPEC_VERIFICATIONの直接申告そのものでは
ないことを明示する:

1. **BASE_URL**: TDnet Add-onが「J-Quants API」(個人向け、既存
   `JQuantsAdapter`と同一製品)の機能であることが確認されたため、
   既存の確認済みHost(`https://api.jquants.com/v2`、D0039)を共有
   すると推論した。
2. **Response Envelope形状**: `{"data": [...], "cursor": ...,
   "pagination_key": ...}`という形状は、既存`JQuantsAdapter._get_all_
   pages`が前提とする既存製品共通のEnvelope規約からの類推である。

いずれも`TDNET_LOCAL_VALIDATION_GUIDE.md`・`TDNET_ARCHITECTURE.md` §7
へLocal Real Data Validationで最優先に確認すべき項目として明記した。

### §5 Reviewer Findings(pit-auditor / skeptic-reviewer)

`pit-auditor`・`skeptic-reviewer`(いずれもRead-only)へ、新規実装
(`tdnet.py`/`tdnet_normalize.py`/対応するTest群/Catalog更新/Docs更新)
のReviewを依頼した。

**pit-auditor(4件、最高MEDIUM)**:

1. [MEDIUM] `internal_document_id`がPayload内Index(`{DiscNo}_{index}`)を
   含む(EDINETの既存Pattern踏襲)ため、同一`disc_no`が別々の`/v2/td/list`
   呼び出し(Cursorによる当日差分Pollingで重複Windowを持ちうる)で異なる
   Indexを持って出現すると、`internal_document_id`が呼び出しごとに
   異なってしまう。**対応済み**(下記)。
2. [LOW-MEDIUM] `_parse_entity_id`のDocstring「正規化できない場合は
   Noneへfail closed」という主張が、数字以外のCode値については実際には
   成り立っていなかった(`normalize_provider_code_to_internal()`は
   数字以外の文字列をそのまま変更せず返す既存設計、合成Fixture用の
   Raw Labelを想定したもの)。**対応済み**(下記)。
3. [LOW] `TDNET_ARCHITECTURE.md` §1〜§6本文が、D0048で新たに`EXTERNAL_
   OFFICIAL_SPEC_VERIFICATION`として記録された項目についても「未確認」
   という古い表現のまま残っていた。**対応済み**(下記)。
4. [LOW] Fail Closed Validation Testが、実際にNetwork呼び出し前に
   検証が発生していることまでは構造的に確認していなかった
   (Code読解では確認済みだが、Test自体がそれを保証していなかった)。
   **対応済み**(下記)。

**skeptic-reviewer(PASS_WITH_CONCERNS、3件)**:

1. [MEDIUM/HIGH] `market_public_at`に`AvailabilityBasis.EXACT`を
   割り当てるのは、確認根拠(EXTERNAL_OFFICIAL_SPEC_VERIFICATION、
   ユーザーの又聞き)に対して確信度を過大表示している。EDINETは実際に
   `api.edinet-fsa.go.jp`へHTTP疎通し`submitDateTime`Fieldの実在自体は
   確認済み(D0046、CONNECTEDまで昇格)という、これより強い証拠を
   持ちながらも、`submitDateTime`が真にMarket Public Timeと一致するか
   という意味論的結びつき自体は未確認だったため`market_public_at`を
   `UNKNOWN`のまま維持した(`edinet_normalize.py`)。TDnetの`DiscDate`+
   `DiscTime`→`market_public_at`という意味論的結びつきの確認根拠は、
   EDINETのそれよりもさらに弱い(一次資料への直接Fetch自体が一度も
   行われていない)。**対応済み**(下記)。
2. [MEDIUM] `TDNET_ARCHITECTURE.md`本文・`DISCLOSURE_ARCHITECTURE.md`
   の三層分離節が、D0048の`EXTERNAL_OFFICIAL_SPEC_VERIFICATION`確認
   状況と矛盾する古い「未確認」表現を随所に残していた(pit-auditor
   Finding 3と同一問題)。**対応済み**(下記)。
3. [LOW] `TdnetDiscStatus.NEW`(raw null→この値)という命名が、現在の
   実装挙動として毎回この値が付与される(常にnull)ことを踏まえると
   「訂正されていないことの主張」であるかのように読める可能性がある。
   ただしDocstringでの警告が3箇所で繰り返され、実際にこの値を消費する
   コードが現時点で存在しない(`implementation_status=NOT_IMPLEMENTED`と
   整合)ため、Reviewer自身がSeverityをLOWと判定し、将来この値を実際に
   消費するLogicが追加される時点での対応を推奨した。**対応見送り**
   (Reviewer自身の推奨通り、現時点では変更しない)。

Verdict: `PASS_WITH_CONCERNS`。Provenance Labelingの丁寧さ(コード内の
`EXTERNAL_OFFICIAL_SPEC_VERIFICATION`明示、Main Claude推論とユーザー
申告の分離、`implementation_status=NOT_IMPLEMENTED`の維持、D0048 §5/§6の
Placeholder明示)は「拙速な巻き返し」ではないと評価された一方、`EXACT`
Basisの割り当てとDocumentation不整合の2点は実際の修正が必要と判定された。

**対応**:

- `tdnet_normalize.py`の`_build_market_public_at()`を、値は構築しつつ
  Basisは`AvailabilityBasis.EXACT`ではなく`AvailabilityBasis.UNKNOWN`を
  返すよう変更した(EDINETの前例に倣う保守的判断)。`disclosures_as_of()`
  の既定安全側除外がTDnetにもそのまま適用されるようになった。
  `test_market_public_at_value_built_from_disc_date_and_disc_time_but_
  basis_stays_unknown`・`test_normalized_document_flows_into_evidence_
  and_market_information_study_view`(A系統既定では非表示、明示的
  `include_unknown_availability=True`でのみ表示)を更新した。
- `_parse_entity_id`へ、`normalize_provider_code_to_internal()`へ委譲
  する前に明示的な数字Onlyチェックを追加し、非数字Codeを`None`へ
  正しくfail closedするようにした。回帰Test追加。
- `internal_document_id`のPayload内Index依存というリスクについて、
  `_parse_row`Docstringへ明示的な警告(将来Cursorベース継続的Ingestion
  Pipeline構築時に`find_same_source_document_id_signals()`を必須Stepと
  すること)を追加し、この挙動を実際に再現するRegression Test
  (`test_same_disc_no_across_separate_cursor_fetches_gets_different_
  internal_document_id`)を追加した。
- `TDNET_ARCHITECTURE.md` §1/§2/§3/§4/§5、`DISCLOSURE_ARCHITECTURE.md`
  三層分離節の「未確認」表現を、D0048の`EXTERNAL_OFFICIAL_SPEC_
  VERIFICATION`確認状況(Claude自身の直接確認・真のLocal Real Data
  Validationのいずれでもないという限定付きで)と整合する表現へ更新した。
- `test_tdnet_adapter.py`の4件のFail Closed Validation Testへ、
  `session.calls == []`のAssertionを追加し、実際にNetwork呼び出し前に
  検証が発生していることを構造的に保証した。

再Reviewは実施していない(全FindingがBasis変更・Docstring追記・Test
強化・Documentation表現修正で完結し、Adapter/NormalizerのCore設計
[Raw Fetch責務分離、Provider-neutral Common Core、訂正Relationship
非構築]自体には変更が無いため)。

### §6 最終回帰確認

`pytest`(Lab 523件・既存Screening Tool 37件)・`ruff check`・`ruff
format --check`・`mypy`(62ファイル)いずれもclean。`git status`/`git
diff --stat -- core/ app.py tests/`で変更が無いことを再確認済み(空
Diff)。

### §7 Completion Status

`CODE_COMPLETE_AWAITING_ADDON_LOCAL_VALIDATION`(D0047から変更なし)。
Adapter/Normalizerコードは実装されたが、以下の両方が確認できるまで
`COMPLETE`へは昇格しない:

1. J-Quants TDnet Add-onへの実際の契約状況(未確認、契約を前提にしない)。
2. `TDNET_LOCAL_VALIDATION_GUIDE.md`に基づく真のLocal Real Data
   Validation(ユーザーのローカル環境から実際にAdd-on契約済みのAPI Keyで
   `/v2/td/list`等を呼び出し、Response実物を観測すること)。BASE_URL・
   Envelope形状の推論(§4)・`EXTERNAL_OFFICIAL_SPEC_VERIFICATION`
   申告内容そのものの検証を含む。

`build_tdnet_dataset_descriptor()`の`implementation_status`は
`NOT_IMPLEMENTED`のまま(`CONNECTED`への昇格はLocal Real Data
Validation完了後)。

### このDecisionでやらないこと

`DiscItems`公式Code Listの取得・`document_kind`Mapping・`Docs`の
g/s/x以外の詳細意味論・Attachment実体化(File本体のDownload)・
Entity Registry本格統合(現状は既存Code正規化の再利用のみ)・Forward
Collection Scheduler・Company IR(Phase4B-4)・本文の意味解析・Event
抽出・Revision Direction判定・Buy/Sell判断・Strategy/Backtest変更・
Screening Tool変更には着手していない。

## D0049 — Phase4A Fundamentals: Evidence PIT Bugfix(`available_at`のmarket_public_atへのFallback禁止)

Phase4B-3(TDnet、D0047/D0048)とは独立した、既存Phase4A Fundamentalsの
Evidence生成に対する小規模な単独Bugfix。TDnet/EDINET/Company IRのいずれ
にも触れていない(`git diff --stat`で確認、下記§最終回帰確認参照)。
Phase4B-3のStatus(`CODE_COMPLETE_AWAITING_ADDON_LOCAL_VALIDATION`)は
このBugfixによって変更しない。

### §1 Root Cause

`lib.fundamentals.evidence.disclosure_metric_to_evidence()`の旧実装は
`available_at = envelope.market_public_at or envelope.retrieved_at`
としていた。`market_public_at`(市場公表時刻、A系統)は通常
`provider_available_at`(Provider経由で実際に参照可能になった時刻、
B系統)より**早い**。この早い時刻を`EvidenceRecord.is_usable_at()`が
直接参照する`available_at`(`self.source.available_at <= decision_at`)
へ代入すると、実際にはまだ研究所側で取得可能でなかった時点を「利用
可能だった」と誤認する(Future Leakage)。

例: `market_public_at=15:00`、実際のProvider配信=15:05、
`retrieved_at=15:06`の場合、旧実装は`available_at=15:00`となり、
`decision_at=15:03`時点でEvidenceが誤って「利用可能」と判定されうる。

### §2 Fix

`DisclosureEnvelope`/`FundamentalMetric`/`SourceMetadata`のいずれも
確認済みの`provider_available_at`を保持するFieldを持たない(現行Schema
の制約、新規Field追加は行わない、最小変更優先)。したがって
`source.available_at`には常に`envelope.retrieved_at`
(Observed Factとしての下限)を使う。`market_public_at`は
`source.published_at`(A系統)としてのみ設定し、`available_at`へは
Fallbackしない。

`retrieved_at`をFallbackとして使うこと自体はB系統PITでも許容される
(「少なくともこの時刻には研究所が実際に取得していた」という
Observed Factであり、Providerの真のAvailabilityを早く見積もる方向
ではなく、通常は遅く評価する保守的なBoundになるため)。**禁止するのは
`provider_available_at`がUNKNOWNの場合に`market_public_at`へ
Fallbackすることのみ**であり、`retrieved_at`へのFallbackは区別して
扱う。

旧Docstringの「market_public_atはprovider_available_at以前なので
保守的であり、available_atを過大評価しない」という説明は論理が逆
だった(過小評価ではなく、実際より早く使えたと誤認する方向の過大
評価だった)。この説明を修正した。

併せて、Module Docstringの例示(「会社がFY営業利益予想を100→120へ
変更した」)が、単一の`FundamentalMetric`のみを受け取るこの関数の
実際の挙動と矛盾していた(旧Value/新Valueの比較を含む文言は、この
関数からは生成できないし、生成すべきでもない)ため、単一値開示の例へ
差し替え、単一Metricからのrevision推論禁止を明記する段落を追加した。

### §3 外部Review(Copilot形式)への対応

**訂正の記録**: このDecisionの初回版には、外部Review未提示の時点で
「ユーザーが別Review Toolの結果を提示したが評価した」という趣旨の記述が
誤って含まれていた。実際には外部Reviewはこの§3の初回執筆**後**に提示
された。この誤りはユーザー自身の指摘により判明し、以下は実際に外部
Reviewを受け取った後、その内容を実コードと照合して評価した結果として
書き直したものである(未検証のことを検証済みとして書かない、という
本Lab全体の原則に従う)。

外部Review(Verdict: PASS_WITH_CONCERNS、Finding A〜J)を受け取り、
Findingをそのまま採用せず、実際のCodebase(`grep`による直接確認)を
根拠に個別評価した:

- **Finding A(retrieved_at Semantics Ambiguity、`retrieval_mode`
  Provenance Flag提案)**: 却下。本Labは「ingest worker/replay
  loader/proxy cache」のような複数Subsystem構成を持たない、個人用
  単一Process Offline Research Tool(`Japanese_Equity_Lab/CLAUDE.md`)
  であり、`parse_financial_summary_payload()`は`retrieved_at`を必須
  Keyword引数として要求し、内部で`datetime.now()`等を呼び出す経路が
  無いことを`grep`で直接確認した(新規回帰Test`test_normalize_
  pipeline_never_regenerates_retrieved_at_internally`)。新Schema
  Field追加は不要と判断。
- **Finding B/C(provider_available_atの信頼Flag・Provider別意味論
  Mapping)**: 却下。`grep`で確認した通り、EDINET/TDnet/Fundamentals
  いずれのAdapter/Normalizerも確認済みの`provider_available_at`実値を
  一切設定していない(常に`AvailabilityBasis.UNKNOWN`)。存在しない
  値を信頼する経路自体が無いため、この懸念は現状のCodebaseには適用
  されない。
- **Finding D/E(Event Extractor/Indexer/EvidenceCandidateへのRuntime
  Assertion)**: 却下。`grep`で確認した通り、これらのComponent自体が
  Codebaseに存在しない(Event抽出は将来Phaseへ明示的に延期済み、
  `lib.disclosures.model`のDocstring参照)。存在しないConsumerへの
  対策は追加できない。
- **Finding F(Naive Datetime)**: 既に対応済みと確認。`DisclosureEnvelope.
  __post_init__`が`retrieved_at`・`market_public_at`いずれもtz-naive値を
  Construction時にfail closedでRejectする(既存Model挙動)。回帰Test
  (`test_envelope_construction_rejects_tz_naive_market_public_at`)を
  追加してこれを明示的に固定した。
- **Finding G(`lib/fundamentals/normalize.py`のDocstring不整合)**:
  採用。pit-auditor Findingと同一Finding(D0048ではなくこのDecision
  §5参照)であり、`_provider_available_at_and_basis()`のDocstringに
  残っていた「market_public_atは保守的」という逆の論理を、
  `lib.fundamentals.evidence`と同じ表現へ修正した(挙動は変更せず、
  Docstringのみ)。あわせて、`include_unknown_availability=True`を
  明示した場合にこのAnchorが実際に`market_public_at`を返す(=既知の
  Gap)ことを、Prose説明だけでなく実際のコード実行結果として固定する
  回帰Test(`test_include_unknown_availability_true_reproduces_market_
  public_at_anchor_as_documented_gap`)を追加した(Gap自体の修正は
  §5-1のFollow-upとしてこのRoundでは行わない、Anchor挙動変更は
  既存呼び出し箇所への影響分析を要する設計判断のため)。
- **Finding I(`is_usable_at()`のTie-breaker、境界値の扱い変更)**:
  却下。`<=`(境界値を利用可能側に含む)という規約は、`RevisionHistory.
  as_of()`・`lib.disclosures.view.disclosures_as_of()`を含むCodebase
  全体で既に統一的に使われている既存規約であり、この関数だけ例外的な
  Provenance依存Tie-breakerを導入すると、既存規約との一貫性が崩れる。
  新規Enumも追加しない(最小変更優先の原則)。
- **Finding J(Cross-Layer Scan網羅性へのRuntime Assertion補完)**:
  部分的に採用。単純な`grep`だけでなく、`pit-auditor`(独立Subagent、
  Code読解ベース)による横断調査を実施済み(§5参照)であり、これは
  `grep`単体より網羅的な確認手段である。ただし存在しないConsumer
  (Finding D/E)へのRuntime Assertion追加はできないため、Documentation
  記録(§5のFollow-up)にとどめる。

### §4 Cross-Layer Scanの結果(新規実装は行わない、記録のみ)

`grep -rn "market_public_at or\|available_at.*=.*market_public_at"
lib/`を実施し、以下を確認した:

1. `lib/fundamentals/evidence.py`(このRoundで修正済み)。
2. `lib/fundamentals/normalize.py::_provider_available_at_and_basis()`
   (`build_revision_histories()`から呼ばれる)は、`anchor =
   market_public_at if market_public_at is not None else
   retrieved_at`という、一見同種のPatternを持つ。ただし常に
   `availability_basis=UNKNOWN`を返すため、既定(`include_unknown_
   availability=False`)では`RevisionHistory.as_of()`が除外し、
   安全側で機能する(`test_fundamentals_view.py`/`test_fundamentals_
   pit_real_dates.py`で回帰確認済み)。ただし呼び出し側が明示的に
   `include_unknown_availability=True`を指定した場合は、
   `market_public_at`がそのまま`available_at`として使われ、
   Evidence.pyで修正したのと同じ形のLeakageが再現しうる
   (pit-auditor Finding、下記§5参照)。**このRoundでは変更しない**
   (Fundamental Evidence issueのみが対象、最小変更優先、既に
   `AvailabilityBasis.UNKNOWN`による安全側デフォルトで守られている
   ため緊急性は低いと判断)。Docstringの「market_public_atが最も
   保守的なAnchor」という説明も、Evidence.py同様に論理が逆であり、
   将来修正が必要(§5)。
3. `lib/disclosures/normalize.py::_provider_available_at_and_basis()`
   (EDINET/TDnet Common Core版)も同型のPatternを持つが、これはPhase
   4B-3の管轄でありこのRoundの対象外(D0045/D0046で既に安全側
   Defaultとして設計済み、`disclosures_as_of()`が同じ除外Mechanismを
   持つ)。
4. `lib/disclosures/evidence.py::disclosure_document_to_evidence()`
   (`available_at: datetime = document.market_public_at or document.
   retrieved_at`、56行目)は、このRoundで修正した`lib.fundamentals.
   evidence`と**文字通り同一のBug**を持つ。Docstring自体が過去の
   pit-auditor Finding(D0045追記)によりこのリスクを既に自覚し、
   呼び出し側に`disclosures_as_of()`を経由するよう警告している。
   現在このEvidence生成関数は本番Pipelineへ未接続(Test以外の呼び出し
   元が無い)ため、実害は潜在的なもの(EDINET/TDnet Phase進展時に本番
   接続される前に対応が必要)。**このRoundでは変更しない**(TDnet/
   EDINETへは触れないというユーザー指示の明示的Scope外)。

### §5 既知のFollow-up項目(Anchor自体の挙動変更はこのRoundでは対応しない、将来Round向けに記録)

1. [MEDIUM、pit-auditor Finding、外部Review Finding Gと同一箇所]
   `lib/fundamentals/normalize.py::_provider_available_at_and_basis()`
   の**Docstringは§3で修正済み**(「market_public_atは保守的」という
   逆の論理を訂正、実際の安全性の根拠が`AvailabilityBasis.UNKNOWN`に
   よる既定除外であることを明記)。ただし**Anchor自体の挙動
   (`market_public_at`優先)は変更していない** — `include_unknown_
   availability=True`を明示指定した呼び出し側でのみ顕在化する
   Leakage経路であり、既定Pathは`AvailabilityBasis.UNKNOWN`除外で
   安全(この既知のGap自体を固定する回帰Test`test_include_unknown_
   availability_true_reproduces_market_public_at_anchor_as_documented_
   gap`を追加済み)。Anchor自体を`retrieved_at`固定へ変更するかは、
   既存`include_unknown_availability=True`呼び出し箇所への影響分析を
   要する設計判断のため、次のFundamentals関連Roundでユーザーの判断を
   仰ぐ。
2. `lib/disclosures/evidence.py::disclosure_document_to_evidence()`
   (EDINET/TDnet Common Core)に同型のBugが残っている(§4-4参照)。
   本番Pipeline未接続のため緊急ではないが、Phase4B-3以降でこの関数を
   実際に接続する前に、このRoundと同じ修正(`available_at =
   document.retrieved_at`固定)を適用する必要がある。

### §6 Regression Tests

`Japanese_Equity_Lab/13_tests/test_fundamentals_evidence_pit.py`
(新規、15件、うちH〜Jは§3の外部Review対応で追加):

- A. `market_public_at`<`retrieved_at`、`available_at`が`retrieved_at`
  になること(`market_public_at`にはならないこと)の直接確認 + `None`
  ケースを含むParametrize Sweep。
- B. `market_public_at`がNoneの場合でも`available_at`が常に
  `retrieved_at`であること。
- C. `decision_at`が`market_public_at`と`retrieved_at`の間(15:03)では
  `is_usable_at()`が`False`、`retrieved_at`と一致(15:06)では`True`、
  `market_public_at`より前(14:59)では`False`であることの直接確認
  (Bug Reportの数値例をそのまま再現)。
- D. tz-aware維持(`available_at`/`published_at`)、tz-naive
  `retrieved_at`のConstruction時Reject確認。
- E. Evidence Contentが解釈語(bullish/buy/sell/好調/割安/強気等)を
  一切含まないこと。
- F. 単一Metricから「100→120」等のRevision文を生成しないこと、
  関数SignatureがMetricを1つしか受け取らないことの構造的確認。
- G. Offline ReplayがManifest経由で`retrieved_at`を保存時点の値の
  まま保持し、Replay実行時刻へ上書きしないこと(`RawSnapshotStore`
  実際の保存・再読込Round-tripで確認)。
- H(外部Review Finding F対応). tz-naive`market_public_at`のConstruction
  時Reject確認(`retrieved_at`と同様の既存Model挙動を明示的に固定)。
- I(外部Review Finding A対応). `parse_financial_summary_payload()`が
  `retrieved_at`を必須引数として要求し、内部で`datetime.now()`等を
  一切呼び出さないことの構造的確認(Offline Replay時にRetrieved_atが
  暗黙にReplay実行時刻へ上書きされる経路が無いことの直接証明)。
- J(§5-1のFollow-up Gapを固定). `include_unknown_availability=True`
  明示時に`_provider_available_at_and_basis()`のAnchorが実際に
  `market_public_at`を返すという既知のGapを、Prose説明だけでなく
  実際のコード実行結果として回帰Test化(Gap自体の修正ではない)。

既存Test(`test_fundamentals_integration.py`の`test_disclosure_
metric_to_evidence_carries_source_authority_and_pit_fields`等)は
`available_at is not None`のみを確認しておりmarket_public_atとの
関係性に依存していなかったため、無変更のまま成功する。

### §7 Reviewer Pass

`pit-auditor`(Read-only)を実施。Finding: `lib/fundamentals/evidence.py`
の修正自体は「完全かつ正確」と判定(Residual Fallback経路なし、
Schema制約の主張は実際のModel定義と整合、新規Testは意味のある
回帰確認[旧実装であれば失敗する]、`fundamentals_as_of()`はこの
Bugfixと重複せず独立して機能、Revision文言修正も完全)。追加で
§4-2/§5-1の`lib/fundamentals/normalize.py`側Finding(MEDIUM)を
独立に発見・報告した(このDecision §4-2/§5-1へ反映済み)。
skeptic-reviewerは実施していない(小規模Bugfixのため、ユーザー指示
通り過剰なReviewer Roundを追加しない)。

外部Review(Copilot形式、§3)は`pit-auditor`とは独立したSecond Opinion
として受け取り、Findingごとに実Codebaseとの照合結果を§3に記録した
(採用: Finding F/G、部分採用: Finding J、却下: Finding A/B/C/D/E/I、
根拠付きで個別評価)。

### §8 最終回帰確認

`pytest`(Lab 538件・既存Screening Tool 37件)・`ruff check`・
`ruff format --check`・`mypy`(Lab: `lib/`全体、Root: `core app.py
scripts Japanese_Equity_Lab/lib`)いずれもclean。`git diff --stat --
core/ app.py tests/`で変更が無いことを確認済み(空Diff)。今回の変更
File一覧に`tdnet*`/`edinet*`ファイルが含まれないことを確認済み
(TDnet/EDINETへ触れていないことの直接確認)。

### このDecisionでやらないこと

`lib/fundamentals/normalize.py`の`_provider_available_at_and_basis()`
修正(§5-1、Follow-up)・`lib/disclosures/evidence.py`の同型Bug修正
(§5-2、Follow-up、TDnet/EDINET Scope外)・新しいEvent Candidate
Lifecycle・TDnet Revision Handling・Correction Engine・新しいReplay
Architecture・Global PIT Compliance Suite・新しいAvailability Enum/
Schema・Phase4B-4(Company IR)・Phase4A.5.1には着手していない。
Phase4B-3のStatus(`CODE_COMPLETE_AWAITING_ADDON_LOCAL_VALIDATION`)は
変更していない。

## D0050 — Disclosure Common Core: `lib/disclosures/evidence.py`のPIT Bugfix(D0049 Follow-up Findingの確定)

D0049(§4-4/§5-2)で「`lib/disclosures/evidence.py::disclosure_document_to_
evidence()`にFundamentals Evidence(D0049で修正済み)と同型のBugが残って
いる可能性がある」とpit-auditor Findingを記録しつつ、TDnet/EDINET Scope
外として当時は修正しなかった。このDecisionはその確認結果を確定し、
実際にBugだったため最小修正した記録である。

### §1 判定: C. ACTUAL_BUG(Guardなし)

`lib/disclosures/evidence.py`の実装(修正前)を直接確認した:

```python
available_at: datetime = document.market_public_at or document.retrieved_at
```

これはD0049で修正した`lib.fundamentals.evidence.disclosure_metric_to_
evidence()`の旧実装と文字通り同一のPatternだった。

**既存Guardの有無**: `SourceMetadata`(`lib.sources.catalog`)には
`availability_basis`相当のFieldが無く、`EvidenceRecord.is_usable_at()`
(`self.source.available_at <= decision_at`)はBasis情報を一切参照せず
`available_at`だけで判定する。旧Docstring自身が「実際のDecision/
Backtestで使う場合は、必ず先に`disclosures_as_of()`でPIT Filterした
上でEvidenceへ変換すること」と注意喚起していたが、これは**呼び出し側の
規約(Prose上の注意)であり、構造的なGuardではない**。この関数を直接
呼び出せば(実際に`test_tdnet_integration.py`の既存Testが直接呼び出して
いた)、`disclosures_as_of()`によるFilterを経由せずBugがそのまま顕在化
する。したがって`B. SAFE_BY_EXISTING_GUARD`ではなく`C. ACTUAL_BUG`と
確定する。

### §2 15:00/15:06の時刻例での確認結果

修正前のコードで市場公表時刻market_public_at=15:00、
provider_available_at=UNKNOWN、retrieved_at=15:06のDocumentから
`disclosure_document_to_evidence()`を呼び出すと:

- `evidence.source.published_at == 15:00`(修正前後で変化なし、正しい)
- `evidence.source.available_at == 15:00`(**Bug**、`market_public_at`と
  同じ値になっていた)
- `decision_at=15:03`で`evidence.is_usable_at(15:03)`が`True`を返して
  いた(**Future Leakage**、実際には15:06まで取得していない)

修正後:

- `evidence.source.published_at == 15:00`(変化なし)
- `evidence.source.available_at == 15:06`(`retrieved_at`、`market_
  public_at`とは異なる値)
- `decision_at=15:03`で`evidence.is_usable_at(15:03)`が`False`を返す
  (正しい、`test_evidence_is_not_usable_at_decision_at_between_
  market_public_at_and_retrieved_at`で確認)
- `decision_at=15:06`で`True`を返す(正しい)

### §3 Fix(最小修正)

`DisclosureDocument`は`market_public_at`/`market_public_at_basis`とは
別に`provider_available_at`/`provider_available_at_basis`をField
として持つ(Fundamentalsの`DisclosureEnvelope`には無いField、
`lib.disclosures.model.DisclosureDocument`Docstring参照)。この点で
Fundamentals[D0049]とはSchema上の前提が異なるため、修正内容も単純な
`retrieved_at`固定ではなく、以下の優先順位とした:

1. `provider_available_at`が確認済み(`provider_available_at_basis
   != AvailabilityBasis.UNKNOWN`)であればそれを使う。
2. 確認できなければ`document.retrieved_at`(Observed Factとしての
   下限)を使う。

**`market_public_at`へは決してFallbackしない**(D0049と同じ原則)。
現在(D0050時点)EDINET/TDnetいずれのNormalizerも`provider_available_at`
を確認済み値として設定しない(常に`UNKNOWN`Basis)ため、実際には常に
(2)の経路が使われる — ただし将来Providerが確認済み値を提供するように
なった場合にも自動的に活用できる設計であり、新規Schema Field追加は
行っていない(既存Fieldを正しく使うようにしただけ)。

旧Docstringの「market_public_atは保守的だからavailable_atを過大評価
しない」という説明も、D0049と同じ理由で逆だったため修正した。

### §4 Cross-Layer影響確認: EDINET/TDnet

`lib/disclosures/evidence.py`はProvider-neutralなCommon Coreであり、
EDINET/TDnetいずれの正規化済み`DisclosureDocument`もこの関数を経由し
うる。ユーザー指示通り、**EDINET Adapter/Normalizer・TDnet Adapter/
Normalizer自体はSource固有のBugが見つからなかったため変更していない**
(`lib/disclosures/providers/edinet.py`・`edinet_normalize.py`・
`tdnet.py`・`tdnet_normalize.py`はいずれも無変更、`git status`で
確認済み)。

- **EDINET**: `edinet_normalize.py`は`market_public_at`/`provider_
  available_at`いずれも常に`None`/`UNKNOWN`のまま構築する(D0046の
  既存方針、意味論未確認のため)。したがって修正後もEDINET由来の
  Evidenceは常に`retrieved_at`を使う(旧実装でも結果的に`retrieved_at`
  だった — `market_public_at`が常に`None`だったため`or`句が`retrieved_
  at`側に落ちていた。**EDINETについては旧実装でも実害顕在化はしていな
  かった**、`test_edinet_style_document_uses_retrieved_at_since_
  provider_available_at_stays_unknown`で回帰確認)。
- **TDnet**: `tdnet_normalize.py`は`market_public_at`の値自体は
  `DiscDate`+`DiscTime`から構築する(D0048、`AvailabilityBasis.UNKNOWN`
  付き)が、`provider_available_at`は常に`None`/`UNKNOWN`のまま。
  **TDnetについては旧実装で実際にBugが顕在化していた**
  (`market_public_at`が値を持つため、`available_at`が誤って15:00相当の
  値になっていた)。既存`test_tdnet_integration.py::test_normalized_
  document_flows_into_evidence_and_market_information_study_view`が
  この誤った挙動(`available_at == market_public_at`)をそのまま
  Assertしていたため、修正済みの正しい挙動(`available_at ==
  retrieved_at`)へ更新した。

### §5 以前のpit-auditor Finding(D0049)についての確定

D0049 §4-4/§5-2でpit-auditorが「本番Pipeline未接続のため実害は潜在的」
と評価していたが、これは**部分的に不正確だった**ことが今回判明した:
`disclosure_document_to_evidence()`自体は本番Backtest Pipelineへは
確かに未接続だが、**既存Test Suite自身(`test_tdnet_integration.py`)が
Bugのある挙動をそのままAssertしており、Bugが「発生しうる」のではなく
「Test上ですでに発生・肯定されていた」**。この区別(未接続だから安全、
と、Testが誤った挙動を固定してしまっている、は別問題)は当時のFinding
記録では明示されていなかった。今回、実コードとTestを直接確認したことで
初めて判明したため、ここに追記する(以前の判断の不正確さもAudit
Historyとして記録する、というLabの方針に従う)。

### §6 Regression Tests

既存Testで今回の挙動がすでに証明されていたわけではない
(`test_tdnet_integration.py`は逆に旧Bugのある挙動をAssertしていた、
§4参照)。したがって次のTestを追加・修正した:

**新規**: `Japanese_Equity_Lab/13_tests/test_disclosures_evidence_pit.py`
(10件):

- A系統(`provider_available_at`未確認、Root Causeの直接再現):
  `test_available_at_uses_retrieved_at_not_market_public_at_when_
  provider_available_at_unknown`(15:00/15:06の数値例そのもの)、
  `test_available_at_never_falls_back_to_market_public_at_when_
  market_public_at_is_none`、`test_available_at_always_equals_
  retrieved_at_when_provider_available_at_unknown`(3ケース
  Parametrize)。
- B系統(`provider_available_at`確認済みの優先): `test_available_at_
  uses_confirmed_provider_available_at_when_basis_is_not_unknown`
  (`basis=EXACT`なら`provider_available_at`を使う、Fundamentalsには
  無いCommon Core固有の分岐)、`test_available_at_ignores_provider_
  available_at_when_basis_is_unknown_even_if_value_present`(値が
  あってもBasisがUNKNOWNなら信頼しない)。
- C系統(`is_usable_at()`境界、ユーザー指定の時刻例そのもの):
  `test_evidence_is_not_usable_at_decision_at_between_market_public_
  at_and_retrieved_at` — `decision_at=15:03`で`False`、`15:06`で
  `True`、`14:59`で`False`を直接確認。
- D系統(EDINET/TDnet別の実際の出力形を模した確認): `test_edinet_
  style_document_uses_retrieved_at_since_provider_available_at_
  stays_unknown`、`test_tdnet_style_document_uses_retrieved_at_not_
  market_public_at_despite_exact_value`。

**修正**: `Japanese_Equity_Lab/13_tests/test_tdnet_integration.py`の
`test_normalized_document_flows_into_evidence_and_market_information_
study_view` — 旧Assert(`evidence.source.available_at == document.
market_public_at`、旧Bugのある挙動をそのまま固定していた)を、修正後
の正しい挙動(`available_at == document.retrieved_at`かつ`!=
document.market_public_at`)へ更新。**この修正が意味のある回帰確認で
あることを、旧実装に対してこのAssertが実際にFailすることを先に確認
した上で**(修正前Codeに対し新Assertを当てて`AssertionError`を実際に
観測)、修正後Codeに対して通ることを確認する手順を踏んだ(Tautological
Testではないことの直接証拠)。

`test_disclosures_integration.py`・`test_edinet_catalog.py`は
`available_at is not None`等の弱いAssertのみで`market_public_at`との
関係性に依存していなかったため無変更のまま成功する。

Reviewer Pass(pit-auditor/skeptic-reviewer)は、今回のTaskがD0049の
pit-auditor Findingを直接コードで確認・確定させる作業であり、ユーザー
指示(今回のMessage §1-§8)にもReviewer再実施の要求が無かったため実施
していない(Scope外の追加Reviewer Roundを増やさない、という判断。
やらなかったことの記録として明示する)。

### §7 最終回帰確認

`pytest`(Lab 548件・既存Screening Tool 37件、いずれもPASS)・
`ruff check`・`ruff format --check`・`mypy`(Lab: `lib/`全体62 source
files、Root: `core app.py scripts Japanese_Equity_Lab/lib`82 source
files)いずれもclean。`git diff --stat -- core/ app.py tests/`は空Diff
(既存Screening Toolに触れていないことを再確認)。`git status --short`
で今回変更・新規File一覧が次の3件のみであることを確認済み:

```
 M Japanese_Equity_Lab/13_tests/test_tdnet_integration.py
 M Japanese_Equity_Lab/lib/disclosures/evidence.py
?? Japanese_Equity_Lab/13_tests/test_disclosures_evidence_pit.py
```

`tdnet.py`・`tdnet_normalize.py`・`edinet.py`・`edinet_normalize.py`
（Adapter/Normalizer本体）はいずれも含まれておらず、ユーザーの明示的
Scope制約(EDINET/TDnet Adapter自体は変更しない)を満たしている。

### §8 Completion Status

`CODE_COMPLETE`。D0049 §4-4/§5-2のFollow-up Finding(`lib/disclosures/
evidence.py`の同型Bug疑い)は`C. ACTUAL_BUG`と確定・修正済み。Phase4B-3
のStatus(`CODE_COMPLETE_AWAITING_ADDON_LOCAL_VALIDATION`)は変更して
いない。

### このDecisionでやらないこと

新規Schema Field追加(`provider_available_at`相当のFieldはFundamentals
側にも今回追加していない、D0049のFollow-up Gapのまま)・新しいEvent
Engine・Indexer・Replay Architecture・TDnet Adapter/Normalizer再設計・
EDINET Adapter/Normalizer再設計・`lib/disclosures/providers/`配下の
いずれのFileへの変更・大規模なCommon Core変更・Phase4A.5.1・
Phase4B-4(Company IR)には着手していない。

## D0051 — Phase4A.5.1: Research Engineering Hardening 設計固定(実装は次Round)

**このDecisionはDesign/Scope/Implementation Orderの確定のみを記録する。
コード実装・Schema変更・Hook作成・Skill変更・Agent変更・Test追加・Phase
Status変更は一切行っていない。** 詳細な設計は新規
`Japanese_Equity_Lab/PHASE4A5_1_PLAN.md`(全文)を参照、ここではDECISIONS.md
の慣例に従い要約のみ記録する(268KBの本File自体をこれ以上肥大化させない
ため、詳細をDECision本文へ複製しない)。

### 背景

D0049(Fundamentals Evidence PIT Bugfix)・D0050(Disclosure Common Core
PIT Bugfix)で、`market_public_at`への`available_at`Fallbackという**同型の
Bugが2つの独立したModuleに存在していた**こと、および既存Testがその誤った
挙動をそのままAssertしていた(`ALL TESTS PASS != SEMANTICALLY CORRECT`)
ことが判明した。この教訓を「思想・Documentation・Reviewerの記憶」から
「機械的に検知可能なGuardrail」へ進める設計をUserから要求された。

### Repository Reality Check(実施済み、`PHASE4A5_1_PLAN.md` §A)

実際に`lib/`・`13_tests/`・`.claude/skills/`・`.claude/agents/`・
`.claude/settings.json`・DECISIONS.md該当箇所(D0042/D0044/D0046追記2)を
読んだ結果、最も重要な新発見は次の点である:

**Construction-time Ordering Invariantの不在**: `lib/point_in_time.py::
PointInTimeRecord`(旧Price PIT層)は`available_at < published_at`を
Constructor(`__post_init__`)でRejectしているが、`lib/sources/catalog.py::
SourceMetadata`・`lib/evidence/model.py::SourceVersion`・
`lib/disclosures/model.py::DisclosureDocument`(Evidence層、D0049/D0050の
Bugが実際に存在した層)はいずれもtz-aware確認のみでこの順序を一切検査して
いない。**D0049/D0050のBugが2箇所で独立に発生し得た構造的根本原因は
ここにある。** ただし`available_at >= published_at`が全Sourceで常に真である
と断定してよいかはUser確認が必要な事項として残した(Open Question、下記)。

その他、Reviewer Agentの構造的Read-only化・Raw Snapshot Immutability・
UNKNOWN Basis既定除外・Entity Registry as-of解決・EDINET Raw/Canonical
Hash設計は、いずれも既に十分実装済み(`EXISTS`)であることを確認した。
PIT Compliance Test・Agent Governance Regression Test・Context分類・
Rule ID体系・Golden Prompt Parity Audit・Lab向けSystem Healthは`MISSING`
または`PARTIAL`であることを確認した(詳細は`PHASE4A5_1_PLAN.md` §A表)。

### Implementation Order(確定、次Round以降で実施)

ユーザー提示のCandidate Orderを、依存関係(Agent Governance/Hookは
独立で低Cost、Skill化はContext分類の後が安全、Forward Snapshot PoCは
User側の長期実行が必要で最後)に基づき一部並べ替えた:

```
4A.5.1-1  PIT Compliance Test Suite(新規 13_tests/test_pit_principles.py)
4A.5.1-2  Agent Governance Structural Tests
4A.5.1-3  Deterministic Hook: Protected Path Warning のみ
4A.5.1-4  Context Architecture 分類表
4A.5.1-5  Artifact Difference Workflow 一般化Doc
4A.5.1-6  Lightweight System Health 読み取り専用Script
4A.5.1-7  Golden Prompt Parity Audit
4A.5.1-8  Source Integration Skill v1
4A.5.1-9  Forward Snapshot PoC Procedure Doc(EDINET、実行はUser側)
```

### PIT Compliance Test Design(設計のみ、8件、`PHASE4A5_1_PLAN.md` §D)

既存Module別Testの重複を避け、Principle単体から導出されたTestのみを
新設`test_pit_principles.py`へ集める。最重要2件: `test_no_test_file_
asserts_the_pre_fix_available_at_equals_market_public_at_pattern`
(D0049/D0050のBugそのものの形を将来のTestが再びAssertしないことをGrep
ベースで機械的に保証するMeta-test)、および`test_unknown_availability_
boundary_15_03_vs_15_06_parametrized_across_fundamentals_and_disclosures`
(Fundamentals/Disclosures 2Moduleが将来分岐しないことを同一Parametrizeで
保証)。Current-State Leakage(Entity Registry)・Snapshot Overwriteは
既存Testで十分と判断し、重複追加しなかった(この判断根拠もPlanへ明記)。

### Hook Plan

Protected Path Warning(`core/`/`app.py`/`tests/`への編集を検知し
Warning、Blockはしない)のみを`Do Now`候補とした。Secret Guard(Commit時)
は既存`_assert_no_secret_like_keys`と`.gitignore`で主要経路は既にCover
されているため`SHOULD`止まり、Optional Phase Validationは既存PostToolUse
品質ゲートと機能重複するため`NOT_NOW`とした。

### Artifact Difference Workflow / Forward Snapshot

EDINETのRaw/Canonical Hash設計(D0046追記2)は既に実装済みで追加不要。
**TDnetは現状Document本体(PDF)を一切Fetchしていないことを実際に
確認した**(`tdnet_normalize.py`の`Docs`Fieldは`docs_raw`としてOpaque値の
まま保持するのみ)ため、一般化の対象コードが今は存在しない
(`NOT_NEEDED`、検討対象自体が無い)。Forward Snapshot PoCはProcedure
文書化のみこのPhaseの候補とし、実行はTDnet Add-on Local Validation後に
User側ローカル環境で行う。

### Open Question(User確認が必要)

`available_at >= published_at`をConstructor Levelで将来Rejectする設計へ
変更すべきか。Repositoryには「常に真であるべき」との明文原則は無く、
ユーザー自身が「Source semanticsによって成立し得る場合は勝手にinvalidと
決めない」と指示しているため、Main Claudeが独断で決めず次Round開始時に
確認する。このRoundではTripwire Test(現状Rejectしていないことを明示的に
記録するTest)として設計するに留め、Constructor自体は変更しない。

### このDecisionでやらないこと

コード実装・Schema変更・`.claude/settings.json`変更・`.claude/skills/`
変更・`.claude/agents/`変更・Test追加・Event Engine・Indexer・Replay
Architecture・大規模Observability Infrastructure・Phase4B-4(Company
IR)・TDnet Local Validationのいずれにも着手していない。Phase4B-3の
Status(`CODE_COMPLETE_AWAITING_ADDON_LOCAL_VALIDATION`)は変更していない。

### 追記 — pit-auditor Reviewの結果と訂正(Audit History)

上記Plan(`PHASE4A5_1_PLAN.md`)についてユーザー指示§19通り`pit-auditor`
Reviewを実施した。`PIT AUDIT: 7 FINDINGS(highest severity: HIGH)`。
全FindingをMain Claude自身が実Codeへ当たって検証し(Grep/Read)、7件
すべてCONFIRMEDと判定、Planへ反映した(コードは変更していない、Plan
Document自体の訂正のみ)。**このLabの方針「以前の判断が間違っていたこと
自体もAudit Historyとして残す」に従い、以下は隠さず記録する**:

1. **[HIGH、CONFIRMED]** Planは当初`phase-close`の`disable-model-
   invocation: true`を`EXISTS`(Machine Enforcement)としていたが誤り。
   実際にFrontmatterを確認したところ存在せず、Grepでも0件。**遡って
   確認したところ、D0046 §0で意図的に削除された経緯があった**
   (User以外がPhase Closeを正当に必要とする場合にHard Errorになる
   ことが判明したため、Access ControlからBody Text Guidanceへ変更
   済み)。D0044時点の記述をそのまま引き写し、D0046 §0による後続の
   訂正をこのPlan作成時にGrepし直さなかったことが原因。
2. **[HIGH、CONFIRMED]** Planは既存PostToolUse Hook(`post_edit_
   quality_gate.sh`)を単純に`EXISTS`とし、これを根拠に「Optional
   Phase Validation Hookは機能重複するためNOT_NOW」と結論していたが、
   実際にはこのHookのpytest行(line 26)は`tests/`(Root、既存
   Screening Tool)のみを実行し、`Japanese_Equity_Lab/13_tests/`は
   一度も実行しない。したがってこのPlanが提案するPIT Compliance
   Test Suiteを含むLabの全Testは、`/phase-close`をUserが明示的に
   呼ぶまで自動実行されない。
3. **[MEDIUM-HIGH、CONFIRMED]** Repository Reality Check(§A)が、
   `lib/fundamentals/normalize.py`・`lib/disclosures/normalize.py`
   両方に今も存在する`anchor = market_public_at if market_public_at
   is not None else retrieved_at`という既知のGuarded Gap(D0049
   §5-1で記録済み、`AvailabilityBasis.UNKNOWN`既定除外で安全)を
   見落としていた。D0049 §5-1をGrepし直さずPlanを書いたことが原因。
4. **[MEDIUM]** 提案Test T8(Meta-test、「Bugの形をAssertするTestが
   無いことを確認」)が、`test_fundamentals_evidence_pit.py`の既存
   Test(上記3の既知Gapを固定する回帰Test)と単純Grepでは衝突する
   ことを見落としていた。Allowlist設計を追記して解消。
5. **[MEDIUM、CONFIRMED]** 提案Test T4(Evidence層でのFuture
   Injection)が、既存`test_evidence_model.py::test_filter_usable_
   at_excludes_future_evidence`と重複することを見落としていた。
   MUST新規Testから除外(7件→7件、数値は変わらず内訳を訂正)。
6. **[LOW、CONFIRMED]** 些細な引用誤り3件(EDINET ZIP Test件数
   「18件」が実際は22件、Snapshot Overwrite Testの引用File名の
   取り違え、`AppendOnlyViolationError`の定義File取り違え)。

**このRoundでコードは一切変更していない**(訂正はすべて`PHASE4A5_1_
PLAN.md`本文と本追記のみ)。訂正の結果、次Round最優先Stepとして
`4A.5.1-0`(既存Hookのpytest行へLab `13_tests/`を追加する1行修正)を
新たにOpen Question付きで追加した(「Hook作成」への該当性は次Round
開始時にUser確認)。

## D0052 — Phase4A.5.1: Research Engineering Hardening 実装(D0051設計の実装)

D0051(設計固定)を基礎に、ユーザーがExternal Copilot Red Teamの
Findingを評価した最終判断(§1不採用5件・§2採用5件)を適用して実装した。
**コード実装・Test追加・Hook追加を含む(D0051は設計のみ、このRoundが
初めてコードを変更した)。**

### 不採用としたExternal Reviewer Finding(ユーザー指示§1、そのまま適用)

`retrieval_mode`/`retrieval_provenance`新Schema、Event Extractor/
Indexer Runtime Assertion、`EvidenceCandidate` Provisional Lifecycle、
Per-source Provider Timestamp Mapping新設、`is_usable_at`のEquality
Tie-breaker追加 — いずれも「現在のRepositoryに存在しないComponentを
新設してReviewer Findingを満たす」ことに該当するため実装しなかった
(CURRENT REPOSITORY REALITY > EXTERNAL REVIEWER CLAIMの原則)。

### 実装した Component(4A.5.1-0〜9、各Step 1 Commit)

- **4A.5.1-0**: `.claude/hooks/post_edit_quality_gate.sh`のpytest行が
  Root `tests/`のみを実行し`Japanese_Equity_Lab/13_tests/`を一度も
  実行していなかったCoverage Bugを1行修正(`bash 473e7f1`)。Existing
  Guardrail Coverage Bugfixとして扱い、Hook Architecture自体は
  再設計していない。
- **4A.5.1-1**: `13_tests/test_pit_principles.py`(新規、16件)。
  PIT-P01〜P07をArchitecture Principleから直接導出(実装Behaviorの
  コピーではない)。Fundamentals/Disclosures 2 Moduleを横断する
  Builder Registry構造により、将来3つ目のEvidence Moduleが増えても
  同じParametrizeが自動適用される設計(`bash d937b9c`)。
- **4A.5.1-2**: `13_tests/test_agent_governance.py`(新規、15件)。
  D0044の一度きり手動確認をPermanent Regression化。Model Behavior
  Testではなく`tools:`FrontmatterのDeterministic Propertyのみを検証
  (`bash bb15682`)。
- **4A.5.1-3**: `CLAUDE_CODE_RESEARCH_WORKFLOW.md`へContext
  Architecture分類表(ALWAYS/ON_DEMAND/TASK_ONLY/EVIDENCE_ONLY)を追記
  (`bash aaa0a38`)。
- **4A.5.1-4**: `.claude/skills/source-integration/SKILL.md`(新規)。
  PIT-001〜004・RAW-001〜003・EVIDENCE-001〜003・SOURCE-001〜005
  (最終、後述2件のGap対応込み)。全RuleがEDINET/TDnet実統合Incidentを
  出典として明記(`bash f968dad`)。
- **4A.5.1-5**: `GOLDEN_PROMPT_PARITY.md`(新規)。原Prompt逐語Textが
  このSession Contextに存在しないため`DECISIONS.md`を権威ある代替
  出典として使用する限定を明記した上で、22行(後に23行)の
  Requirement-by-Requirement Mapping実施(`bash 001dfd7`)。
- **4A.5.1-6**: `.claude/hooks/protected_path_warning.sh`(新規、
  Non-blocking)。`core/`/`app.py`/`tests/`編集時にWarning(`bash
  f1bb2e0`)。
- **4A.5.1-7/8**: `EDINET_LOCAL_VALIDATION_GUIDE.md` §J(Forward
  Snapshot PoC Procedure、実行はまだしない)・`DISCLOSURE_
  ARCHITECTURE.md`(Artifact Difference Workflow、EDINET原則の一般化と
  TDnetへの非適用理由)(`bash c4043ac`)。
- **4A.5.1-9**: `scripts/lab_source_health.py`(新規、Read-only診断
  Script)。既存`SourceCatalog`/`RawSnapshotStore`Manifestのみを読む、
  新規DB/Daemon/Server無し(`bash 775b2e0`)。

### Reviewer Pass(3回実施、全FindingをEvidence再確認の上で採否判定)

1. **pit-auditor(4A.5.1-1/2完了後、Checkpoint A)**: `3 FINDINGS`
   (最高MEDIUM)。全件CONFIRMED: (a)`*_basis`既定値確認TestがDocstring
   の「全て」主張に反し`DisclosureEnvelope`を含んでいなかった、(b)
   PIT-P05が`market_public_at=None`のみで検証しておりFallback Bug
   再発を検知できない構造だった、(c)Defense-in-depth Allowlist
   Heuristicの限界(Fail Closed方向のため実害無しと判断)。(a)(b)を
   修正(`bash 001dfd7`)。
2. **skeptic-reviewer(4A.5.1-4/5完了後、Checkpoint B)**: `PASS_WITH_
   CONCERNS`(2 MEDIUM、1 LOW)。全件CONFIRMED: (a)Auditスコープに
   明記していたD0047からの行が1件も無く、Publishing Entity/
   Disclosure System/Delivery Provider 3層分離(D0047 §3)が完全に
   漏れていた、(b)`RAW-002`の実文言がRaw Hash比較のみを対象とし
   時系列推測禁止を明文化していなかった、(c)出典のD0045/D0043の
   優先順位。`SOURCE-005`(3層分離)・`EVIDENCE-003`(時系列推測禁止の
   分離)を追加、出典を訂正(`bash e5a84be`)。
3. **pit-auditor(Phase Close前、最終Sweep)**: `1 FINDING`(MEDIUM)。
   CONFIRMED: `DISCLOSURE_ARCHITECTURE.md`「既知の限界」節が、TDnetの
   `market_public_at_basis`を`EXACT`と誤記載したまま(D0048追記の
   skeptic-reviewer Finding対応で実際には`UNKNOWN`へ修正済みだった
   にもかかわらず、この1節だけ未反映)。修正済み(`bash c67508c`)。
   このRoundで発生した新規Bugではなく、D0048時点からの既存Doc Drift
   をこのRoundのReview Scopeが偶然発見したもの。

**Audit Historyとしての記録**: 3回のReviewer Passいずれも複数の
CONFIRMED Findingを返し、その都度実Code/DECISIONS.mdへ当たって
検証した上で修正した。特にCheckpoint Bの発見(D0047からの行が0件)は、
「要件の落ちを見つけること」自体がこのGolden Prompt Parity Auditの
目的であったにもかかわらず、初版がまさにその種の落ちを1件出していた
ことを意味し、隠さず記録する。

### 最終回帰確認

`pytest`(Lab 588件・既存Screening Tool 37件、合計625件)・`ruff
check`・`ruff format --check`・`mypy`(83 source files)いずれもclean。
`git diff --stat -- core/ app.py tests/`で変更が無いことを確認済み
(全11 commit、`40ca140`から`c67508c`まで)。

### Completion Status

`COMPLETE`。Phase4A.5.1のCompletion Gate(ユーザー指示§11、11項目)を
満たしたと判断する: (1)Quality GateがLab 13_testsを実際にcover、
(2)Principle-based PIT Compliance Tests green、(3)Agent Governance
Structural Tests green、(4)Context Architecture明文化、(5)Source
Integration Skill v1完成、(6)Golden Prompt Parity Requirement Mapping
完成、(7)Reviewer Passで発見されたSemantic Loss(Gap)はすべて修正済み、
(8)必要なReviewer Pass(pit-auditor×2、skeptic-reviewer×1)完了、
(9)Artifact Difference Workflow明文化、(10)Forward Snapshot PoC
Procedure明文化、(11)Full Regression clean。Phase Complete必須外の
項目(Live EDINET Snapshot長期収集・TDnet Add-on Validation・Heavy
Hooks・新Provenance Schema・Event Engine・Indexer・Replay
Architecture)にはいずれも着手していない。

### このDecisionでやらないこと

Phase4B-4(Company IR)には着手していない。TDnetのStatus
(`CODE_COMPLETE_AWAITING_ADDON_LOCAL_VALIDATION`)は変更していない。
Golden Prompt Parity Auditの23行はDECISIONS.mdを代替出典として使った
限定版であり、真の逐語Prompt Parity監査ではない(このScope限定は
`GOLDEN_PROMPT_PARITY.md`冒頭に明記済み)。`SOURCE-005`
(3層分離)・`EVIDENCE-003`(時系列推測禁止)いずれも専用回帰Testは
まだ無く、次Round以降の追加候補として記録するに留めた。

## D0053 — Phase4B-4: Company IR Source Integration(Manual/User-specified URL First v1、Source Integration Skill v1のField Test)

D0052で構築した`.claude/skills/source-integration/SKILL.md`(v1)を、
旧来の巨大な設計Promptを再注入せずに使うことで、新しいSourceの統合でも
Research Integrityが保たれるかを実地検証する「Field Test」として実施
した。対象SourceはCompany IR(個別上場企業のIR Website)で、EDINET/TDnet
(規制当局・取引所が運営する単一の公開API)とは性質が異なり、企業ごとに
異なるWebsiteへの個別アクセスとなる。

### v1の基本方針: Manual / User-specified URL First

このRoundで実装したのは「URL入力 → Compliance確認 → 許可されていれば
Download → Raw Artifact保存 → Metadata/Provenance記録 → 必要ならCommon
Core接続」という単線Flowのみ。以下は明示的にこのRoundのScope外とし、
実装していない(ユーザー指示の禁止事項一覧をそのまま適用): 全上場企業を
対象にしたCrawler、検索エンジンCrawling、Google Scraping、Sitemap
全域Crawling、IR自動発見Engine、Selenium等Browser自動操作、無制限再帰
Crawling、robots.txt/利用規約Bypass、Cloudflare/CAPTCHA/ログイン壁
Bypass、高度なPDF意味解析、LLMによるEvent/強気弱気/売買判断、自動改版
検出、Company IR専用Event/News/Consensus/Portfolio Engine、監視Daemon・
Scheduler、大規模並列Agent。

### Source Identity(発行体・掲載Website・取得元・研究System)

Claimant/Issuer(実際に開示を行う上場企業自身)、Publishing Website
(そのIR Website)、Retrieval Source(実際にHTTP GETしたURL/Endpoint、
CDN含む)、Research System(このLab自身)の4者を区別する設計とした。
CDNやStorage経由のRedirectを企業自身と混同しない(下記Redirect
Safety参照)。

### Compliance First(Fail Closed、自動robots.txt/ToS解析Engineは作らない)

「Webで公開されている」ことは「自動取得・保存・再配布してよい」ことを
意味しない、という原則をArchitectureで強制するため、`ComplianceCheck
Result`(`terms_checked`/`robots_checked`/`automated_retrieval`/
`redistribution`/`retention`/`attribution_required`という各Status軸を
`ALLOWED`/`DISALLOWED`/`UNCLEAR`/`NOT_CHECKED`で持つDataclass)を
`fetch_document_raw()`の**必須引数**とした。あえて自動でrobots.txt/
利用規約をParse・判定するEngineを作らなかった(ユーザーが「不注意に
Common Coreへ追加しないよう警告」した設計判断そのもの)。`automated_
retrieval`が`ALLOWED`以外(`UNCLEAR`/`DISALLOWED`/`NOT_CHECKED`)であれば
`ComplianceError`を送出し、Network I/Oより前にFail Closedする
(`lib/disclosures/providers/company_ir.py`の`assert_retrieval_allowed()`、
IR-004/IR-005 Testで確認)。

### Retrieval v1(HTTP GET単発、Header Allowlist、Credential-like Query検出)

`CompanyIrAdapter.fetch_document_raw()`はHTTP GET 1回のみ実行する。
`requested_url`/`final_url`/`redirect_chain`/`requested_at`/
`retrieved_at`/`http_status`/`content_type`/`content_length_observed`/
`ETag`/`Last-Modified`をRaw Payloadへ記録するが、Headerは全件保存せず
Content-Type/Content-Length/ETag/Last-Modifiedのみを明示的にAllowlist
する(`_recorded_headers()`)。Fetch前にURLをScanし、Basic-Auth形式や
`token`/`key`/`secret`等Credential-likeなQuery Parameterを含むURLは
Compliance判定と同じくFail Closedで拒否する(`_assert_url_has_no_
credential_like_query_params()`、IR-013)。RawへSecret値そのものは
一切書き込まれない。

### Redirect Safety / Raw Artifact / Artifact Identity

Redirect自体は禁止しないが、`requested_url`(要求したURL)と`final_url`
(実際に到達したURL)、`requested_domain`/`final_domain`を常に分離して
Provenanceとして保持する(IR-006)。Raw Artifactは既存`RawSnapshotStore`
(Append-only)をそのまま再利用し、新規Storage機構は作らなかった
(IR-002)。Raw Hash(`raw_retrieval_hash`)の不一致はDocument改版を意味
しない(RAW-002をCompany IRでも遵守)。v1はFormat非依存のCanonicalizer
を作らず、安全なCanonicalizationが存在しない場合は`RAW_CHANGE_REQUIRES_
INSPECTION`とする方針を踏襲する(実際にCanonicalizerが必要になる
Container形式のDownloadをこのRoundでは行っていないため、対象コード自体
が無い)。

### PIT Semantics(market_public_at/provider_available_at/retrieved_at分離)

`build_company_ir_document()`は`provider_available_at`引数を**Signature
に一切持たない**設計にした(誤用が構造的に不可能、PIT-002/PIT-003の
「HTTP Last-Modifiedをprovider_available_atへ変換してはならない」を
Docstringだけでなく型で強制する)。`market_public_at`は呼び出し側が
明示的にEXACT Basisで確認済みTimestampを渡した場合のみ設定され、値が
無いのに`market_public_at_basis`だけEXACTにする矛盾状態は`ValueError`
でFail Closedする(IR-007)。HTTP Last-Modifiedは`CompanyIrDocument
Metadata.http_last_modified_raw`へOpaqueなstrとしてのみ保持し、
`datetime`へ変換しない(IR-008)。`retrieved_at`はSafe Lower Boundとして
Evidence変換時の`available_at`Fallback先になる(D0049/D0050で確立した
Common Core原則をそのまま再利用、新規Evidence変換関数は作らなかった、
IR-009/IR-014)。

### Historical PIT Limitation(明示的な限界)

今回Fetchが成功しても、そのDocumentが過去のある時刻に実際にCompany IR
Website上で取得可能だったことを遡って証明できない(Current Retrieval
!= Historical Website Snapshot)。将来必要になった場合はForward Snapshot
観測(D0051で設計したPoC)を使う設計とし、このRoundでは実装していない。

### Document != Evidence != Event

`document_kind`は常に`DocumentKind.UNKNOWN`に固定し、Title文字列から
Event種別を自動分類しない(IR-010)。`disclosure_document_to_evidence()`
(EDINET/TDnetと共通のCommon Core関数)をCompany IR専用の変更無しで再利用
できることを実際に確認した(D0045のProvider非依存設計Goalの実証)。
Evidence Contentにbullish/buy/好調等の解釈語が含まれないことをTestで
直接確認済み(IR-010)。

### Duplicate/Entity Mapping(保守的なFail Closed)

重複判定はExact Raw Hash一致のみを安全な自動候補とし、Title/日付/
Filenameの類似だけからの同一Document判定は行わない
(`company_ir_normalize.py`が`DocumentRelationship`/`DuplicateRelation
Kind`のいずれもImportしないことをIR-011で直接確認)。`entity_id`
(発行体識別)は呼び出し側が明示的に確認済み値を渡さない限り常に`None`
のまま(Ticker/CodeをCompany名文字列から推測しない、IR-014)。

### Common Core Integration

Company IR固有のSemantics(Compliance判定、Header Allowlist、Redirect
Domain区別)はAdapter/Normalizer層(`company_ir.py`/`company_ir_
normalize.py`)に閉じ込め、Common Core(`lib/disclosures/model.py`/
`evidence.py`)へは一切追加しなかった。Catalog登録は`build_company_ir_
dataset_descriptor()`(`implementation_status=SKELETON`、`pit_available=
False`、Known Limitationsを明記)のみ追加。

### Tests(IR-001〜IR-014、実装からのコピーではなくSkill v1 RuleからExpected値を導出)

`13_tests/test_company_ir_adapter.py`(14件)・`13_tests/test_company_
ir_normalize.py`(15件)、合計29件(Reviewer Pass後の追加2件を含む、後述)。
実Networkへの接続は一切行わず、FakeSession/FakeResponseのみ使用。

IR-003(Raw Hash Mismatch Is Not Revision)専用のTest関数は本Source
自身には存在しないが、Lab全体を横断するEDINET/TDnetでの既存構造Test
(`13_tests/test_pit_principles.py::test_defense_in_depth_provider_
normalizer_files_never_construct_document_relationship`、`lib/
disclosures/providers/*.py`をGlob)がCompany IRの2 File追加を自動的に
Coverしている(新規Testコード追加無しで、skeptic-reviewerが同種の指摘を
したIR-011と同じ形の「Lab全体の構造Testが自動拡張する」実例)。

### Reviewer Pass(pit-auditor 1回・skeptic-reviewer 1回、Findingsは全て独立に再確認の上で採否判定)

1. **pit-auditor**: `1 FINDING(highest severity: LOW)`。指摘: `build_
   company_ir_document()`がFetch Payloadから`ComplianceCheckResult`を
   再構築するがAudit Trail用のMetadataとしてのみ扱い、`automated_
   retrieval`の再確認を行っていない(`CompanyIrAdapter.fetch_document_
   raw()`を経由しない手組みのPayloadを渡された場合、Compliance未確認
   でもNormalize可能だった)。PIT/Timestampには影響しないためLOWと
   分類されたが、直接コードを読んで再確認した上で、この設計そのものが
   このLabの「構造的に誤用不可能にする」方針(RAW-001等と同じ)に
   反すると判断し修正した: `build_company_ir_document()`内で`assert_
   retrieval_allowed()`を再度呼ぶよう変更(`bash 2a30ad6`)。回帰Test
   1件追加。
2. **skeptic-reviewer**: `PASS_WITH_CONCERNS`。4件のFinding(MEDIUM x2、
   LOW x2)、いずれも独立に再確認した:
   - **[MEDIUM、採用・修正]** `ComplianceCheckResult`のFail Closed Gate
     (`assert_retrieval_allowed()`)が`automated_retrieval`のみを検査し、
     `terms_checked`/`robots_checked`がFalseのまま`automated_retrieval=
     ALLOWED`だけを主張する内部矛盾を防いでいなかった。実際に該当Codeを
     読み再確認の上、`ComplianceCheckResult.__post_init__`へ自己矛盾
     Guardを追加(`bash ee60c74`)。新しいrobots.txt/利用規約自動解析
     Engineを追加したわけではなく、既存4 Field間の単純な整合性Checkに
     留める設計とした(Reviewer自身もこの区別を明記済み)。
   - **[MEDIUM、採用]** Source Integration Skill v1(PIT-*/RAW-*/
     EVIDENCE-*/SOURCE-*)には、このRoundで実際に必要になったCompliance
     Gate・認証情報らしきURL拒否・HTTP Header Allowlistのいずれにも
     対応するRule IDが存在しなかった(実際にコード中の`Section N`引用が
     `SKILL.md`に存在しない番号体系を参照していることから、このGapが
     Skill自身ではなくRound個別のTask指示で埋められたことが直接確認
     できる、というReviewerの指摘を検証し確認した)。`COMPLY-001〜003`
     として`SKILL.md`へ追記した(`bash ee60c74`、詳細はSkill v1 Field
     Test節参照)。
   - **[LOW、対応せずKnown Limitationとして記録]** `entity_id=None`が
     既定の場合(Company IRでは典型)、既存Common Core`disclosure_
     document_to_evidence()`の`entity_id or internal_document_id`
     Fallbackにより`EvidenceRecord.related_codes`が空Tupleになる。
     これはEDINET/TDnetと共有するCommon Core側の既存挙動であり
     Company IR固有のBugではないため、このRoundではCommon Coreを変更
     しない(Company IR固有Semanticsをこのタイミングで一般Common Core
     へ押し込まない、という本Round自身の原則に反するため)。下記Known
     Limitationsに明記。
   - **[LOW、対応不要と判断]** Test ID `IR-003`が単独のTest関数として
     存在しない点の指摘。上記Tests節に説明を追記した(既存Lab全体構造
     Testが自動的にCoverしているため、専用Test追加は不要と判断)。

### Live/Local Validation: このRoundではLive Fetchを一度も試みていない(意図的)

EDINET/TDnetのRoundとは異なり、このRound自身はCompany IR Websiteへの
`curl`等によるLive接続確認を一度も行っていない。理由: EDINET/TDnetは
単一の公開制度APIであり確認対象は接続性のみだったが、Company IRは
企業ごとに異なるWebsiteであり、robots.txt/利用規約を確認しないまま
特定企業のURLへFetchすること自体がこのRound自身が課した`Compliance
CheckResult`原則(未確認ならFail Closed)に反するため。したがって
`COMPANY_IR_LOCAL_VALIDATION_GUIDE.md`はFixture-based Validationのみを
実施し、実在URLへのLive Validationは、Userが個別に対象企業のrobots.txt/
利用規約を確認した上でローカル環境で行うことを前提とする手順のみを
提供した。`implementation_status=SKELETON`のまま(EDINETの`CONNECTED`・
TDnetの`NOT_IMPLEMENTED`いずれとも異なる、実コードはあり疑似Sessionで
Test済みだが実SiteへのLive到達は未実施という中間状態)。

### Source Integration Skill v1 Field Test結果(隠さず記録)

過去の巨大な設計Promptを再注入せず、`SKILL.md`(v1)+ このRound個別の
Task指示のみでCompany IRを実装した結果:

- **A. Skillだけで保たれたRule**: PIT-001〜004(UNKNOWN非0/market_
  public_at!=provider_available_at/market_public_atへのFallback禁止/
  retrieved_atのSafe Lower Bound位置付け)、RAW-001〜002(Immutable・
  Hash不一致からのRevision推測禁止)、EVIDENCE-001〜002(Document!=
  Evidence!=Event・解釈語禁止)、SOURCE-001〜002(推測禁止・Ephemeral
  URL非永続識別子扱い、Company IRでは該当挙動自体は無いが原則として
  適用)。いずれもSkillのRule ID単体を読むだけで、旧Promptを再確認する
  ことなく設計・実装できた。
- **B. Skillに無く、このRound個別のTask指示で追加確認が必要だった
  Rule**: Compliance Gate(robots.txt/利用規約Fail Closed)・認証情報
  らしきURL拒否・HTTP Header Allowlist(いずれも今回のskeptic-reviewer
  Findingで正式に確認された、上記COMPLY-*参照)。
- **C. Company IR固有の事情 vs D. 一般的なSkill Gap**: Bで見つかった
  Gapは**一般的なSkill Gap**と判定した(Company IR固有の事情ではない
  — 将来Newsサイト・Blog等、規制当局が運営しない任意のWebsiteを
  Sourceとする場合には必ず同様のCompliance判断が必要になるため)。
  Company IR固有の事情としては、`publishing_entity`と`disclosure_
  system`(Venue)が同一主体(発行体自身)になるという`DISCLOSURE_
  ARCHITECTURE.md`追記(本Decision冒頭のCommit`ecfb634`参照)のみ。
- **E. Skill v1.1の必要性**: 上記Bを`COMPLY-001〜003`として本Round内で
  既に`SKILL.md`へ反映済み(次Round以降ではv1.1相当の内容を含んだ状態
  から開始できる)。
- **F. Golden Prompt Parity(`GOLDEN_PROMPT_PARITY.md`)への影響**:
  当該Docは4A.5.1-5時点のRequirement-by-Requirement Mappingであり、
  Company IRはそのAudit後に追加されたSourceのため対象外。次回Golden
  Prompt Parity Auditを行う際は`COMPLY-*`も対象へ含める必要がある
  (このRoundでは`GOLDEN_PROMPT_PARITY.md`自体は更新しない、Scope外)。

### Known Limitations

- 実在のCompany IR Websiteへ、このSession・Userのローカル環境いずれ
  からもLive Fetchを一度も実施していない(`implementation_status=
  SKELETON`のまま)。
- Company IR専用の診断Script(EDINET/TDnetのような)は未作成
  (`COMPANY_IR_LOCAL_VALIDATION_GUIDE.md` §F)。
- Compliance確認(robots.txt/利用規約)を自動化する仕組みをこのLabは
  持たない(意図的な設計判断)。どの企業が実際にAutomated Retrievalを
  許可しているかの一覧・DatabaseもこのLabは持たない。
- `entity_id=None`が既定の場合、`disclosure_document_to_evidence()`
  (Common Core、EDINET/TDnetと共有)の既存Fallback挙動により
  `EvidenceRecord.related_codes`が空Tupleになる(skeptic-reviewer
  Finding、上記参照)。Company IR固有の新規Bugではなく、Common Core
  側の既存挙動をこのRoundでは変更しない。
- Historical PIT Reconstructionはできない(今Company IR Pageを取得
  しても、そのDocumentが過去のある時刻から実際にWebsite上で取得可能
  だったことを遡って証明できない)。
- `scripts/lab_source_health.py`のCompany IR向け拡張はこのRoundでは
  行っていない(§31相当、低Cost拡張の余地はあるが本Round Scope外とし、
  Known Limitationとして記録するに留めた)。

### このDecisionでやらないこと

Phase4B-4のCompletion Report後、次Phaseへ進むことなく完全に停止する。
TDnetのStatus(`CODE_COMPLETE_AWAITING_ADDON_LOCAL_VALIDATION`)は
変更していない。Company IRをEvent Engine/News Engine/Monitoring
Engine/全企業Crawlerへ拡張する作業には一切着手していない。

## D0053 追記 — Phase4B-4: Local Live Validation Round、このSessionからのEgress確認結果(EGRESS_BLOCKED)

D0053完了後、ユーザーからLocal Live Validation Round開始の指示があり、
実際にCompany IR URLへのLive Fetchを試みる前段階として、このSession
自身のNetwork Egress可否を先に確認した(D0046/D0047のEDINET/TDnet
Roundと同じ手順)。

### 確認方法と結果

`curl`で以下2件へ接続を試行した:

1. `https://www.google.com/` → `CONNECT tunnel failed, response 403`
2. `https://global.toyota/en/robots.txt`(Live Validation Candidateとして
   検討していた実企業Domainの1つ、Toyota Global IR) → 同じく`CONNECT
   tunnel failed, response 403`

対照として、既知にAllowlistされているHost(`https://pypi.org/`)への
接続は`HTTP_CODE:200`で成功した。Agent Proxy自身の`/__agentproxy/
status`Endpointも`recentRelayFailures`として`connect_rejected`
(`"gateway answered 403 to CONNECT (policy denial or upstream
failure)"`、対象`www.google.com:443`)を記録しており、これは特定の
Company IR Siteに固有の問題ではなく、このSession自体の組織Egress
Policyが任意の外部Host(Company IR Domain含む)への接続を一貫して
拒否していることを意味する。

`/root/.ccr/README.md`(Agent Proxy自身のTroubleshooting Doc)は
「403/407はOrganizationのEgress Policyによる拒否であり、retryや
回避策を試みず、Blockされた事実を報告すること」と明記しているため、
これ以上の接続試行(WebFetch等別経路での回避を含む)は行わなかった。

### このRoundでの結論

- **Compliance確認(robots.txt/利用規約)以前に、このSession自体が
  Company IR Websiteへ技術的に到達できない**(D0046/D0047のEDINET/
  TDnetと同種の`EGRESS_BLOCKED`)。したがってPre-Fetch Compliance
  Report(§4)・Live Fetch(§5)・Offline Replay(§8)・PIT Proof
  (§9)のいずれも実施していない(実施していないことを実施したかの
  ように記録しない、Documentation Integrity原則)。
- 実装Code(`company_ir.py`/`company_ir_normalize.py`)・Test・Skill
  (`COMPLY-001〜003`)への変更は本Roundでは行っていない(Live Fetchが
  一度も実行できていないため、Live Failureから見つかったRegression
  Testも無い)。
- `lib/disclosures/catalog.py`の`build_company_ir_dataset_descriptor()`
  `known_limitations`へ、この確認結果を追記した。
- pit-auditor/skeptic-reviewerはこのRoundでは実行していない(Code/
  Architecture変更が無いため、Reviewer起動コストをかける対象が無い、
  ユーザー指示§14の「小規模Validationで既存Architecture変更が無ければ
  不要なReviewer大量起動はしない」に従う)。

### Completion Classification(ユーザー指示§16準拠)

A〜Dのいずれにも厳密には該当しない(A〜DはいずれもCompliance確認
(robots.txt/利用規約)の可否を前提とした分類だが、本Roundの実際の
制約はそれ以前のNetwork Egress自体である)。最も近い記述は
**B相当だが理由が異なる**: `CODE_COMPLETE_AWAITING_LOCAL_LIVE_
VALIDATION`のまま変更しない(Statusは変更不要、Company IR Catalogの
`implementation_status=SKELETON`も変更しない)。TDnetのStatus
(`CODE_COMPLETE_AWAITING_ADDON_LOCAL_VALIDATION`)は変更していない。

### このDecisionでやらないこと

Crawler化・Company IR Monitoring・PDF Semantic Extraction・Phase4Cへの
着手はいずれも行っていない。TDnet Local Validationも同時に開始して
いない。

## D0054 — Phase4C: Positioning / Supply-Demand Data Foundation(設計・実装)

Positioning/需給Data(信用取引・空売り・投資部門別売買・株主構成等)を
PIT-safe/source-aware/reproducibleな形でこのLabへ取り込むためのData
Foundationを新設した。**Investment Signal(Short Squeeze Score等)・
BUY/SELL判定は一切実装していない**(Data Foundationまで、Phase4C要件
§1/§21)。

### Repository Reality Check

既存`lib.evidence.model`(`RevisionHistory`/`SourceVersion`/
`AvailabilityBasis`/`AvailabilitySemantics`/`ValueAvailability`)・
`lib.fundamentals`(Envelope+Metric分離・`build_revision_histories()`・
`fundamentals_as_of()`パターン)・`lib.schemas.price_data`
(`RawOHLCVBar`/`AdjustedOHLCVBar`、`session_close_at`によるAvailability
規約、`apply_split_adjustments_as_of`等のCorporate Action PIT機構)・
`lib.sources.entity_registry`(PIT-aware Identifier Mapping)を先に確認
した。`lib.sources.catalog.DataCapability.POSITIONING`は既にPhase3D
(D0040)時点で列挙型として存在していた(未使用のまま)。

### Source Candidate Research(data-source-researcher Agent、2026-08-18)

J-Quants V2の`weekly_margin_interest`(信用取引週末残高)・`short-ratio`
(業種別空売り比率)・`short-sale-report`(個別銘柄空売り残高報告)・
`trades_spec`(投資部門別売買状況)、およびJPX直接公開Websiteを調査した。
結果は全てSEARCH-SNIPPET-DERIVED(UNVERIFIED)——このSession自身の
Network Egressが組織Policyにより公式Document URLへ一貫してBlockされて
おり(`EDINET_SOURCE_ONBOARDING.md`と同じ制約)、WebFetchは全て失敗した。
Endpoint Path自体が矛盾する検索結果(`short-sale-report`)、Plan Tier
情報が単一の未検証情報源のみ(`trades_spec`のLight Plan利用可能性)、
Publication Lagが4候補いずれも不明、という状態だった。詳細は
`POSITIONING_ARCHITECTURE.md`「Source候補」節・`VALIDATION_BACKLOG.md`
参照。

### 実装したSource #1のみ、Source #2は明示的に見送り

Candidate Sourceを検証した結果、確信を持って実装できるのは
**Price/Volume-derived Liquidity Metric**(既存J-Quants Price Bar
Connection、Adapter/Field名の新規推測不要)のみと判断した。J-Quants
Positioning Endpoint群はField名・Wire Schema・Publication Lag・Endpoint
Pathのいずれも未確認であり、この状態で実装するとFundamentals(Phase4A)
で実際に発生したField名推測ミスと同種のRiskを繰り返す(Phase4Cユーザー
要件§5「推測禁止」・§28「Specが確認できないFieldはUNKNOWN」に反する)。
ユーザー自身の完了基準(§42-3)が「可能なら2系統目も統合、ただし
Qualityを犠牲にしない」と明示的に許容していたため、Source #2は
`NOT_IMPLEMENTED`のCatalog登録(4件、`lib/positioning/catalog.py`)と
`VALIDATION_BACKLOG.md`への記録のみに留めた。

### Common Positioning Model(新規Versioning機構は作らない)

`lib/positioning/model.py`の`PositioningRecord`はLong-form 1レコード
(entity × metric × period × source)。PIT/Revision管理は`lib.evidence.
model.RevisionHistory`/`SourceVersion`をそのまま再利用し、Positioning
専用の新しいVersioning Primitiveは作らなかった(Fundamentalsと同一の
Primitive)。`lib/positioning/normalize.py`の`build_revision_histories()`
はSource非依存であり、Source固有のAvailability Semanticsは呼び出し側が
`resolve_available_at`Callbackとして渡す設計(normalize.py自身はどの
Sourceの`available_at`計算方法も知らない、将来Source追加時にnormalize.py
を変更する必要が無いようにするため)。

`metric_type`(例: `TURNOVER_VALUE`、`VOLUME_MOVING_AVERAGE_20D`)は
Source固有のまま保持し、共通Scoreへ潰さない(ユーザー要件§31)。

### Source #1: Price/Volume-derived Liquidity(`lib/positioning/derived/price_derived.py`)

`TURNOVER_VALUE`(売買代金、close×volume、未調整`RawOHLCVBar`から単日
算出)と`VOLUME_MOVING_AVERAGE_ND`(トレーリングN日平均出来高、株式分割
調整済み`AdjustedOHLCVBar`から算出、`window`/`minimum_periods`を明示
Parameter化、既定は満window必須)を実装した。Availability(いつ利用可能に
なったか)は`session_close_at(observation_end)`を`AvailabilityBasis.
INFERRED`として使う——これは新しい規約ではなく、既存`lib.schemas.
price_data.provider_event_available_at()`(AdjFactor Corporate Action
Eventの利用可能時刻)や`BacktestEngine`が既に`PointInTimeRecord.
available_at`として採用している確立済みの規約をそのまま再利用したもの。
`market_public_at`は常に`None`/`UNKNOWN`(価格取引そのものに個別の
公表時刻という概念が無いため、確認できないTimestampを推測で埋めない)。

### Evidence Layer(Common Core、新規Primitiveなし)

`lib/positioning/evidence.py`の`positioning_record_to_evidence()`は
`lib.fundamentals.evidence.disclosure_metric_to_evidence()`と同じ
D0049/D0050 PIT Bugfix方針を踏襲する: `source.available_at`には常に
`record.retrieved_at`(Observed Factとしての下限)を使い、
`market_public_at`へのFallbackは行わない。`EvidenceRecord`/
`SourceMetadata`(`lib.evidence.model`)を変更なしで再利用した(Company
IR・Fundamentalsに続き、Provider非依存Common Core設計の3件目の実証)。

### Tests(POS-001〜012、実装からのコピーではなくPhase4C要件から導出)

`13_tests/test_positioning_model.py`(7件)・`test_positioning_price_
derived.py`(13件)・`test_positioning_pit.py`(13件)、合計33件を新規
追加。実Network接続無し、合成Bar Dataのみ使用。Reviewer Pass後、
skeptic-reviewer指摘への対応として`test_positioning_catalog.py`
(7件)を追加、最終合計40件(下記Reviewer Pass節参照)。

### Documentation

`POSITIONING_ARCHITECTURE.md`(新規)・`VALIDATION_BACKLOG.md`(新規、
既存TDnet/Company IR/EDINET Backlog項目 + 新規Positioning候補4件 +
Source #1自身のLocal Real Data Validation未実施を一覧化、重複管理を
避けるため各項目のAuthoritative Docへのリンクのみ保持)。

### このDecisionでやらないこと

J-Quants Positioning Endpoint(信用取引・空売り・投資部門別売買)の
Adapter実装、JPX直接Sourceの実装、いずれも着手していない
(`NOT_IMPLEMENTED`のまま)。Investment Signal化(Short Squeeze Score
等)・Expectations Engine・Portfolio Sizingには一切着手していない。
Continuous Monitoring/Scheduler/Alertは実装していない。

### Reviewer Pass(pit-auditor 1回・skeptic-reviewer 1回、Findingsは全て独立に再確認の上で採否判定)

1. **pit-auditor**: `CLEAN`(Finding無し)。9項目全て(Publication Lag/
   Period-end Leakage・Current-state Leakage・UNKNOWN Fallback・Revision
   誤用・Entity Mapping・Frequency・Determinism・`AvailabilityBasis.
   INFERRED`の妥当性・Regression Scope)を確認済みとして報告。Regression
   確認については「Bash Toolが無くGit Diffを自身で実行できない」という
   限定を自己申告していたため、`git diff --stat`で該当範囲外に変更が
   無いことを別途直接確認した(Company IR/EDINET Roundと同じ手順)。
2. **skeptic-reviewer**: `PASS_WITH_CONCERNS`。7件のFinding(MEDIUM x2、
   LOW-MEDIUM x1、LOW x4)、いずれも独立に再確認した:
   - **[MEDIUM、採用・修正]** `lib/positioning/catalog.py`の5つの
     Descriptor Builderに専用Testが1件も無かった(`lib.fundamentals.
     catalog`/`lib.disclosures.catalog`には`SourceCatalog`統合Testが
     存在する既存慣行から外れていた、CLAUDE.md「新機能・バグ修正には
     必ずテストを追加する」にも反する)。実際にGrepで確認の上、
     `13_tests/test_positioning_catalog.py`(新規7件)を追加した。
   - **[MEDIUM、Decision記録として採用・コード変更はせず]**
     `lib/positioning/normalize.py`の`AvailableAtResolver`Callback
     抽象化(Source固有Availability計算を呼び出し側へ委譲する設計)は、
     `lib.fundamentals.normalize.build_revision_histories()`(固定の
     内部関数`_provider_available_at_and_basis()`を直接呼ぶのみ)の
     単純な再利用ではなく、このRound自身が導入した新しい一般化である、
     という指摘を確認した(実際に非Test呼び出し元は`price_derived.
     resolve_available_at`の1つのみ)。ここに明記する: これは
     Fundamentalsパターンの単純な再利用の主張ではなく、D0054が既に
     Source #2以降(信用取引・空売り・投資部門別売買)それぞれが
     Price-derived Metricとは全く異なるAvailability Semanticsを持ちうる
     ことを見越した意図的な先行一般化である。抽象化自体はCallback 1個の
     追加のみで新しいClass/Schemaを伴わないため、過剰設計とまでは判断
     しなかった(コード変更は行わない)。
   - **[LOW-MEDIUM、Known Limitationとして記録、コード変更はせず]**
     `build_revision_histories()`を同一`series_id`+同一`observation_
     end`のRecordに対して複数回(再処理等で)呼び出した場合、`resolve_
     available_at()`が`observation_end`のみに依存し`retrieved_at`を
     見ないため、`available_at`が同一Timestampになる複数`SourceVersion`
     が生じうる。`RevisionHistory.as_of()`のTie-break(`max()`、Python
     の実装上先勝ち)がList結合順序に依存してしまう、という指摘を確認
     した。この問題は`RevisionHistory`自体(Fundamentalsも含め全Source
     共通のPrimitive)に内在する既存の一般的挙動であり、Positioning固有の
     新規Bugではない。このRoundでは実際の再取り込みPipeline/Scriptを
     一切実装していない(Data Foundationのみ、Ingestion Glueは範囲外)
     ため、この問題が実際に発現する呼び出し経路が現時点で存在しない。
     Known Limitationとして記録するに留め、Ingestion Pipeline実装時に
     再検討する。
   - **[LOW、Known Limitationとして記録]** `build_volume_moving_
     average_records()`が入力`bars`内の`session_date`重複を検証しない
     (重複があれば移動平均へ二重計上されうる)。このLab内の他の価格Bar
     消費関数も同様に「呼び出し元が既に重複排除済み」という前提に立って
     おり(System Boundary以外での検証を追加しない、CLAUDE.md方針)、
     Positioning固有の新規問題ではないと判断し、コード変更はせず前提を
     明記するに留めた。
   - **[LOW、対応不要と判断]** `evidence.py`の`retrieved_at`が
     `session_close_at`より前である可能性を検証していない点、
     `PRICE_DERIVED`と`jquants`という異なる`source_id`がCatalog上で
     Source数の誤解を招きうる点、`VALIDATION_BACKLOG.md`が各行で
     「阻害要因」欄に短い要約を含めている点——いずれもReviewer自身が
     「既存の開示された設計判断」「Catalog UXの観察に留まる」「1行要約は
     許容範囲」と評価しており、独立確認の上で対応不要と判断した。

### 追加Known Limitations(Reviewer Pass後)

- `build_revision_histories()`を同一Series+同一観測期間終了日に対して
  複数回呼び出した場合のTie-break挙動(List結合順序依存)は未対応。
  実際のIngestion Pipelineを実装する際に再検討が必要。
- `build_volume_moving_average_records()`は入力Bar列の`session_date`
  重複を検証しない(上流が重複排除済みという前提)。
- `lib/positioning/catalog.py`の5 Descriptorは`SourceCatalog`への
  実際のWiring(Application起動時の一元登録)がまだ無い(Fundamentals/
  Disclosuresと同じく、既存の慣行のまま)。

## D0055 — Phase4D: Japan Macro Data Foundation(設計、Adapter未実装)

日本のMacro/Economic Data(CPI・GDP・失業率・賃金・政策金利等)を
PIT-safe/revision-aware/reproducibleな形でこのLabへ取り込むためのData
Foundationを新設した。**Economic Forecast・Regime Detection・BUY/SELL
判断は一切実装していない**(Observationまで、Phase4D要件§1/§2)。

### 事前の補足指示(このRound開始直前にユーザーから受領)

External Copilot Reviewが再度Phase4A.5.1へのFIX_BEFORE_IMPLEMENTATION
指摘を行ったが、ユーザーの明示的判断により再オープンしなかった。5件の
指摘(retrieval_mode/retrieval_provenance・EvidenceCandidate provisional
lifecycle・Event Extractor/Indexer runtime assertions・TDnet/EDINET/
J-Quants provider timestamp semantics mapping・available_at==as_ofの
新Tie-breaker)はいずれも「現在Repositoryに存在しないComponentへの
言及」を理由に自動採用しないことが明示され、Reviewer Evidence Standard
(CONFIRMEDには具体的File/Function/Execution Path/Trigger/Impact/
Detectionが必要、"存在するはず"だけでは不可)がこのRound全体に適用される
ことが再確認された。Golden Prompt PartyのRequirement-by-Requirement +
Negative Requirement追跡強化はFuture Improvement Candidateとして記録する
のみに留め、このRound自体のBlockerにはしない。

### Repository Reality Check

`lib.evidence.model`(`RevisionHistory`/`SourceVersion`/`AvailabilityBasis`
/`ValueAvailability`)・`lib.fundamentals`/`lib.positioning`(Phase4Cで
確立したLong-form Record + Source非依存`build_revision_histories()`
Callback Pattern)を先に確認した。

### Source Candidate Research(data-source-researcher Agent、2026-08-18)

e-Stat(CPI・労働力調査)・日本銀行(政策金利)・内閣府/ESRI(GDP QE)・
厚生労働省(賃金)の5候補を調査した。結果は全てSEARCH-SNIPPET-DERIVED
(UNVERIFIED)——このSession自身のNetwork Egressが`e-stat.go.jp`/
`boj.or.jp`/`esri.cao.go.jp`/`mof.go.jp`等の公式Document URLへ一貫して
Blockされており(curlで直接再確認済み、`EDINET_SOURCE_ONBOARDING.md`と
同じ制約)、WebFetchは全て失敗した。最重要のPIT論点(Vintage/Revision-
History問い合わせ機構の有無)についても、5候補いずれからも確証が得られ
なかった(Inconclusive、Leaning Negative——判明したのはBase Year改定時の
「接続指数」によるRebasing/Continuity Patchであり、Vintage Archiveとは
別物)。詳細は`MACRO_ARCHITECTURE.md`「Source候補」節・`VALIDATION_
BACKLOG.md`参照。

### Adapterは1件も実装しない(ユーザー要件§33に基づく正直なStatus)

検索Snippetのみを根拠にAdapterを実装しない、というユーザー要件§33に
従い、このRoundでは5候補全てを`implementation_status=NOT_IMPLEMENTED`
のまま`lib/macro/catalog.py`へ登録し、Validation Status=`DESIGN_
COMPLETE_AWAITING_SPEC_VERIFICATION`を`known_limitations`へ明記した
(Positioning Phase4Cの`NOT_IMPLEMENTED`+Validation Status自由記述
Patternをそのまま踏襲、新規Schema変更は行わない)。

### Common Macro Model(新規Versioning機構は作らない)

`lib/macro/model.py`の`MacroRecord`はLong-form 1レコード
(series × reference_period × source)。PositioningがEntity中心
だったのに対し、MacroはSeries Identity中心になる(§23)ため、
Entity固有Fieldは持たず`series_code`(Provider公式識別子、未確認なら
`None`)を持つ。PIT/Revision管理は`lib.evidence.model.RevisionHistory`/
`SourceVersion`をそのまま再利用し、Macro専用の新しいVersioning
Primitiveは作らなかった(Fundamentals/Positioningと同一のPrimitive)。

**Vintage(1次速報 -> 2次速報 -> 確報)は新概念を発明せず、既存
`SourceVersion`の系列としてそのまま表現できる**、という設計判断が
このRoundの中心的な発見だった。`vintage_label`はSourceが明示的に確認
できた場合のみ保持する自由記述Fieldとし、公開順序だけからの推測は
禁止する(EVIDENCE-003と同じ原則)。

`lib/macro/normalize.py`の`build_revision_histories()`は`lib.
positioning.normalize`と同型のSource非依存`resolve_available_at`
Callback Patternを踏襲する。ただし意図的に**コードとしては共有せず
個別実装**とした——`PositioningRecord.observation_end`と`MacroRecord.
reference_period_end`のようにField名が異なるため、無理にProtocol
抽象化で共通化するとかえって複雑になると判断した(External Copilot
Reviewが直前に警告した「推測だけでArchitectureを増やさない」という
指示にも沿う、過剰な汎用化を避ける判断)。

### Frequency Common Core昇格

`lib.positioning.model.Frequency`はDAILY/WEEKLY/MONTHLY/EVENT_DRIVEN/
UNKNOWNのみで、MacroがGDP(QUARTERLY)等に必要とするMembershipを欠いて
いた。第2の意味が食い違いうるFrequency Enumを`lib/macro`側へ複製する
ことは、このLabがRevisionHistory/SourceVersionについて一貫して避けて
きた「同じ意味のPrimitiveを複数持たない」原則に反する。したがって
`Frequency`を`lib.evidence.model`(Common Core)へ昇格し、QUARTERLY/
ANNUALを追加した(値の意味変更は無し)。`lib.positioning.model`は
Re-exportにより既存呼び出し元との互換性を維持する。既存Positioning
Testを1件、新しいMembership全体を確認する形へ更新した(完全一致
Assertionから部分集合Assertionへ変更)。

### Evidence Layer(Common Core、新規Primitiveなし)

`lib/macro/evidence.py`の`macro_record_to_evidence()`はFundamentals/
Positioningと同じD0049/D0050 PIT Bugfix方針を踏襲する:
`source.available_at`には常に`record.retrieved_at`を使い、
`market_public_at`へのFallbackは行わない。`EvidenceRecord`/
`SourceMetadata`を変更なしで再利用した(Company IR・Fundamentals・
Positioningに続き、Provider非依存Common Core設計の4件目の実証)。

### Tests(MACRO-001〜015、実装からのコピーではなくPhase4D要件から導出)

`13_tests/test_macro_model.py`(12件)・`test_macro_pit.py`(21件)・
`test_macro_catalog.py`(7件)、合計40件を新規追加。実Network接続無し、
合成Record Dataのみ使用。Phase4C(Positioning)のskeptic-reviewer
Findingで「Catalog Descriptor群にTest Coverageが無かった」Gapが指摘
された教訓を活かし、このRoundは最初からCatalog Testを含めた。

### Source Integration Skill v1 Field Test

- **A. Skillだけで守れたRule**: PIT-001〜004(UNKNOWN非0/`market_public_
  at`優先Fallback禁止/`retrieved_at`のSafe Lower Bound位置付け)・
  RAW-002(Hash不一致からのRevision推測禁止)・EVIDENCE-001〜003
  (Document != Evidence != Event、時系列だけからのRelationship推測禁止)
  ・SOURCE-001(Source固有Field意味論を推測しない)——いずれもSkill単体で
  Positioning Phase4Cの経験を踏まえた設計をそのまま踏襲できた。
- **B. Macro固有で追加確認が必要だったRule**: Vintage/Revision Stage
  (Preliminary/Second Preliminary/Final)の扱い方(既存`SourceVersion`で
  表現できるという判断自体はSkillに無く、このRound自身の設計判断)、
  Reference Period vs Release Timingの分離(既存PIT-*Ruleの一般化として
  導出可能だったが、Macro固有の用語[Quarter Leakage等]はUser Task指示
  から得た)。
- **C. Macro固有の事情 vs D. 一般的なSkill Gap**: 上記Bは**Macro固有の
  事情**と判定した(Vintage概念自体は他Sourceには無い、Disclosure/
  Positioningでは複数Versionの意味が「訂正」or「別Metric」のいずれか
  だったが、Macroでは「同一測定対象の精度向上」という第3の意味を持つ
  ため)。ただし「複数Version = 既存RevisionHistoryで表現可能」という
  判断パターン自体は今後他Sourceにも再利用できる可能性があり、Concrete
  Evidence(今回のMacro実例)を伴う一般化候補として記録するに留める
  (このRoundではSkill本文への追記は行わない、Evidence不足のPreliminary
  な段階のため)。
- **E. Skill v1.1の必要性**: 無し(このRoundでは新規Rule追加を行わな
  かった、上記Cの判断)。
- **F. Golden Prompt Parityへの影響**: 無し(このRoundはSkillを変更して
  いない)。

### Known Limitations

- Adapterを1件も実装していない(5候補全て`NOT_IMPLEMENTED`、Validation
  Status=`DESIGN_COMPLETE_AWAITING_SPEC_VERIFICATION`)。
- e-Stat/BOJ/ESRI/総務省/厚労省いずれも公式仕様をこのSessionから直接
  確認できていない(`EGRESS_BLOCKED`、curlで直接再確認済み)。
- Vintage/Revision-History問い合わせ機構の有無(Q5、最重要PIT論点)は
  5候補いずれについてもInconclusive(Leaning Negative)のまま。
- `lib/macro/normalize.py`の`build_revision_histories()`は`lib.
  positioning.normalize`と意図的にコード非共有(Field名の違いにより
  Protocol抽象化はPremature Generalizationと判断)。
- `lib/macro/catalog.py`の5 Descriptorは`SourceCatalog`への実際の
  Wiring(Application起動時の一元登録)がまだ無い(既存の慣行のまま)。
- Forward Snapshot Collector(Vintage観測用)は未実装(Procedure/将来
  要件としてのみ`MACRO_ARCHITECTURE.md`に記録)。

### Reviewer Pass(pit-auditor 1回・skeptic-reviewer 1回、Findingsは全て独立に再確認の上で採否判定)

1. **pit-auditor**: `1 FINDING(highest severity: LOW)`。指摘: `lib.
   evidence.model.RevisionHistory.as_of()`の`max(candidates, key=...)`
   Tie-breakは、複数Versionが同一`available_at`に並んだ場合Python
   `max()`の仕様上「Listで最初に出現した候補」を返す(1次速報・2次速報が
   Date-only Granularityにより偶然同一`available_at`へ解決される場合、
   どちらが返るかはRecordの投入順序に依存する)。実際にコードを読み
   `lib/evidence/model.py:222`の`max()`呼び出しを直接確認した上で、
   Phase4C(Positioning)で発見された同種のTie-break Gapと同一のFinding
   分類(全Capability共通のCommon Core Primitiveの既存挙動であり、この
   Roundが持ち込んだ新規Bugではない)と判断し、Common Core自体の変更は
   行わず、現在の挙動(投入順序依存)を明示的に固定するTestを追加した
   (`test_tie_on_identical_available_at_is_input_order_dependent_known_
   limitation`、`bash b72639a`)。あわせて、pit-auditor自身がBash Tool
   不足のため確認できなかった「意図した範囲外のFile変更が無いこと」を
   `git diff --stat`で別途直接確認した(意図した範囲外の変更は無し)。
2. **skeptic-reviewer**: `PASS_WITH_CONCERNS`。5件のFinding(MEDIUM x2、
   LOW-MEDIUM x1、LOW x1、+Checked Clean多数)、いずれも独立に再確認した:
   - **[MEDIUM、採用・修正]** `build_revision_histories()`は`series_id`
     のみでGroupingし、`macro_as_of()`はGroup内で`available_at`最大の
     1件のみを返す。したがって`series_id`が`reference_period`を含まない
     場合、異なる期間(例: 6月分・7月分CPI)のRecordが同一Seriesへ
     Collapseし、より新しい期間の値しか到達できなくなる、という指摘を
     実際にCode(`normalize.py`の`series_id`単独Grouping、`lib.
     evidence.model`の`as_of()`単一Version返却)を読んで再確認した。
     Fundamentals(`series_id = "|".join([internal_code, metric_type,
     fiscal_year_target, cur_per_type, scope, accounting_standard])`)
     と同じ「series_id構築は呼び出し側/Normalizerの責務、Dataclass自体は
     構造的に強制しない」という既存責務分担そのものは妥当と判断したが、
     この責務をModel Docstringが明記していなかったため、`MacroRecord`
     Docstringへ明記し、失敗Pattern(Collapse)と正しいPattern
     (Period込みSeries ID)の両方を固定するTestを追加した
     (`bash c7fc8f8`)。
   - **[MEDIUM、採用・修正]** 同根の指摘として、`series_id`が
     `seasonal_adjustment`/`metric_name`等の他の区別軸も一意に含まない
     限り、異なるSeries(例: SAとNSA)が同一`series_id`のもとで Silent
     Mergeされうる、という指摘も確認し、同じDocstring追記で対応した
     (区別すべき軸を明示的に列挙)。
   - **[LOW-MEDIUM、対応せず、設計判断として記録]**
     `lib/macro/normalize.py`と`lib/positioning/normalize.py`の
     `build_revision_histories()`が、`event_at`の参照Field名
     (`reference_period_end` vs `observation_end`)以外ほぼ同一実装で
     あり、「Field名の違いにより共通化するとかえって複雑になる」という
     DECISIONS.md記載の理由が、実際の差分の小ささ(属性名1つ)に比べて
     誇張されている、という指摘を確認した。指摘の正確性は認めつつ、
     Positioning Round(4C)の同種Callback Patternについてもコード共有を
     見送った経緯・External Copilot Review直後の「推測だけでArchitecture
     を増やさない」というユーザー指示との整合を優先し、Cross-Capability
     Protocol抽象化は依然として見送る判断を維持した(コード変更はせず、
     このRound内の判断根拠として記録するに留める)。
   - **[LOW、対応せず、Known Limitationとして記録]** MACRO-015の
     禁止語Listが、現在のCode構造(`content`の大半がEnum/日付由来で
     構造的に解釈語混入不可能)に対しては実質的に「常に通過するTest」に
     なっており、唯一のLeakage経路である`metric_name`(自由記述)に
     対しても、Listの語彙が狭い(例: 「上振れ」「下振れ」等の婉曲的
     解釈語は含まない)、という指摘を確認した。Reviewer自身も「現時点で
     実際にExploitされる経路は無い(Adapterが無くmetric_nameは全てTest
     記述のため)」と評価しており、Forward-looking Guardとして許容できる
     と判断し、コード変更はしなかった。将来Adapterが`metric_name`を
     実Provider Textから構築するようになった時点で語彙拡充を再検討する。

### Known Limitations(Reviewer Pass後、追加分)

- `RevisionHistory.as_of()`のTie-break(同一`available_at`の複数Version)
  は投入順序依存(全Capability共通のCommon Core既存挙動、Macro固有では
  ない)。
- `series_id`の一意性(Reference Period・Seasonal Adjustment等を含めた
  構築)は`MacroRecord`が構造的に強制せず、呼び出し側/将来Adapterの責務
  (Fundamentalsと同じ責務分担)。
- `lib/macro/normalize.py`は`lib/positioning/normalize.py`とほぼ同型の
  実装をコードとして共有していない(意図的、Cross-Capability抽象化を
  見送った判断)。
- MACRO-015の禁止語Listは現在のCode構造に対しては構造的に常時通過する
  Testであり、将来`metric_name`が実Provider Textを含むようになった際に
  語彙拡充が必要になる可能性がある。

### このDecisionでやらないこと

Economic Forecast・Regime Detection・BUY/SELL判断・Expectations/
Consensus・Macro Scoring・Sector Rotation Signal・Central Bank NLP・
News・Portfolio Sizing・Automated Trading・Heavy Monitoring・Mass
Source Crawling・Statistical Strategy Validationのいずれにも着手して
いない。TDnet/Company IR/Positioningの既存Validation Backlogは同時に
消化していない。Phase4Aへの再着手は行っていない。

## D0056 — Phase4E-1: Global Market Data Foundation(設計、Adapter未実装)

海外の株価指数・為替・国債利回り・コモディティ・Volatility Indexを
PIT-safe/timezone-aware/source-aware/reproducibleな形でこのLabへ取り込む
ためのData Foundationを新設した。**Market Regime判定・Investment Signal
・日本株結論(「NASDAQ下落=日本IT株SELL」等)は一切実装していない**
(Observationまで、Phase4E-1要件§1/§2)。

### Phase4E全体のSplit

Phase4E(Global Market/News/Consensus統合)は4分割(4E-1 Global Market
Data・4E-2 Japan News・4E-3 Global News・4E-4 Consensus/Expectations
Inputs)されたユーザー指示に従い、このRoundは**4E-1のみ**を対象とし、
News/Consensusには着手していない。

### Repository Reality Check

`lib.market_calendar`(日本市場の休日判定、Timezone処理は固定UTC+9
Offset)・`lib.evidence.model`(`RevisionHistory`/`SourceVersion`/
`AvailabilityBasis`/`ValueAvailability`/`Frequency`)・`lib.positioning`/
`lib.macro`(Long-form Record + Source非依存`build_revision_histories()`
Callback Pattern)を先に確認した。`lib.sources.catalog.DataCapability.
GLOBAL_MARKET`はPhase3D時点で既に定義済み(未使用のまま)だったため
新規Enum追加不要だった。既存Repositoryに海外市場Dataへの接続は一切無く、
Positioningの Price-derived Seriesのような「ゼロリスクで再利用できる
既存接続」に相当するものが無かった。

### Source Candidate Research(data-source-researcher Agent、2026-08-18)

FRED(セントルイス連銀)・ECB(Frankfurter経由)・CBOE・US Treasury・Yahoo
Finance(`yfinance`)・Alpha Vantage・Twelve Data・Nasdaq Data Link等を
調査した。結果はほぼ全てSEARCH-SNIPPET-DERIVED(UNVERIFIED)——
`fred.stlouisfed.org`/`home.treasury.gov`/`api.fiscaldata.treasury.gov`/
`www.cboe.com`/`www.alphavantage.co`/`stooq.com`/`www.ecb.europa.eu`
等へのWebFetchは全て失敗した(`EGRESS_BLOCKED`)。唯一直接読めたのは
`pypi.org`/`github.com`経由の`fredapi`/`yfinance`/Frankfurter Wrapperの
README(いずれも第三者OSS Wrapperの説明であり、一次Provider文書ではない)。

**FRED**が「単一APIキーでEquity Index/FX/Rate/Volatilityを横断できる
Umbrella候補」として最優先で推奨された。特筆すべき所見: (1) FRED上の
`SP500`/`DJIA`はS&P DJIとの2014年Licensing Agreementにより過去10年分
Rolling Windowにしかアクセスできない(複数独立Snippetで収斂)、(2)
FRED/ALFRED APIが`realtime_start`/`realtime_end`によるVintage Query
機構を持つという記述(複数第三者Wrapper経由で収斂、これまでのLab
Sourceの中で最も具体的な前向きPIT保証候補)、(3) CBOE VIXのRTH算出
Windowは9:30am-4:15pm ET(Closeは4:15pm ETでありEquity市場4:00pm Closeと
異なる)、(4) FX(USD/JPY・EUR/USD)はFRED H.10由来の「NY正午Buying Rate」
という歴史的記述と、ECB Frankfurter経由の「16:00 CET Reference Rate
(取引用途非推奨とECB自身が明記)」という、性質の異なる2種類のOfficial
Reference Rateが見つかった——どちらも市場実勢Rateとは別概念であり
混同しない。詳細は`GLOBAL_MARKET_ARCHITECTURE.md`「Source候補」節・
`VALIDATION_BACKLOG.md`参照。

### Adapterは1件も実装しない(ユーザー要件§8に基づく正直なStatus)

検索Snippetのみを根拠にAdapterを実装しない、というユーザー要件に従い、
このRoundでは5候補(`fred_sp500`/`fred_dexjpus`/`fred_dexuseu`/
`fred_dgs10`/`fred_vixcls`)全てを`implementation_status=NOT_IMPLEMENTED`
のまま`lib/global_market/catalog.py`へ登録し、Validation Status=
`DESIGN_COMPLETE_AWAITING_SPEC_VERIFICATION`を`known_limitations`へ
明記した(Positioning Phase4C/Macro Phase4Dと同じPattern踏襲)。

### Common Global Market Model(新規Versioning機構は作らない)

`lib/global_market/model.py`の`GlobalMarketRecord`はLong-form 1レコード
(series × session_date × source)。PIT/Revision管理は`lib.evidence.model.
RevisionHistory`/`SourceVersion`をそのまま再利用し、Global Market専用の
新しいVersioning Primitiveは作らなかった(Fundamentals/Positioning/
Macroと同一のPrimitive、4件目の実証)。

**Timezone/DSTがこのRound最大の設計論点だった**。`lib.market_calendar`の
固定UTC+9 Offset方式は日本にDSTが無いため正しいが、米国/欧州市場への
再利用は誤り(DST期間中は1時間ズレる)と判断し、`GlobalMarketRecord.
market_timezone: str`にIANA Timezone名を保持させ、実際のAvailability
判定は`zoneinfo.ZoneInfo`でDST-aware datetimeを構築する設計とした
(`lib.market_calendar`の拡張ではなく、意図的に独立した設計)。1月
(EST, UTC-5)と7月(EDT, UTC-4)で実際にUTC Offsetが異なることをTestで
直接検証した(`GLOBAL-003`)。

`IndexReturnType`(PRICE_RETURN/TOTAL_RETURN/NET_RETURN)・`PriceType`
(SPOT/FRONT_MONTH_FUTURES/CONTINUOUS_FUTURES)・`AdjustmentStatus`
(ADJUSTED/UNADJUSTED/PROVIDER_TRANSFORMED)は、Macroの`SeasonalAdjustment`
と同じ正当化根拠(Source固有Field名Mappingではなく、複数Sourceに横断
して現れる経済的に意味のある構造的区別軸)によりCommon Model Fieldへ
昇格させた。

`lib/global_market/normalize.py`の`build_revision_histories()`は
`lib.positioning.normalize`/`lib.macro.normalize`と同型のSource非依存
`resolve_available_at`Callback Patternを踏襲し、意図的にコード非共有
(Field名の違い、Phase4C/4D双方で既に判断済みの方針を維持)とした。

### series_idはCaller/Adapterの責務(Macro D0055の教訓を先取り適用)

Macro Phase4Dのskeptic-reviewerが発見した「`series_id`がReference
Periodを含まないとCollapseする」Findingと同型の失敗モードが、Global
Marketでは`session_date`について起こりうると判断し、今回は独立して
発見されるのを待たず、実装と同時に`GlobalMarketRecord`Docstringへ
責務を明記し、`test_series_id_without_session_date_causes_cross_
session_collapse_known_limitation`としてPinning Testを追加した(D0055
Findingの再発防止を実装時に先取りした初めてのケース)。

### Evidence Layer(Common Core、新規Primitiveなし)

`lib/global_market/evidence.py`の`global_market_record_to_evidence()`は
Fundamentals/Positioning/Macroと同じD0049/D0050 PIT Bugfix方針を踏襲
する: `source.available_at`には常に`record.retrieved_at`を使い、
`market_public_at`へのFallbackは行わない。`EvidenceRecord`/
`SourceMetadata`を変更なしで再利用した(5件目の実証)。

### Japan Decision-Time Leakage(ユーザーが最も重視した論点)

`global_market_as_of()`は`decision_at`がどのTimezoneのtz-aware
datetimeでも受け取り、Python datetime比較の内部UTC正規化にPIT判定を
委譲する設計とした(独自のTimezone変換Logicを実装しない)。同一瞬間を
UTC表現とJST表現で渡しても判定結果が一致すること(`GLOBAL-002`)、
日本時間の同日朝には前日の米国市場Closeがまだ観測不可能であり翌朝には
観測可能になること(`GLOBAL-001`)を直接Testで検証した。

### Tests(GLOBAL-001〜014、実装からのコピーではなくPhase4E-1要件から導出)

`13_tests/test_global_market_model.py`(15件)・
`test_global_market_pit.py`(20件)・`test_global_market_catalog.py`
(9件)、合計44件を新規追加。実Network接続無し、合成Record Dataのみ
使用。Positioning/Macroのskeptic-reviewer Findingで「Catalog Descriptor
群にTest Coverageが無かった/後追いだった」Gapが指摘された教訓を活かし、
このRoundは最初からCatalog Testを含めた。

### Known Limitations

- Adapterを1件も実装していない(5候補全て`NOT_IMPLEMENTED`、Validation
  Status=`DESIGN_COMPLETE_AWAITING_SPEC_VERIFICATION`)。
- FRED/ECB/CBOE/US Treasuryいずれも公式仕様をこのSessionから直接確認
  できていない(`EGRESS_BLOCKED`)。
- FRED/ALFREDのVintage Query機構(`realtime_start`/`realtime_end`)は
  最も有望な前向きPIT保証候補だが、実際に文書通り機能するかはこの
  Roundでは未確認(次の最優先検証項目)。
- `lib/global_market/normalize.py`は`lib/positioning/normalize.py`/
  `lib/macro/normalize.py`とほぼ同型の実装をコードとして共有していない
  (意図的、Cross-Capability抽象化を見送った判断の3件目)。
- Continuous FuturesのRoll Methodology・Total Return Index算出方法は
  未実装(`PriceType`/`IndexReturnType`という区別のFieldのみ用意)。
- `lib/global_market/catalog.py`の5 Descriptorは`SourceCatalog`への
  実際のWiring(Application起動時の一元登録)がまだ無い(既存の慣行の
  まま)。

### Reviewer Pass(pit-auditor 1回・skeptic-reviewer 1回、Findingsは全て独立に再確認の上で採否判定)

1. **pit-auditor**: `4 FINDINGS(highest severity: HIGH)`。4件とも実際に
   コードを読み・再現Scriptを実行して独立に再確認した上で対応した。
   - **[HIGH、採用・修正]** `market_timezone`は非空Checkのみで、実際に
     IANA Timezone Databaseで解決可能かも、DSTを正しく反映するZoneかも
     検証していなかった。`ZoneInfo("EST")`が実際にJuly/Januaryとも
     固定UTC-5を返す(このRoundが排除しようとした`lib.market_calendar`
     固定Offsetと同じ誤りを再現する)ことを直接実行して確認した。
     `GlobalMarketRecord.__post_init__`へ、`ZoneInfo(...)`で解決可能か
     つ`"UTC"`またはArea/Location形式(`"/"`を含む)であることを要求する
     Validationを追加し(`bash ec35014`)、Pinning Test(`test_fixed_
     offset_legacy_timezone_alias_rejected`)を追加した。
   - **[HIGH、独立に再確認の上でCommon Core既存挙動と判定、Pinning Test
     のみ追加]** `global_market_record_to_evidence()`経由で`lib.
     evidence.retrieval.filter_usable_at()`(既に稼働中のCross-Capability
     Evidence取得経路)へ渡した場合のPIT判定は`record.retrieved_at`のみを
     基準にし、`global_market_as_of()`が使うDST-aware Session Close
     Resolverを一切参照しない、という指摘を実際にCode(`evidence.py`の
     `available_at=record.retrieved_at`、`lib/evidence/model.py`の
     `is_usable_at`)を読んで再現Testで確認した。ただし同じ構造の
     `retrieved_at`基準Fallback(PIT-003/PIT-004原則そのもの)は
     `lib/positioning/evidence.py`(既にCONNECTEDなAdapterを持つ)・
     `lib/macro/evidence.py`にも同一に存在すると確認したため、これは
     このRoundが持ち込んだGlobal Market固有のBugではなく、Evidence
     Layer全体に共通するCommon Core既存Patternと判断した。Common Core
     (`lib/evidence/`)自体の変更、または3 Capability全てへの変更は
     このRoundのScope外(Global Market固有の具体的Evidenceのみに基づく
     Architecture拡張をしない、というユーザー指示に反する)と判断し、
     Common Core自体は変更せず、乖離を`test_global_market_as_of_and_
     evidence_filter_usable_at_can_disagree_known_limitation`として
     固定した(`bash ec35014`)。将来、Evidence Layer全体のPIT Gate設計を
     Capability横断で見直す価値がある候補として`VALIDATION_BACKLOG.md`
     へ記録する。
   - **[MEDIUM、採用・修正]** `observation_time`(tz-aware)と`session_date`
     +`market_timezone`の組み合わせが構造的に矛盾しうる(例:
     `observation_time`をmarket_timezone基準のLocal日付へ変換すると
     `session_date`と異なる暦日になる)という指摘を実際に構築・確認した
     (UTC 2026-08-19 05:00はNY Localでは8/19 01:00になり、
     `session_date=8/18`とは矛盾する)。`__post_init__`へCross-field
     Validationを追加し(`bash ec35014`)、Pinning Testを追加した。
   - 4件目の指摘(`RevisionHistory.as_of()`のTie-break、同一`available_at`
     ケース)はMacro D0055で既に確認済み・Pinning済みのCommon Core既知
     挙動が本Moduleにも構造的に適用されることを再確認したもので、
     Global Market固有の新規Findingではない、とpit-auditor自身が明記
     している(LOW)。Global Market自身の`_us_close_resolver`Patternの
     元では同一`session_date`のRecordがこのTie-breakへ実際に到達しうる
     ことを示すPinning Testが無かった点のみをGapとして認め、追加は
     見送った(GLOBAL-007の`series_id`未区別Pinning Testが実質的に同型の
     Tie-break挙動を既にExerciseしているため、重複Testを追加する必要は
     無いと判断)。
2. **skeptic-reviewer**: `PASS_WITH_CONCERNS`。1件のMEDIUM・2件のLOW、
   いずれも独立に再確認した:
   - **[MEDIUM、採用・修正]** 「series_id session_date Collapse Lessonを
     先取り適用した」という主張は`session_date`軸についてのみ真であり、
     `model.py`Docstring自身が挙げる他の軸(`index_return_type`/
     `price_type`/`currency`)には同型のPinning Testが1件も無かった、
     という指摘を、実際に全44 Testを読んで(`index_return_type`/
     `price_type`/`currency`を同一`series_id`で構築するTestが存在しない
     ことをgrepでも確認)採用した。`index_return_type`軸について
     Pinning Test(`test_series_id_without_index_return_type_causes_
     cross_type_collapse_known_limitation`)を追加し(`bash a5bffec`)、
     `price_type`/`currency`軸は個別Test未追加のままKnown Limitationとして
     Docstringに明記した。
   - **[LOW、採用・修正]** `instrument_category`と`index_return_type`/
     `price_type`の組み合わせが経済的に整合しているかの構造検証が無い、
     という指摘を確認した。これは`series_id`一意性と同じ既存の責務分担
     (呼び出し側/将来Normalizerの責務)であり偽の保証はしていないと
     判断したが、明示していなかったため`model.py`Docstringへ追記した
     (`bash a5bffec`)。
   - **[LOW、対応せず、Known Limitationとして記録]** GLOBAL-010の従来
     Testが「DocumentRelationship非Import」という構造Checkのみで、
     「Raw値変更だけではRevisionと自動判定しない」という実質的な主張を
     直接検証していなかった、という指摘を確認し、実質的な検証を行う
     新Test(`test_global010_raw_value_change_for_same_series_and_
     session_does_not_set_is_correction`)を追加した上で、従来の構造
     Testも(別の有効な確認事項として)維持した(`bash a5bffec`)。

### このDecisionでやらないこと

Market Regime判定・Investment Signal・BUY/SELL判断・Cross-Asset Signal・
Portfolio Sizing・Continuous Futures Engine・News NLP・Automated
Tradingのいずれにも着手していない。Japan News(4E-2)・Global News
(4E-3)・Consensus/Expectations Inputs(4E-4)には進んでいない。TDnet/
Company IR/Positioning/Macroの既存Validation Backlogは同時に消化して
いない。

## D0057 — Cross-Capability PIT Gate Consistency Review(調査のみ、Validation Backlog #21の解消)

Phase4E-1(D0056)のpit-auditorが報告したValidation Backlog #21
(「Global Marketの`as_of()`経路とEvidence経路のAvailability Semanticsに
差がある」)のみを調査した。**Phase4E-2へは進んでいない。** 差があること
自体をBugと決めつけず、既存Decision(D0042/D0049/D0050)を先に読んだ上で、
実Code(6 Capability: Fundamentals/Disclosures/Positioning/Macro/Global
Market + `lib/evidence/`共通層)のExecution Pathを直接追跡し、Classification
(NO_BUG/SAFE_BUT_UNCLEAR/CURRENT_DEFECT/ARCHITECTURE_GAP)を決定した。

### §1 既存Decisionの再確認(D0042/D0049/D0050)

D0042が既に「Market Information Study(A系統、`market_public_at`)」と
「Reproducible System Simulation(B系統、`provider_available_at`相当、
このLabのPIT判定の既定基準)」を区別し、`SourceMetadata`のDocstringが
`available_at`を「provider_available_at相当」と明記していることを確認した
(`lib/sources/catalog.py:80`)。D0049/D0050は「`market_public_at`への
Fallback禁止、`retrieved_at`はObserved Safe Availability Timestamp」を
確立した。この2つのDecisionはいずれも「Evidence経路のavailable_atが
どう計算されるべきか」を扱っており、「as_of経路の`resolve_available_at`
がSession/Period完了時刻を推定する場合、それとEvidence経路がどう関係
するか」は扱っていなかった——D0057はこの未検討だった接点を扱う。

### §2 実Code確認(File/Function/Timestamp Semantics)

| Capability | as_of経路のavailable_at生成 | Evidence経路のavailable_at生成 |
|---|---|---|
| Fundamentals | `lib/fundamentals/normalize.py::_provider_available_at_and_basis()` — `market_public_at`優先(Anchor)、Basis常にUNKNOWN(既定で`as_of()`除外) | `lib/fundamentals/evidence.py::disclosure_metric_to_evidence()` — 常に`envelope.retrieved_at`(D0049で確定) |
| Disclosures | `lib/disclosures/normalize.py::_provider_available_at_and_basis()` — 同上Pattern、TDnetは`market_public_at`にEXACT Basisを持つため`disclosures_as_of()`既定(PROVIDER_AVAILABLE_AT系統)では逆に**常に除外**される(provider_available_atはUNKNOWNのまま) | `lib/disclosures/evidence.py::disclosure_document_to_evidence()` — `provider_available_at`確認済みなら優先、無ければ`document.retrieved_at`(D0050で確定) |
| Positioning | `lib/positioning/derived/price_derived.py::resolve_available_at()` — `session_close_at(observation_end)`、Basis=INFERRED(既定で`as_of()`に含まれる) | `lib/positioning/evidence.py::positioning_record_to_evidence()` — 常に`record.retrieved_at` |
| Macro | 呼び出し側が渡す`resolve_available_at`(このRound未実装Adapterのため実例なし) | `lib/macro/evidence.py::macro_record_to_evidence()` — 常に`record.retrieved_at` |
| Global Market | 同上(未実装Adapter) | `lib/global_market/evidence.py::global_market_record_to_evidence()` — 常に`record.retrieved_at` |

**Positioningのみが実際にConnectedなAdapter(J-Quants Price経由)を持つ**
ため、これが最も具体的な確認対象になった。`lib/data_sources/jquants.py`
は`retrieved_at=datetime.now(UTC)`(実際のHTTP Fetch時刻)を設定しており、
これがSession Closeより前になることを構造的に禁止する仕組みは無い
(例えば取引時間中にDaily Quotesを取得した場合、当日分の未確定行が
含まれうる)。

**共通層の構造的差異(重要)**: `lib.evidence.model.SourceVersion`
(as_of経路)は`availability_basis`(EXACT/OBSERVED/INFERRED/UNKNOWN)を
持ち、`RevisionHistory.as_of()`はUNKNOWNを既定除外する。一方
`lib.sources.catalog.SourceMetadata`(Evidence経路)には`availability_
basis`に相当するField自体が存在しない(`dataclasses.fields()`で直接
確認、`test_evidence_record_source_metadata_has_no_availability_basis_
field`)。したがってEvidence経路には「この値は推定である」ことを示す
構造的な手段が無く、`retrieved_at`をそのまま確定値として扱う。

**Repository Reality Check(重要な否定的事実)**: `positioning_record_to_
evidence`/`disclosure_metric_to_evidence`/`disclosure_document_to_
evidence`/`macro_record_to_evidence`/`global_market_record_to_evidence`
のいずれも、また`lib.evidence.retrieval.retrieve_evidence()`/`filter_
usable_at()`も、Repository Root直下の`scripts/`(`Japanese_Equity_Lab/`
配下ではない。`Japanese_Equity_Lab/scripts/`というDirectoryは存在しない)・
Root直下の`app.py`(既存Screening Tool、`core/`を使う別Toolであり
`Japanese_Equity_Lab/lib`とは無関係)のいずれからも一切呼び出されていない
(`grep`で確認済み、pit-auditorが独立に`Japanese_Equity_Lab/lib`を実際に
Importしている4件のRoot `scripts/*.py`——`lab_source_health.py`/
`jquants_financial_summary_diagnostic.py`/`fetch_jquants_local_snapshot.py`
/`jquants_lab_pipeline.py`——を個別に再確認し、いずれも該当Functionを
Importしていないことを確定した、D0057 Reviewer Pass参照)。`*_as_of()`
系関数群も同様に本番未接続。**唯一実際に配線されているPIT判定Pipeline
(`scripts/jquants_lab_pipeline.py` → `lib.backtest.engine.BacktestEngine`)
は、`lib.point_in_time.PointInTimeRecord`という別の・より古いPrimitive
(単一の`available_at=session_close_at(...)`のみを使う、Evidence/as_of
二重推定Patternとは無関係)を使っており、このRoundが調査した対立構造
そのものには触れていない**(pit-auditor Finding、D0057 Reviewer Pass、
ARCHITECTURE_GAP判定を補強する追加証拠)。つまり**このLabのEvidence/
as_of層全体が、現時点では実際に配線された本番Pipeline(Backtest
System B)を持たない、Library Codeのみの状態**である。

### §3 Capability Matrix(Timestamp Semantics)

| Capability | Observation timestamp | Published timestamp | Provider availability | Retrieved timestamp | Canonical available_at(as_of) | Evidence available_at | as_of visibility rule | AvailabilityBasis |
|---|---|---|---|---|---|---|---|---|
| Fundamentals | `FundamentalMetric`の`fiscal_year_target`等(期間概念、時刻ではない) | `envelope.market_public_at`(DiscDate/DiscTime由来、Basis=EXACT/UNKNOWN) | UNKNOWN(未観測) | `envelope.retrieved_at` | `market_public_at`優先Anchor、Basis常にUNKNOWN | `retrieved_at`固定 | `RevisionHistory.as_of()`、Latest-wins | as_of: UNKNOWN固定。Evidence: Field無し |
| Disclosures | `DisclosureDocument`の開示対象期間 | `document.market_public_at`(TDnetはEXACT、EDINETはUNKNOWN) | `document.provider_available_at`(常にUNKNOWN、現行Normalizerでは未確認) | `document.retrieved_at` | 既定(PROVIDER_AVAILABLE_AT系統)は`provider_available_at`のみ参照、UNKNOWNのため常に除外 | `provider_available_at`確認済みなら優先、無ければ`retrieved_at` | `disclosures_as_of()`、Set Filter(Latest-winsではない) | as_of: `market_public_at_basis`/`provider_available_at_basis`。Evidence: Field無し |
| Positioning | `observation_start`/`observation_end`(Bar日) | `record.market_public_at`(常に`None`、Price-derivedでは未使用) | UNKNOWN(未観測、Fieldは無くBasisのみ`resolve_available_at`が付与) | `record.retrieved_at`(実HTTP Fetch時刻) | `session_close_at(observation_end)`、Basis=INFERRED | `retrieved_at`固定 | `positioning_as_of()`、Latest-wins | as_of: INFERRED(既定で含む)。Evidence: Field無し |
| Macro | `reference_period_start`/`end` | `record.market_public_at` | 未実装Adapterのため実例なし | `record.retrieved_at` | 呼び出し側実装依存(未実装) | `retrieved_at`固定 | `macro_as_of()`、Latest-wins | as_of: 呼び出し側依存。Evidence: Field無し |
| Global Market | `session_date` | `record.market_public_at` | 未実装Adapterのため実例なし | `record.retrieved_at` | 呼び出し側実装依存(未実装、Phase4E-1では`_us_close_resolver`がTest内のみ存在) | `retrieved_at`固定 | `global_market_as_of()`、Latest-wins | as_of: 呼び出し側依存。Evidence: Field無し |

### §4 System A / System B / 第三の概念(Market Observation Completion Time)

D0042のSystem A(`market_public_at`、公表時刻)/System B
(`provider_available_at`相当、`available_at`)の2分類は、Disclosure的
Event(会社が特定時刻に開示する)を念頭に設計されていた。Positioning/
Macro/Global Marketの`resolve_available_at`Pattern(`session_close_at`
等)は、**どちらでもない第三の概念**を扱っている: ユーザーTask仕様§3の
「Market Observation Completion Time」——市場という制度がその観測を
確定させた時刻(東証の大引け等)——である。これは`market_public_at`
(特定Entityが能動的に公表する行為)ではなく、`retrieved_at`(このLabが
実際に取得した行為)でもない、市場構造由来の第三の時刻概念である。

**`lib.schemas.price_data.provider_event_available_at()`のDocstring
(既存、Phase3A由来)は、これを明示的にSystem Bの代理として扱う設計判断を
既に記録していた**: 「このEventの存在がResearch Labにとって知り得るのは、
その日のBarデータ自体が取得可能になる時刻(=市場のその日の大引け)と
同じである」。すなわち、**Session Close推定はSystem Bの推定戦略の1つ
として意図的に選ばれたものであり、System Aでも第四の概念でもない**。
`AvailabilityBasis.INFERRED`(EXACTではない)というTagが、この推定の
性質(確認されたProvider Timestampではなく、市場構造からの推論)を
正確に表現している。

**結論**: as_of経路(Session Close推定)とEvidence経路(`retrieved_at`
Observed Fact)は、**同じTarget概念(System B)を指す、2つの独立した
推定戦略**である。「本来同じ時計を表すべきか」(ユーザーTask仕様§2C)への
回答は**Yes**——両方ともSystem Bの推定である。「異なるなら、意図された
Layer separationか」(§2D)への回答は**部分的にYes**: 推定戦略が異なる
こと自体は意図的な設計(EXACT Timestampが無い場合の代替手段として
両方とも正当)だが、**2つの推定戦略が構造的に整合する(例:
`retrieved_at >= available_at`が常に成り立つ)ことを保証する仕組みは
存在しない**——これは意図されたLayer Separationではなく、単に「まだ
検討されていなかった接点」である。

### §5 Failure Example(実際にTestで再現)

Positioning(実Adapter)で、`retrieved_at`がSession Closeの6時間前
(例: 取引時間中のBatch取得、または将来Providerが未確定Intraday値を
返すケース)である場合:

- `positioning_as_of()`(as_of経路): Session Close前として正しく`None`
  を返す。
- `positioning_record_to_evidence()` → `filter_usable_at()`
  (Evidence経路): `retrieved_at`のみを基準にするため、同じ`decision_at`
  で誤って「利用可能」と判定する。

逆に`retrieved_at`がSession Closeの後(=このLabの現行運用が実際に想定
する通常の順序)であれば、Evidence経路はas_of経路より**常に保守的**
(遅い、または同じ)になり、乖離しない(`test_evidence_path_agrees_
with_as_of_path_when_retrieved_after_session_close`で確認)。

### §6 Classification: D. ARCHITECTURE_GAP

- **NO_BUGではない**: 両経路は「異なる意味」ではなく「同じTarget概念
  (System B)への異なる推定戦略」であり、それらが構造的に整合する保証が
  無いことは単なる仕様上の相違として片付けられない。
- **CURRENT_DEFECTではない**: §2で確認した通り、Evidence経路・as_of
  経路のいずれも、実際に本番`scripts/`・`app.py`から呼び出されている
  Execution Pathが現在存在しない。両者を連結し実際にPIT判定へ使う
  Consumerが無いため、「現在誤った投資判断・誤ったBacktest結果を生んで
  いる」というCURRENT_DEFECTの要件(具体的Execution Path上のTrigger/
  Impact)を満たさない。
- **ARCHITECTURE_GAP**: 「現在Leakageはないが、将来統合時に意味論衝突が
  起こる」に該当する。将来Backtest System B(Evidence経由でPIT判定する
  実際のPipeline)を配線する際、または`retrieve_evidence()`を本番接続
  する際に、この2経路のどちらを「正」とするかを明示的に決めないと、
  同じ`GlobalMarketRecord`/`PositioningRecord`について矛盾した
  Availability判定が起こりうる。
- SAFE_BUT_UNCLEARではない(単なるDocumentation不足ではなく、実際に
  Testで異なる結果を再現できる構造的な相違であるため、より強い
  ARCHITECTURE_GAPに分類する)。

### §7 このRoundでのCode変更方針: なし(Common Core非変更)

分類がARCHITECTURE_GAPであるため、ユーザー指示§10「ARCHITECTURE_GAPなら
原則Backlogへ」に従い、**`lib/`配下のいずれの本番Codeも変更しない**
(`git status`で確認: 新規Test File 1件のみ)。特に以下は行っていない:

- `EvidenceRecord`/`SourceMetadata`への`availability_basis`相当Field
  追加(新Schema拡張、ユーザー指示§11で明示的に禁止)。
- Evidence経路のavailable_at計算をas_of経路のResolverと連携させる変更。
- 2経路のどちらかを「正」と決める設計判断(これは将来Backtest System B
  設計時にユーザーの判断を仰ぐべき論点であり、このRoundの調査だけでは
  決定しない)。

### §8 Tests(Semantic Contractの固定、Timestampの一致を強制するTestではない)

`13_tests/test_pit_gate_cross_capability_semantics.py`(新規、6件):

1. `test_as_of_path_available_at_is_independent_of_retrieved_at` —
   as_of経路がSession Closeのみに依存し`retrieved_at`を無視することの
   構造確認(Positioning実Adapter)。
2. `test_evidence_path_available_at_is_independent_of_session_close` —
   Evidence経路が`retrieved_at`のみに依存しSession Closeを無視すること
   の構造確認(Positioning実Adapter)。
3. `test_evidence_path_leaks_earlier_than_as_of_path_when_retrieved_
   before_session_close` — Failure Exampleの直接再現(§5)。
4. `test_evidence_path_agrees_with_as_of_path_when_retrieved_after_
   session_close` — Well-behaved Orderingでは乖離しないことの確認
   (Failure Exampleとの対比)。
5. `test_evidence_record_source_metadata_has_no_availability_basis_
   field` — `SourceMetadata`に`availability_basis`相当Fieldが構造的に
   存在しないことの確認(`dataclasses.fields()`直接検査)。
6. `test_global_market_records_the_same_divergence_pattern_
   independently` — Global Marketでも同型のPatternが再現することの
   最小Sanity Check(D0056の既存Pinning Testと重複させず、Positioning/
   Global Marketで同型であること自体の確認に限定)。

### §9 Documentation変更

`DECISIONS.md`(このEntry)のみ。`lib/`配下のDocstring変更は行っていない
(§7参照、Common Core非変更方針のため)。

### §10 Validation Backlog Disposition

`VALIDATION_BACKLOG.md`行21(「Evidence Layer PIT Gate Capability横断
レビュー」)を、D0057の調査完了を反映する形で更新した(削除はしない
——ARCHITECTURE_GAPは「対応済み」ではなく引き続きBacklog項目として残す、
ユーザー指示§10「原則Backlogへ」に従う。ただし内容を「未調査」から
「調査完了・設計判断待ち」へ更新し、この結論[D0057]を指すよう改訂)。

### §11 Reviewer Pass(pit-auditorのみ、ユーザー指示§13に従う)

`pit-auditor`(Read-only)を実施。`3 FINDINGS(highest severity: LOW)`、
いずれも独立に再確認の上で採否判定した:

1. **[LOW、採用・修正]** `test_evidence_path_agrees_with_as_of_path_
   when_retrieved_after_session_close`という名称は、実際にはTest本体の
   中間Case(`decision_at_between`)がas_of経路とEvidence経路の**不一致**
   (as_of経路のみ利用可能と判定)を示しており、「一致する」という名称は
   不正確、という指摘を実際にTest本体を読んで確認した。名称を`test_
   evidence_path_never_leaks_earlier_than_as_of_path_when_retrieved_
   after_session_close`へ修正し、Docstringも「一致」ではなく「Leakageの
   方向が`retrieved_at < available_at`の場合に限られる」という正確な
   主張へ書き直した(`bash`未Commit、このRound内で修正)。
2. **[LOW、採用・修正]** D0057本文が「`scripts/`・`app.py`」とだけ記述し、
   これらがRepository Root直下(`Japanese_Equity_Lab/`配下ではない)に
   あること、`app.py`が実際には無関係な既存Screening Toolであることを
   明記していなかった、という指摘を確認した。pit-auditor自身が独立に
   Root直下`scripts/*.py`のうち`Japanese_Equity_Lab/lib`を実際にImport
   する4件(`lab_source_health.py`/`jquants_financial_summary_
   diagnostic.py`/`fetch_jquants_local_snapshot.py`/`jquants_lab_
   pipeline.py`)を特定し、いずれも該当Functionを呼んでいないことを
   再確認した上で追加提供した知見(`scripts/jquants_lab_pipeline.py` →
   `lib.backtest.engine.BacktestEngine`が実際に配線されている唯一の
   PIT判定Pipelineだが、`lib.point_in_time.PointInTimeRecord`という
   別の古いPrimitiveを使っており、このRoundが調査したEvidence/as_of
   二重推定Patternには触れていない)を含め、§2 Repository Reality Check
   へ反映した(ARCHITECTURE_GAP判定を補強する追加の肯定的証拠)。
3. **[LOW、対応不要、情報提供のみ]** `include_unknown_availability=True`
   Opt-in時のLeakage(D0049 §5-1 Follow-up、既存の別Finding)がD0057の
   Capability Matrixに明記されていない、という指摘。pit-auditor自身が
   「これはD0057が扱う対象[as_of経路 vs Evidence経路の乖離]とは異なる
   別のFinding[Opt-in Flagの誤用]であり、混同されていないことの確認
   目的で提供した」と明記しており、対応不要と判断した(D0057 Scope外の
   既存Finding、正しく分離されたまま)。

Blocker/High/Medium Findingは無し。pit-auditor自身が「実際に配線された
PIT判定Pipelineが`lib.point_in_time`という別Primitiveを使っている」
という新しい肯定的証拠を独立に発見・提供したことも記録する。

### §12 最終回帰確認

`pytest`(Lab)・`ruff check`・`ruff format --check`・`mypy`
(`core app.py scripts Japanese_Equity_Lab/lib`)いずれもclean。
`git diff --stat -- core/ app.py tests/`は空Diff。今回の変更File一覧は
`13_tests/test_pit_gate_cross_capability_semantics.py`(新規)・
`DECISIONS.md`・`VALIDATION_BACKLOG.md`のみ。

### このDecisionでやらないこと

`retrieval_mode`新Schema・Replay Architecture・Event Engine・Indexer・
Global Provider Adapter・FRED Integration・Macro Adapter・Phase4E-2
(Japan News)・大規模Common Core再設計のいずれにも着手していない。
2つの推定戦略のどちらを「正」とするかの設計判断も行っていない
(将来Backtest System B設計Round向けにBacklogとして残す)。

## D0058 — Phase4E-2: Japan News Data Foundation(設計、Adapter未実装)

日本語Newsの記事Metadata(見出し・公開時刻・出所・Provenance)を
PIT-safe/provenance-preserving/reproducibleな形でこのLabへ取り込むための
Data Foundationを新設した。**Sentiment判定・Event抽出・Investment
Conclusion・BUY/SELLは一切実装していない**(Observationまで、Phase4E-2
要件§2/§3)。

### D0057(Backlog #21)の扱い

事前指示通り、D0057が確認したARCHITECTURE_GAP(as_of経路とEvidence経路の
Availability推定戦略の相違)はこのRoundでは解決しない。Evidence Common
Schema再設計・`availability_basis`相当Field追加・Backtest PIT Gate統一・
EvidenceのBacktest接続のいずれも行っていない。`lib.news.evidence.news_
article_to_evidence()`はEvidence Recordを生成できるが、`lib.evidence.
retrieval.filter_usable_at()`等のBacktest経路へは一切接続していない
(`test_news015_*`で構造的に固定)。Validation Backlog #21は維持したまま。

### Repository Reality Check

`lib.evidence.model`(`RevisionHistory`/`SourceVersion`/`AvailabilityBasis`
/`AvailabilitySemantics`)・`lib.disclosures`(Document-shaped Set-Filter
as_of Pattern)・`lib.sources.entity_registry.EntityRegistry`・`lib.sources.
providers.NewsProvider`(Phase3D由来のProtocol、`fetch_news(start_at,
end_at)`、既に存在し再利用可能)を先に確認した。

**重要な発見**: Phase3D由来の`lib.evidence.news.NewsEvent`が既に存在した
が、`event_type`必須Field・見出し類似度による自動Duplicate分類
(`classify_news_relation()`)を持ち、Event抽出後を前提としたSchemaで
あることが判明した。Phase4E-2要件(Event抽出禁止§24、Headline Similarity
Is Not Duplicate§28)とは設計思想が異なるため、**再利用・拡張せず**
(既存File・既存Test`test_evidence_news.py`いずれも無変更)、`lib/news/`
をその手前の層(Metadata Ingest層)として新設した。詳細は
`JAPAN_NEWS_ARCHITECTURE.md`「`lib.evidence.news.NewsEvent`との境界」節。

### Source Candidate Research(data-source-researcher Agent、2026-08-18)

PR TIMES・JPX News Releases・FSA・METI・BOJ「What's New」・Nikkei・
Reuters Japan/Refinitiv・Bloomberg・Kyodo News/Jiji Press・@Press・
共同通信PRワイヤー等を調査した。結果は全てSEARCH-SNIPPET-DERIVED
(UNVERIFIED)——`prtimes.jp`/`developers.prtimes.com`/`www.jpx.co.jp`/
`www.fsa.go.jp`/`jp.reuters.com`等へのWebFetchは全て失敗した
(`EGRESS_BLOCKED`)。

**PR TIMES**が最も構造的に有望な候補として推奨された(会社別/リリース別
RSSの存在が複数独立Snippetで裏付けられ、`{company_id}.{release_seq}`
という2部構成数値識別子Schemeも示唆)。ただし2つの重大なGapが未解決:
(1) 全文保存・再配布Terms(企業規約第6条相当、未読)が制限的な可能性、
(2) 公開Article/RSS自体が実際に露出するTimestamp Fieldの粒度(著者用UI
側の10分刻みScheduling機能からの示唆のみで、公開側の実際のField仕様は
未確認)。Nikkeiは公式RSSが確認できず(有料Paywallサイトへのscrapingが
必要、このLabの「Structured Sourceを優先」原則に反する)。Bloomberg/
Reuters/Refinitiv/QUICKはいずれもEnterprise契約が必要で、個人がローカル
実行するという本Labの前提(ルートCLAUDE.md)にそぐわない。詳細は
`JAPAN_NEWS_ARCHITECTURE.md`「Source候補」節・`VALIDATION_BACKLOG.md`
参照。

### Adapterは1件も実装しない(ユーザー要件§8に基づく正直なStatus)

検索Snippetのみを根拠にAdapterを実装しない、というユーザー要件に従い、
このRoundでは4候補(`prtimes_press_release`/`jpx_news_releases`/
`fsa_press_release`/`meti_news_release`)全てを`implementation_status=
NOT_IMPLEMENTED`のまま`lib/news/catalog.py`へ登録し、Validation Status=
`DESIGN_COMPLETE_AWAITING_SPEC_VERIFICATION`を`known_limitations`へ
明記した(Positioning Phase4C/Macro Phase4D/Global Market Phase4E-1と
同じPattern踏襲)。BOJ「What's New」RSSはPhase4E-1の既存`boj_policy_rate`
Catalog Entry(Macro Capability)との対象重複可能性があり、このRoundでは
新規登録を見送った(Known Limitationとして記録)。

### Common News Model(Document-shaped、Disclosuresの前例を踏襲)

`lib/news/model.py`の`NewsArticleRecord`はDocument-shaped 1レコード
(記事単位)。Positioning/Macro/Global MarketのSeries-shaped Long-form
とは異なり、News記事はそれぞれ独立した意味を持ち複数記事が同時に
「見えている」状態が正しいため、`lib/disclosures/model.py`の
`DisclosureDocument`と同型のField構成(`published_at`/`published_at_
basis`、`provider_available_at`/`provider_available_at_basis`、
`retrieved_at`)を採用した(RevisionHistory/SourceVersionは使わない、
Positioning/Macro/Global Marketとは異なる設計判断)。

`lib/news/view.py`の`news_as_of()`は`lib.disclosures.view.disclosures_
as_of()`と同じ「Set Filter」(Latest-winsではない)。`lib/news/evidence.py`
の`news_article_to_evidence()`のavailable_at優先順位も`disclosure_
document_to_evidence()`(D0050)と同一(provider_available_at確認済み優先、
無ければretrieved_at、published_atへのFallback禁止)。

### Article Identity、Duplicate Handling(Safe Tierのみ)

`source_native_id`を優先Identity候補とし、`canonical_url`はIdentityに
使わない(Phase4E-2要件§11)。`lib/news/normalize.py`は`find_same_source_
native_id_signals()`(同一source_native_id)と`find_exact_raw_content_
duplicate_groups()`(Raw Payload行全体Hash完全一致)のみを提供する——
見出し類似度・URL類似度・時刻近接からの自動Duplicate判定(Potential
Tier)は実装せず、`test_news007_no_headline_or_url_based_duplicate_
function_exists_in_normalize`で構造的に固定した(既存`lib.evidence.
news.classify_news_relation()`より厳格な基準、Phase4E-2要件§28)。

### Compliance / Entity Mapping

`ContentAvailability`(FULL_TEXT/HEADLINE_ONLY/METADATA_ONLY/REFERENCE_
ONLY/UNKNOWN)Enumで、Source固有のTerms/Licenseによる全文保存可否の
差異を「全文保存必須」という前提をCommon Coreへ埋め込まずに表現する
(Phase4E-2要件§19/§34)。`entity_id`はSourceが構造化されたEntity識別子を
提供した場合のみ設定し、見出しText Matchingでは設定しない(§21、既存
`EntityRegistry`を再利用する設計、新規Entity Mapping機構は作らない)。

### Tests(NEWS-001〜015、実装からのコピーではなくPhase4E-2要件から導出)

`13_tests/test_news_model.py`(16件)・`test_news_pit.py`(25件)・
`test_news_catalog.py`(8件)、合計49件を新規追加。実Network接続無し、
合成Record Dataのみ使用。NEWS-016(Historical API Response Is Not
Historical Snapshot)はAdapter自体が無く再現するExecution Pathが無い
ため、Macro/Global Marketと同じくCode Testではなく`JAPAN_NEWS_
ARCHITECTURE.md`のKnown Limitationとして文書化するに留めた。Positioning
Phase4C/Macro Phase4D/Global Market Phase4E-1のskeptic-reviewer Finding
(「Catalog Descriptor群にTest Coverageが無かった/後追いだった」)の教訓を
活かし、このRoundは最初からCatalog Testを含めた。

### Source Integration Skill v1 Field Test

- **A. Skillだけで守れたRule**: PIT-001〜004(UNKNOWN非0/`published_at`
  優先Fallback禁止/`retrieved_at`のSafe Lower Bound位置付け)・RAW-002
  (Hash不一致からのRevision推測禁止)・SOURCE-001(Source固有Field意味論
  を推測しない)・SOURCE-004(Originating Source/Delivery Provider分離、
  PR TIMES=発行企業/PRTIMES delivery providerで直接適用)——いずれも
  Skill単体で既存Capability群の経験を踏まえた設計をそのまま踏襲できた。
- **B. News固有で追加確認が必要だったRule**: Document-shaped記事群への
  Set Filter as_of適用の判断自体(Skillに明記は無いが、Disclosuresの
  既存前例から導出可能だった)、`lib.evidence.news.NewsEvent`との境界
  判断(Skill/既存Docに明記が無く、このRound自身の分析で導出)。
- **C. News固有の事情 vs D. 一般的なSkill Gap**: 上記Bは**News固有の
  事情**と判定した(Event層Scaffoldとの境界判断は、他Capabilityには
  存在しない固有の状況——Positioning/Macro/Global Marketには対応する
  「先に存在したEvent層Placeholder」が無かった)。
- **E. Skill v1.1の必要性**: 無し(このRoundでは新規Rule追加を行わ
  なかった)。
- **F. Golden Prompt Parityへの影響**: 無し(このRoundはSkillを変更して
  いない)。

### Known Limitations

- Adapterを1件も実装していない(4候補全て`NOT_IMPLEMENTED`、Validation
  Status=`DESIGN_COMPLETE_AWAITING_SPEC_VERIFICATION`)。
- PR TIMES/JPX/FSA/METIいずれも公式仕様をこのSessionから直接確認できて
  いない(`EGRESS_BLOCKED`)。
- PR TIMESの全文保存・再配布Terms、公開側Timestamp Field粒度は未確認
  (次の最優先検証項目)。
- BOJ「What's New」RSSは既存Macro Catalog(`boj_policy_rate`)との対象
  重複可能性があり、このRoundでは新規Catalog登録を見送った。
- `updated_at`Fieldを実際に設定する経路(Source側Update/Correction通知
  の検出方法)は未設計。
- NEWS-016(Historical API Response Is Not Historical Snapshot)は
  Code Testではなく文書上のKnown Limitationとして記録するに留めた
  (Adapter未実装のため再現不能)。
- `lib/news/catalog.py`の4 Descriptorは`SourceCatalog`への実際のWiring
  (Application起動時の一元登録)がまだ無い(既存の慣行のまま)。

### Reviewer Pass(pit-auditor 1回・skeptic-reviewer 1回、Findingsは全て独立に再確認の上で採否判定)

1. **pit-auditor**: `2 FINDINGS(highest severity: LOW)`。2件とも独立に
   再確認の上で対応した。
   - **[LOW、採用・修正]** `news_as_of()`のFuture Injection/UNKNOWN除外
     Guardが、既定(PROVIDER_AVAILABLE_AT系統)のTestでしかExerciseされて
     おらず、MARKET_PUBLIC_AT系統でも同じGuardが直接Testで確認されて
     いなかった、という指摘を実際に`test_news_pit.py`全体を読んで確認
     した(Code自体は両系統で同じ3つのGuardを共有する対称的構造だが、
     Test Coverageが非対称だった)。`test_news002_unknown_published_at_
     excluded_by_default_under_market_public_at_semantics`・`test_
     news013_future_article_not_visible_under_market_public_at_
     semantics`を追加した(`bash 9229280`)。
   - **[LOW、対応不要、情報提供のみ]** `updated_at`Fieldの設定経路未設計
     という指摘は、既に`JAPAN_NEWS_ARCHITECTURE.md`/DECISIONS.md Known
     Limitationsで正直に開示済みであり、実害を及ぼすExecution Pathも
     現状無い(Adapter未実装)ことをpit-auditor自身が確認・追認した。
2. **skeptic-reviewer**: `PASS_WITH_CONCERNS`。2件のMEDIUM・1件の
   LOW-MEDIUM・1件のLOWを独立に再確認した:
   - **[MEDIUM、採用・修正]** `find_same_source_native_id_signals()`が
     `source_native_id`のみでGroupingしており`source_id`でScopeして
     いない、という指摘を実際にCodeを読んで確認した(4候補中`source_
     native_id`のGlobal一意性が確認できたSourceは無い)。Grouping Keyを
     `(source_id, source_native_id)`のTupleへ変更し(`source_id`は
     `__post_init__`で非空必須の既存Field、追加Costゼロ)、異なるSource
     間の誤検出が起きないことを直接検証する新規Test(`test_news008_
     same_native_id_from_different_sources_is_not_flagged`)を追加した
     (`bash 9bd5d51`)。
   - **[MEDIUM、Documentationで対応]** `news_article_to_evidence()`が
     常に`EvidenceType.FACT`を付与しており、`lib.evidence.model`自身の
     Evidence Type定義(FACT vs CLAIM、発言の存在自体はFACTだが内容の
     真偽は別)との緊張関係を検討していなかった、という指摘を確認した。
     PR TIMES(`COMPANY_PRIMARY`)の見出しは発行企業自身の自由記述であり、
     TDnetの定型的な文書Title(Disclosures Evidenceが同じくFACT扱いする
     前例)とは性質が異なりうる。ただし現時点でこのEvidenceを実際に
     消費するExecution Path・実Adapterのいずれも存在しないため
     (`test_news015_*`確認済み)、Code変更(新しいClaim判定Logic導入)は
     このRoundでは行わず、`evidence.py`のDocstringへ「FACTは『この見出し
     の記事が公開された』というMeta-level事実であり、見出し内容自体の
     真偽を主張しない」ことを明記し、将来PR TIMES等実Adapter実装時に
     再検討すべきKnown Limitationとして記録した(`bash 9bd5d51`)。
   - **[LOW-MEDIUM、採用・修正]** `lib.evidence.news.NewsEvent`との境界
     判断(妥当な設計判断だが)が、D0057境界(Backlog #21 + Structural
     Test)と同じ厳密さでTrackingされていなかった、という指摘を確認した。
     `VALIDATION_BACKLOG.md`行26を追加し、D0057境界Testと同じAST解析
     手法で`lib/news/`のいずれのModuleも`lib.evidence.news`をImportしな
     いことを固定する`test_news_modules_never_import_evidence_news_
     event_scaffold`を追加した(`bash 9bd5d51`)。
   - **[LOW、対応せず、Known Limitationとして記録]** `NewsDuplicate
     RelationKind.UNKNOWN`が実質的に到達不能なMemberである、という
     指摘を確認したが、これは`lib.disclosures.model.DuplicateRelation
     Kind`が既に持つ同型のPatternをそのまま踏襲したものであり、この
     Round固有の新規Dead Codeではないと判断し、変更しなかった。

Blocker/High Findingはいずれのpassでも無し。

### このDecisionでやらないこと

Global News(4E-3)・Consensus/Expectations(4E-4)・News Sentiment・Event
Extraction・Topic Model・Embeddings/Vector DB・LLM Summarization
Pipeline・Continuous Crawler・Monitoring/Alerts・Backtest統合・Decision
Engine統合・BUY/SELL・Regime判定のいずれにも着手していない。D0057
(Validation Backlog #21)は解決していない(維持)。TDnet/Company IR/
Positioning/Macro/Global Marketの既存Validation Backlogは同時に消化して
いない。

---

## D0059 — Phase4E-3: Global News Data Foundation(既存NewsArticleRecordの拡張、Adapter未実装)

海外発News記事のMetadata(見出し・公開時刻・出所・多言語・配信経路・
Provenance)をPIT-safe/multilingual-aware/timestamp-aware/provenance-
preservingな形でこのLabへ取り込むための拡張を行った。**Sentiment判定・
Event抽出・Impact Scoring・日本株へのMapping・Investment Conclusion・
BUY/SELLは一切実装していない**(Observationまで、Phase4E-3要件§30/§31)。

### 最重要の設計判断: 専用Modelを作らず、既存NewsArticleRecordを拡張

ユーザー要件§3が明示的に指示した通り、まずPhase4E-2の`NewsArticleRecord`/
既存原則を確認し、専用のGlobal News Modelを即座に作らなかった。
Repository Reality Checkの結果、`language`は既にPhase4E-2からFirst-class
Fieldであり、Global News固有要件(多言語Identity・Syndication・地理・
Timezone Provenance)は全て既定`None`のOptional Field追加のみで表現
可能と判断した。追加した9Field: `original_article_id`/`translated_from_
article_id`/`language_variant`/`wire_origin`/`publisher`/`country`/
`region`/`jurisdiction`/`source_declared_timezone`。

**検証方法**: 拡張後、既存Japan News Test(`test_news_model.py`/`test_
news_pit.py`、計53件)を無変更のまま再実行し、全て成功することを確認
した(`bash 5930d12`)。詳細は`GLOBAL_NEWS_ARCHITECTURE.md`参照。

### lib/news/normalize.py・view.py・evidence.pyはFunction本体を1行も変更していない

ユーザー要件§27(既存`news_as_of()`がGlobal Newsに安全に再利用できるか
確認し、必要な場合のみ最小限拡張する)に対し、`13_tests/test_global_
news_pit.py`(GNEWS-001〜018、24件)を新設して既存Function群をGlobal
Newsの実際のシナリオ(複数Timezoneを跨ぐPublished/Provider Availability・
翻訳記事・Syndication・曖昧Timezone略称)で駆動し、既存Semanticsが
そのまま正しく機能することを確認した。「拡張が要るかどうかを確認する」
という要件を、確認Testを書くことで実行した(`bash e1725fd`)。

### Multilingual Identity(§9〜11、最重要論点の一つ)

同じ出来事についての英語/日本語/フランス語記事は必ずしも同じArticleでは
ない、というユーザー要件の核心原則をArticle Identity判定から直接反映
した: `source_id`+`source_native_id`(Safe Tier)のみでArticle Identity
を判定し、`language`/`original_article_id`/`translated_from_article_id`/
`language_variant`はArticle Identity判定に一切使わない
(GNEWS-006で構造的に確認)。翻訳記事は自動的にDuplicateとしてFlagされ
ない。これらのFieldはSourceが明示的に確認できた場合のみ設定し、翻訳
Content類似度だけからの推測は行わない。

### Syndication: Publisher / Wire Origin / Retrieval Sourceの3層分離(§12)

Source Integration Skillの`SOURCE-005`(TDnet統合で確立した3層分離)を
News Syndicationへ適用した: `wire_origin`(記事の原典Wire Service)・
`publisher`(実際に掲載したWebsite/媒体)・`source_id`(既存Field、
このLabの実際のRetrieval Source)を独立に記録する。ReutersとBloomberg
がそれぞれ同じEventについて書いた記事はArticle自体が別物であり
(GNEWS-007、Article Identity != Event Identity、§20)、同じ`wire_origin`
でも`publisher`が異なれば自動的に同一Articleとはみなさない(GNEWS-008)。

### Timezone Safety(§14、Global Newsで最も重要な論点)

tz-aware datetimeのみを受け付ける既存原則(naive datetime拒否)を継続。
EST/CST/IST等の曖昧なTimezone略称は一意のIANA Timezoneへ自動変換
しない——D0056(Global Market)で確認した`ZoneInfo("EST")`固定UTC-5問題
と同じ懸念が、今回のGlobal News Source候補調査(SEC RSS)でも実際に
再確認された。新規`source_declared_timezone`Field(Sourceが記事に添えた
Timezone文字列を**そのまま**保持する)を追加し、`lib/news/`のいずれの
Function(`normalize`/`view`/`evidence`)からも読まれないことをSource
全文に対する文字列探索(GNEWS-016のAST走査とは異なる手法)で固定した
(GNEWS-004、`test_gnews004_source_declared_timezone_is_never_read_
by_normalize_view_or_evidence`)。曖昧な略称値もそのまま
文字列として保持され、解析・変換されない(`test_gnews004_ambiguous_
abbreviation_stored_as_is_without_iana_conversion`)。異なるTimezoneを
跨ぐPublished/Provider Availability(US Eastern基準とCET基準)でも
`news_as_of()`が正しくUTC比較で動作することをGNEWS-001/GNEWS-003で
実際のReal `zoneinfo.ZoneInfo`を使って確認した。

### D0057との境界、NewsEventとの境界(いずれも維持、解決しない)

`news_article_to_evidence()`は既存Functionのまま適用可能だが、この
Roundでも一切Backtest/Decision Engineへ接続しない(§28)。D0057
(ARCHITECTURE_GAP、Validation Backlog #21)は未解決のまま維持し、
Phase4E-2の`test_news015_*`に加えGNEWS-016(`test_gnews016_news_
evidence_module_never_imports_retrieval_or_filter_usable_at`)で
Global Newsの文脈でも同じ境界をAST走査で再確認した。`lib.evidence.
news.NewsEvent`(Event層)との分離もPhase4E-2から無変更のまま維持し
(`NewsArticleRecord`拡張後も`event_type`Fieldは追加していない)、
既存Structural Test(`test_news_modules_never_import_evidence_news_
event_scaffold`)は拡張後も無変更のまま成功する。

### Source Candidate Landscape(data-source-researcher Agent、2026-08-18)

Reuters/LSEG・Bloomberg・AP・AFP・SEC・Federal Reserve・US Treasury・
ECB・Bank of England・英国政府(gov.uk)・EC Press Corner・PBOC・GDELT・
NewsAPI.org・Google News RSS・LSE RNS・Nasdaqを調査した。全て`EGRESS_
BLOCKED`のためSEARCH-SNIPPET-DERIVED(UNVERIFIED)に留まった。

Wire Service勢(Reuters/LSEG・Bloomberg・AP・AFP)はEnterprise契約前提で
あり個人ローカル実行という本Labの前提にそぐわないため除外。政府/中央
銀行RSS群は概ね無料・認証不要だがPIT関連詳細が軒並み未確認——SEC RSSの
"EST"年間固定Timezone Label疑義とUS TreasuryのRSS実Replay Bug(2021年)
は、Government RSS全般に対する具体的なPIT Risk事例として特に重要と
判断した。GDELT DOC 2.0は最もTimezone Documentationが明確な候補だが
News全文ではなくEvent-level Metadataの配信である点を正直に記録した。
NewsAPI.orgは全文再配布不可というTerms自体が明確だが全文保存前提の
このLabの用途に合わないため除外。Google News RSSは非公式・無Document
のため除外。詳細は`GLOBAL_NEWS_ARCHITECTURE.md`「Source Candidate
Landscape」節参照。

### Adapterは1件も実装しない(ユーザー要件§33に基づく正直なStatus)

`gdelt_doc_2`(VERIFIED_SECONDARY)・`sec_press_release`
(PRIMARY_OFFICIAL)の2件のみを`implementation_status=NOT_IMPLEMENTED`
のまま`lib/news/catalog.py`へ登録し、Validation Status=`DESIGN_
COMPLETE_AWAITING_SPEC_VERIFICATION`を`known_limitations`へ明記した
(`bash 7f4a88d`)。

### Tests(GNEWS-001〜018、実装からのコピーではなくユーザー要件から導出)

`13_tests/test_global_news_pit.py`(24件)・`test_global_news_catalog.py`
(10件)、合計34件を新規追加。実Network接続無し、合成Record Dataのみ
使用(実際のTimezoneはReal `zoneinfo.ZoneInfo`を使うが、実Network越しの
確認ではなく構文としてのTimezone Objectの使用)。

### このDecisionでやらないこと

Consensus/Expectations(4E-4)・NewsEvent Reconciliation・D0057(Validation
Backlog #21)の解決・News Sentiment・Event Extraction・Topic Model・
Embeddings/Vector DB・LLM Summarization Pipeline・Translation
Pipeline・Continuous Crawler・Monitoring/Alerts・Backtest統合・Decision
Engine統合・BUY/SELL・Regime判定のいずれにも着手していない。TDnet/
Company IR/Positioning/Macro/Global Market/Japan Newsの既存Validation
Backlogは同時に消化していない。

### Reviewer Pass(pit-auditor 1回・skeptic-reviewer 1回、Findingsは全て独立に再確認の上で採否判定)

1. **pit-auditor**: `3 FINDINGS(highest severity: MEDIUM)`。3件とも独立に
   Code(`lib/news/normalize.py`/`view.py`/`13_tests/test_global_news_
   pit.py`)を直接読んで再確認の上で対応した。
   - **[MEDIUM、採用・修正]** GNEWS-016のAST走査が`node.module`/
     `alias.name`をそのまま比較していたため、`from lib.evidence import
     retrieval`のような「Packageをimportして属性経由でAccessする」形の
     D0057境界違反を見逃す構造だった、という指摘を実際にTest Codeを
     読んで確認した(現時点で実際の違反は無い、Test自体の検出漏れ)。
     `ImportFrom`のFully Qualified Path(`f"{node.module}.{alias.name}"`)
     を組み立てて判定するよう修正した。
   - **[LOW、Documentationで対応]** GNEWS-004(`source_declared_timezone`
     未参照確認)は実装上「AST走査」ではなく「Source全文への文字列探索」
     である、という指摘を確認した(GNEWS-016と混同されて`GLOBAL_NEWS_
     ARCHITECTURE.md`/DECISIONS.mdの両方で"AST走査"と誤記されていた)。
     安全性そのものは文字列探索でも同等以上に確認できているため
     Code変更は行わず、両Documentの文言を「Source全文に対する文字列
     探索(GNEWS-016のAST走査とは異なる手法)」へ訂正した。
   - **[LOW、採用・修正]** GNEWS-002が`timestamp is None`(Timestamp自体
     が無い)分岐しか踏んでおらず、「Timestampはあるが`_basis`が未確認」
     というGDELT/SEC RSS等のScraped Timestampで現実的に起こりうる分岐を
     確認していなかった、という指摘を`view.py`のGuard Logicと突き合わせて
     確認した。`test_gnews002_unconfirmed_basis_excluded_even_when_
     timestamp_itself_is_present_and_past`を追加した。
2. **skeptic-reviewer**: `PASS_WITH_CONCERNS`。3件のMEDIUM・1件の
   LOW-MEDIUM・2件のLOWを独立に`lib/news/normalize.py`のFunction本体を
   読んで再確認した:
   - **[MEDIUM、Test追加で対応]** GNEWS-006が「構造的に確認」と説明され
     つつ、実際には`source_native_id`が異なる2記事を使っており、その差
     だけで結果が決まる(`translated_from_article_id`等を読んでいない
     ことの直接証拠にならない)、という指摘を`normalize.py`を読んで確認
     した。GNEWS-004と同じ手法(Source全文への文字列探索)で翻訳関連
     Field名自体が`normalize.py`/`view.py`/`evidence.py`のいずれにも
     登場しないことを直接確認する`test_gnews006_translation_fields_
     never_read_by_normalize_view_or_evidence`を追加した。
   - **[MEDIUM、Documentationで対応]** GNEWS-007/GNEWS-008(Cross-source
     Duplicate/Syndication)が「意味論的にEventを区別した」証拠として
     説明されていたが、`find_same_source_native_id_signals()`は
     `headline`/`wire_origin`/`publisher`のいずれも一切読まないため、
     異なる`source_id`を持つ記事は実際の内容に関わらず常にPass-Through
     される、という指摘を`normalize.py`の関数本体を読んで確認した(Code
     自体は既存の安全な設計、Test/Documentationの説明が実際の証明範囲を
     超えていた)。該当Testのdocstring、`GLOBAL_NEWS_ARCHITECTURE.md`
     該当節を「`source_id`によるScopingがAnyのContentに対して安全側に
     倒れることのPinning Testであり、Event Identity認識の証明ではない」
     という正確な表現へ訂正した。
   - **[MEDIUM、Documentationで対応]** GNEWS-013(No Event Inference)の
     2Testが、実際にはInference Logic自体が存在しないFieldへNoneを渡して
     Noneが返るだけのStrawman Checkである、という指摘を確認した(model.py
     の`__post_init__`にHeadline/Language解析Logicが無いことは事実、
     このRoundにはAdapterが無いためInference Logic自体が実在しない)。
     該当Testのdocstringと`GLOBAL_NEWS_ARCHITECTURE.md`該当節へ、これらが
     「将来Adapter実装時のRegression Guard」であり「洗練されたInference
     試行への防御を証明したもの」ではない旨を明記した。
   - **[LOW-MEDIUM、Test追加で対応]** 新規9Field中`region`/`jurisdiction`
     の2つがどのTestからも一度も値を渡されておらず(`13_tests/`全体を
     Grepして確認)、ルートCLAUDE.mdの「新機能には必ずTestを追加する」
     原則に反する、という指摘を確認した。`test_region_and_jurisdiction_
     are_stored_as_given_not_inferred`/`test_region_and_jurisdiction_
     default_to_none_when_not_supplied`を追加した。
   - **[LOW、Test追加で対応]** `find_exact_raw_content_duplicate_groups()`
     がこのRoundの新規Test(`test_global_news_pit.py`)から一度も呼ばれて
     おらず、Global Newsシナリオでの確認が漏れていた(このRound自身の
     Reviewer Focus Areaが明示的に指名していた関数であるにも関わらず)、
     という指摘をFile全体のGrepで確認した。
     `test_find_exact_raw_content_duplicate_groups_detects_pagination_
     overlap_in_global_feed`を追加した。
   - **[LOW、対応不要、既にDocument済みと確認]** `wire_origin`/`publisher`
     /`source_id`、`country`/`region`/`jurisdiction`がCross-field整合性
     検証を持たないFree-text Fieldである、という指摘は、`model.py`
     Docstring(SOURCE-005の3層分離を意図的にそのまま適用した設計)で
     既に明記済みであり、このRoundにAdapterが1件も無いため実害を及ぼす
     Execution Pathも現状無いことを確認した。

Blocker/High Findingはいずれのpassでも無し。修正後、全Test(`13_tests/
test_global_news_pit.py`は24件→29件、Lab全体は887件)を再実行し成功を
確認した(`bash <このCommit>`)。

---

## D0060 — Phase4E-4: Consensus / Expectations Inputs Data Foundation(設計・実装、Adapter未実装)

将来Expectations Engineに必要となる「その時点でProviderが観測していた
Analyst Consensus/Estimate」を、PIT-safe/vintage-aware/source-aware/
provenance-preserving/reproducibleな形で表現するData Foundationを新設
した。**Beat/Miss・Surprise・Priced-in・Investment Conclusion・
Expectations Engine本体・Backtest統合は一切実装していない**
(Observationまで、Phase4E-4要件§1)。

### Repository Reality Check(最重要の設計判断)

`lib.evidence.model`(`RevisionHistory`/`SourceVersion`/
`AvailabilityBasis`)・`lib.fundamentals.model`(`PeriodType`/
`ConsolidationScope`)・`lib.sources.catalog`(`DataCapability.
EXPECTATIONS`が既に存在)を先に確認し、Consensus専用のVersioning
Frameworkを新設しない、という判断を最初に固定した(Phase4E-4要件§7)。
新設したのは`StatisticType`/`ForecastHorizon`のみ——既存Capability群に
相当する概念が存在しない、Consensus固有の区別軸である。

`ConsolidationScope`/`PeriodType`はFundamentalsのModuleから直接Import
して再利用する(独自の重複Enumを作らない)。`accounting_scope`は
`ConsolidationScope | None`(Optional)として扱い、Fundamentals自身の
Enumへ`UNKNOWN` Memberを追加する変更は一切行っていない(Fundamentalsの
既存Behaviorへの影響ゼロ、既存Testも無変更のまま成功)。

### Vintage / Forecast Evolution != Correction

Vintage管理は`lib.evidence.model.RevisionHistory`/`SourceVersion`を
そのまま再利用し(Fundamentals/Positioning/Macro/Global Marketと同一
Primitive)、`lib.consensus.normalize.build_revision_histories()`は
`is_correction`を常に`False`のまま構築する(Sourceが明示的に
Correctionと述べない限り`True`へ変更しない、`lib.macro.normalize`/
`lib.positioning.normalize`と同じEVIDENCE-003原則の踏襲)。

### consensus_as_of の命名衝突回避

Providerが返す"As of"値(`ConsensusRecord.provider_stated_as_of`)は、
Snapshot計算時刻・Analyst Cutoff時刻・Website表示日等Source-specificな
意味を持ち、統一的な`provider_available_at`の代用にならない
(Phase4E-4要件§13)。Record Field名`provider_stated_as_of`とPIT View
Function名`lib.consensus.view.consensus_as_of()`を意図的に区別する
命名にし、混同を防いだ。`provider_stated_as_of`が`normalize.py`/
`view.py`/`evidence.py`のいずれからも実際にAttribute Accessされない
ことをAST走査で構造的に確認した(CONS-003)。

### Fiscal Period Identity

`period_type`(Fundamentals由来)・`target_period_start`/`target_
period_end`(Explicit Period)・`provider_target_period_id`(Provider
Native識別子)を優先Identityとし、`forecast_horizon`(Relative Label、
新設)は補助情報に留める(Phase4E-4要件§17〜19)。`fiscal_year_end`を
独立Fieldとして保持し、Calendar Yearとの混同を防ぐ(CONS-026)。

### Source Candidate Research(data-source-researcher Agent、2026-08-19)

LSEG/Refinitiv I/B/E/S・Bloomberg BEst・FactSet Estimates・S&P Capital
IQ・Visible Alpha・QUICK・IFIS Japan・Nikkei NEEDS/Compass・Alpha
Vantageを調査した。ほぼ全てが`EGRESS_BLOCKED`だったが、data-source-
researcher Agentが2つの非公式Client Code(GitHub上、実際に読めた、
`VERIFIED_SECONDARY`)を確認し、**Alpha Vantageの`EARNINGS_ESTIMATES`
Endpointの存在自体が確認できなかった**(存在しない可能性が高いと
判断し、Catalog登録を見送った)。

**Wire Enterprise勢**(LSEG/Bloomberg/**FactSet Estimates PIT
Consensus**/S&P Capital IQ/Visible Alpha)はTerminal/Platform契約前提の
Enterprise専用と判断しCatalog未登録(個人ローカル実行という本Labの
前提にそぐわない)。当初FactSetのみ「Timestamp Semantics最も具体的
だから」という理由でBenchmark参照目的の例外としてCatalog登録して
いたが、skeptic-reviewer Findingで他4候補への除外基準(ENTERPRISE
専用)と直接矛盾していることが指摘され、統一してCatalog未登録へ変更
した(詳細情報は`CONSENSUS_ARCHITECTURE.md`のSource Landscape節に
残す)。**QUICK Consensus**(Japan Coverage最強の主張、data-source-
researcher推奨順位1位)・**IFIS Japan**(PIT根拠が他候補より弱いことを
正直に開示)の2候補のみCatalogへ登録した。Nikkei CompassはService終了
を確認し除外、Nikkei NEEDSはSell-side Consensus自体の存在が未確認の
ため登録見送り。詳細は`CONSENSUS_ARCHITECTURE.md`「Source Candidate
Landscape」節参照。

### Adapterは1件も実装しない(ユーザー要件§9に基づく正直なStatus)

検索Snippetのみを根拠にAdapterを実装しない、というユーザー要件に従い、
2候補全てを`implementation_status=NOT_IMPLEMENTED`のまま`lib.consensus.
catalog`へ登録し、Validation Status=`DESIGN_COMPLETE_AWAITING_SPEC_
VERIFICATION`を`known_limitations`へ明記した。

### Company Guidance / Actual Boundary

`ConsensusRecord`にはGuidance/Actual専用に見えるField名(`guidance_
value`/`actual_value`/`actual_or_forecast`等)を一切持たない
(CONS-012/CONS-013で確認)。ただしこれは特定Field名の不在確認に限られ、
`value`Field自体はFundamentalsと同型のGeneric Numeric Fieldであり、
分離の実効性はModule境界のConvention Levelで担保される旨をTest
Docstring自身に明記した(skeptic-reviewer Finding、Phase4E-4:
CONS-029/030が既に採用していた「Mechanical Pinning」という自己限定的
説明を、この確認にも一貫して適用した)。Company GuidanceもActual
Resultも既存`lib.fundamentals`側の責務であり、このModuleへ複製しない。

### Tests(CONS-001〜030、実装からのコピーではなくPhase4E-4要件から導出)

`13_tests/test_consensus_pit.py`(37件)・`test_consensus_catalog.py`
(9件)、合計46件を新規追加。実Network接続無し、合成Record Dataのみ
使用。以下3点をこのRound最初から反映した(前Round Reviewer Findingの
予防的適用、詳細は`CONSENSUS_ARCHITECTURE.md`「Reviewer教訓の反映」
節):

1. 「Fieldが読まれていないこと」の確認はAST Attribute Access走査
   (Phase4E-3 pit-auditor Findingの教訓)。
2. 「Moduleをimportしていないこと」の確認はFully Qualified Path走査
   (Phase4E-3 pit-auditor Finding、GNEWS-016検出漏れの教訓)。
3. Forbidden Term Scanは、Module自身のDocstringが「〜を生成しない」と
   説明するために使う語自体(例: "beat"という語が「Beat/Missを生成
   しない」という説明文に含まれる)を誤検出しないよう、AST Docstring
   除外Textで実施する——このRound自身の実装中に実際に遭遇し
   (`lib.consensus.model`のDocstring)、その場で修正した。

CONS-016(Historical API Response Is Not Historical Vintage)はAdapter
自体が無く再現するExecution Pathが無いため、News/Global Market/Macroと
同じくCode Testではなく`CONSENSUS_ARCHITECTURE.md`のKnown Limitation
として文書化するに留めた。

### Known Limitations

- Adapterを1件も実装していない(2候補全て`NOT_IMPLEMENTED`、
  Validation Status=`DESIGN_COMPLETE_AWAITING_SPEC_VERIFICATION`)。
- QUICK/IFISいずれも公式仕様をこのSessionから直接確認できていない
  (`EGRESS_BLOCKED`)。
- QUICK Consensusが個人/自営業者でも契約可能なTierを持つかが最大の
  未解決論点(次の最優先検証項目)。
- `entity_id`(Canonical Entity Registry)へのMapping手法は未設計。
- Individual Analyst Estimate(v1では扱わない、Phase4E-4要件§26)は
  `ConsensusRecord`のField構成に含まれていない。
- CONS-016はCode Testではなく文書上のKnown Limitationとして記録する
  に留めた(Adapter未実装のため再現不能)。
- `lib/consensus/catalog.py`の2 Descriptorは`SourceCatalog`への実際の
  Wiring(Application起動時の一元登録)がまだ無い(既存の慣行のまま)。
- CONS-020(`_module_never_imports`)のAST走査は、相対Import・Package
  経由の属性Access・動的Importには対応しないBlind Spotがある(pit-
  auditor Finding、Phase4E-4、LOW)。現状`lib/consensus/`はAbsolute
  Importのみで実害は無いが、将来Refactorでこの Guard の厳密性に依存
  する場合はFunctional Checkの追加を検討する必要がある。

### Reviewer Pass(pit-auditor 1回・skeptic-reviewer 1回、Findingsは全て独立に再確認の上で採否判定)

1. **pit-auditor**: `2 FINDINGS(highest severity: LOW)`。2件とも独立に
   Code(`13_tests/test_consensus_pit.py`)を直接読んで再確認の上で
   対応した。
   - **[LOW、採用・修正]** `test_cons004_no_available_at_timestamp_
     excluded_by_default`という名前が「除外される」と主張しながら、
     実際のAssertion(`is not None`)は「除外されない」ことを示して
     おり矛盾していた、という指摘を実際にTest Codeを読んで確認した
     (Test Helper`_resolver`が楽観的にretrieved_at/OBSERVED Basisへ
     Fallbackするため)。Testを`test_cons004_resolver_fallback_to_
     retrieved_at_is_a_caller_choice_not_a_framework_guarantee`へ
     Renameしてこの挙動を正確に説明し、CONS-004本来の主張(Timestamp
     が無くResolverが誠実にUNKNOWN Basisを返す場合は除外される)を
     直接検証する`test_cons004_pessimistic_resolver_reporting_
     unknown_basis_is_excluded_by_default`を追加した。
   - **[LOW、Documentationで対応]** `_module_never_imports()`のAST
     走査が、Phase4E-3で修正した`from X import Y`型の検出漏れは正しく
     閉じているものの、相対Import・Package経由の属性Access・動的
     Importには対応しないBlind Spotが残る、という指摘を実際にHelper
     関数のCodeを読んで確認した(現状`lib/consensus/`はAbsolute
     Importのみで実害は無いことをGrepで確認済み)。Code変更ではなく
     `CONSENSUS_ARCHITECTURE.md`/DECISIONS.mdのKnown Limitationとして
     記録した。
2. **skeptic-reviewer**: `PASS_WITH_CONCERNS`。1件のHIGH・3件のMEDIUM・
   1件のLOWを独立にCode/Documentを読んで再確認した:
   - **[HIGH、採用・修正]** `ConsensusRecord.series_id`のDocstringが
     列挙する構築責務Axis一覧から`source_id`(Provider)が抜けており、
     このRound最大の原則「Provider AのMean != Provider BのMean」を
     `series_id`構築の場面で徹底する記述が無かった、という指摘を
     `model.py`/`CONSENSUS_ARCHITECTURE.md`を読んで確認した(`lib.
     macro.model.MacroRecord`のDocstringがSourceを責務一覧の筆頭に
     挙げている前例より弱い記述になっていた)。両Documentの一覧へ
     `source_id`を明示的に追加し、この原則との結び付きを説明する文言
     を加えた。
   - **[MEDIUM、Documentationで対応]** CONS-012/013が「Guidance/
     Actual値Fieldが無いことを構造的に確認した」と説明されていたが、
     実際に確認しているのは特定Field名の不在のみであり、`value`Field
     自体はGeneric Numeric Fieldで型レベルの強制は無いという限界が
     あった、という指摘を確認した。CONS-029/030が既に採用していた
     「Mechanical Pinning、意味論的証明ではない」という自己限定的な
     説明を、Test Docstring・両Documentへ一貫して適用した。
   - **[MEDIUM、Documentationで対応]** `adjustment_status: str | None`
     Fieldが、Module Docstring・Architecture Doc・DECISIONS.mdの
     いずれにも説明が無く、Test Coverageも皆無だった、という指摘を
     確認した(`lib.global_market.model.AdjustmentStatus`という類似
     名の既存Enumがあるにも関わらず転用しなかった理由も未説明だった)。
     Module Docstringへ「Global MarketのAdjustmentStatusとは異なる
     概念であり転用しない」という理由を明記し、Round-trip Testを
     追加した。
   - **[MEDIUM、採用・修正]** FactSetを「ENTERPRISE専用だがBenchmark
     参照目的」という別基準でCatalog登録していたことが、同じ理由
     (ENTERPRISE専用)で他4候補(LSEG/Bloomberg/S&P Capital IQ/
     Visible Alpha)を除外していた基準と直接矛盾しており、Catalog
     自体の目的(`lib.sources.catalog`Module Docstringが定める「実装
     候補の検索可能な一覧」)とも合わない、という指摘を確認した。
     FactSetのCatalog Descriptorを削除し、他のENTERPRISE専用候補と
     同じく`CONSENSUS_ARCHITECTURE.md`のSource Landscape節でのみ記録
     する扱いへ統一した(登録候補は`quick_consensus_japan`/`ifis_
     japan_consensus`の2件のみに変更)。
   - **[LOW、対応不要、既に適切な設計と確認]** CONS-028(Evidence
     Content Forbidden Term Scan)が固定Templateに対する検証であり
     現時点では自明に成功する、という指摘を確認したが、これは将来の
     Regression Guardとして正当な設計であり(Templateへ解釈語が
     混入する変更を検知する)、Code変更は行わなかった。

Blocker/High Findingはいずれのpassでも(HIGH1件を除き)重大な機能欠陥
ではなくDocumentation/Catalog設計の一貫性問題だった。修正後、全Test
(`test_consensus_pit.py`は35件→37件、`test_consensus_catalog.py`は
9件のまま[1件を`test_no_registered_candidate_is_flagged_enterprise_
only`へ差し替え]、Lab全体+Screening Tool合計933件)を再実行し成功を
確認した。

---

## D0061 — Phase4 Integrated Data Foundation Audit / Phase5 Readiness Gate(監査のみ、実装無し)

Phase4A〜4E-4で構築した10 Capability(Fundamentals/EDINET/TDnet/
Company IR/Positioning/Japan Macro/Global Market/Japan News/Global
News/Consensus)を横断的に監査し、Phase5(仮説事前登録・PIT-safeな
Datasetでの反証可能な検証)開始の可否を判定した。**新しいData Source
は追加していない。新しいCode変更は原則ゼロ**(Reviewer Pass対応分を
除く)。詳細な全内容は`PHASE5_READINESS.md`にのみ記録し、ここでは
要点と結論のみを記す(重複管理を避ける、§46)。

### Repository Reality Check(今回のAuditで最も重要な発見)

`scripts/jquants_lab_pipeline.py`(Repo Root、`Japanese_Equity_Lab/`
配下ではない)を実際に読み、**このLabで実際にBacktest Signal評価まで
配線されているのはJ-Quants Price + PIT Universe + `lib.point_in_time.
PointInTimeRecord` Gateのみ**であることを確認した。`lib.backtest.
engine.BacktestEngine.run()`のSignatureを直接確認し、Fundamentals/
Disclosures/Positioning/Macro/Global Market/News/Consensus/
`EvidenceRecord`のいずれも引数に持たないことを確認した。`lib.evidence.
model.filter_usable_at()`(Evidence経路のPIT Filter)は`lib/evidence/`
自身の外から一件も呼ばれていない(Grep確認)。この事実がD0057 #21の
Phase5 Blocker判定(下記)の直接的な根拠になる。

なお、この過程で使用した`Explore` Agentが、当初「`scripts/
jquants_lab_pipeline.py`は存在しない」という誤った報告をした(Prompt
がAgentの探索範囲を`Japanese_Equity_Lab/`配下のみに誤って限定していた
ため)。Main Claude自身が直接`find`/`Read`で再確認し、Repo Root配下に
実在することを確認した上で上記結論を確定した(Reviewer Evidence
Standardの「Agent Findingを鵜呑みにせず実Codeで独立再確認する」原則を
Main Claude自身の調査ミスに対しても適用した一例)。

### Capability Readiness Matrix(要約、全文は`PHASE5_READINESS.md`)

第6の区別を新たに明示した: **REAL DATA CONNECTED != PIT-SAFE USABLE**
(既存5原則§3に追加)。EDINETが好例——`implementation_status=CONNECTED`
で実データ疎通・Parseは確認済みだが、`pit_available=False`固定かつ
Documents Listが日次で書き換わるため「Historical Point-in-Time
Reconstructionはできない」とDocstring自身が明記している(実データ
接続済みであることと、PIT-safeにBacktestで使えることは別軸)。

READY_FOR_PHASE5: J-Quants Price、PIT Universe(いずれもPhase5対象外の
既存Primitiveだが参考として記録)。READY_WITH_RESTRICTIONS: この
Labelは単一の均質なTierではない(skeptic-reviewer Finding、下記
Reviewer Pass参照)——Fundamentals(`WIRING_UNDESIGNED`: 実データ4銘柄
Validated済みだが、Backtest Signal Loopへの接続点自体が`BacktestEngine.
run()`にまだ存在せず、検証以前に新規設計が必要)、Positioning
price_derived_liquidity(`VALIDATION_PENDING`: 上流Price BarはReal
Data Validated、既にCONNECTED配線済みで残るのはReal-data End-to-End
検証のみ)——両者の残作業は性質が異なり同程度に「Phase5で使える」
わけではないことを明示する。NOT_READY_FOR_PHASE5: EDINET(PIT不可)・
TDnet・Company IR・Positioning需給4候補・Japan Macro・Global Market。
NOT_RELEVANT_TO_PHASE5_V1: Japan News・Global News・Consensus
(Scope外であって禁止ではない、§45)。

### Validation Backlog Classification

既存33件は一切削除・書き換えしていない。全件へPhase5 Dependencyを
付与した(`PHASE5_READINESS.md` C節)。**BLOCKS_PHASE5に分類された
項目はゼロ件**。TDnet(#1)・Company IR(#2/#3)はBLOCKS_SPECIFIC_
CAPABILITY_ONLY(該当Capabilityを使う場合のみ)、Positioning
price_derived(#10)はSHOULD_RESOLVE_BEFORE_PHASE6(推奨だが必須では
ない)、残り(Macro/Global Market/News/Consensus関連19件)はLONG_TERM_
VALIDATIONまたはOPTIONAL。

### D0057 / Backlog #21 — NON_BLOCKER(条件付き)

判定基準§34(A実際に使用 AND B Concrete Failure Mode AND C既存Guardで
防げない)のAが不成立(Evidence経路はPhase5含め本番Callerがゼロ)ため
NON_BLOCKER。ただし**Phase5 v1が`EvidenceRecord` → `filter_usable_at()`
→ Backtestという経路を新規に配線した瞬間、#21はBLOCKERへ転化する**
条件付き判定である旨を明記した。Backlog #21はOPENのまま維持、今回
Common Coreは一切変更していない(§11で明示禁止された`retrieval_mode`
/Evidence Availability再設計/新Indexer/Event Engineのいずれにも
着手していない)。

### RevisionHistory Tie-break — NON_BLOCKER

§12基準A〜Dで評価: Phase5 v1候補(Fundamentals/Positioning
price_derived)いずれも実データで同一`available_at`衝突の発生実績が
無く(A=いいえ)、§34の「Concrete Failure Mode」要求を満たさないため
NON_BLOCKER。既存Macro向けPinning Test(`test_tie_on_identical_
available_at_is_input_order_dependent_known_limitation`)は維持、新規
Secondary Key追加は行っていない(§12末尾の明示禁止に従う)。

### NewsEvent Reconciliation — NON_BLOCKER

Japan/Global NewsがPhase5 v1 Scope外(`NOT_RELEVANT_TO_PHASE5_V1`)の
ため無関係。Backlog #26はOPENのまま維持、Event Layer/Reconciliation
Layerいずれも実装していない(§13で明示禁止)。

### Phase5 PIT Source of Truth(推奨、実装無し)

Phase5 v1は既存の実配線Pipeline(`BacktestEngine`+`PointInTimeRecord`
+`PriceHistorySource`/`AsOfAdjustedPriceHistory`+
`ListingBasedUniverseProvider`)を、実際にSignal評価されるBacktest
Executionの唯一のPIT Source of Truthとする。Capability-level `*_as_of()`
はBacktest Executionへまだ接続せず、Research観察専用のOffline Read
Pathとして扱う。Evidence経路(`filter_usable_at()`)はPhase5 v1では
一切使用しない。二重Gateを曖昧に併用しない、という§32要求への回答
として、この単一の推奨を明示した(実装は次Round)。

### Entity/Series Identity、Catalog、Status Consistency

Macro/Global Market/Consensusの`series_id`Caller責務パターンに
Collapse Riskがあることは既存Decisionで確認済み(Macro/Global Market
はPinning Test化済み)。Phase5 v1が実際に使うFundamentals/Positioning
price_derivedはいずれも実データでCollapse無く動作確認済み。Catalogは
全10 Capabilityとも単独Descriptor登録のみ(一元Instantiate無し、
既存の一貫した設計、今回Registry再設計はしていない)。
`ImplementationStatus`と自由記述Validation Statusの矛盾する組み合わせ
(例: `NOT_IMPLEMENTED`+`LIVE_VALIDATED`)は発見されなかった。

### Phase5 v1 Allowed / Forbidden Data

`PHASE5_READINESS.md` I節/J節に全文記録。Allowed: J-Quants Price・PIT
Universe・Fundamentals(要新規配線設計)・Positioning price_derived
(Backlog #10解消推奨)。Forbidden: EDINET(PIT不可)・TDnet・Company
IR・Positioning需給4候補・Japan Macro・Global Market・Japan News・
Global News・Consensus(理由はSPEC_UNVERIFIED/FIXTURE_ONLY/NO_
HISTORICAL_VINTAGE等、Capabilityごとに異なる)。いずれもModel/
Architecture/Fixture Testの存在自体は維持する(架空Adapterを作る・
既存Codeを削除する、いずれも行っていない)。

### Proposed Phase5 v1 Scope(提案のみ、実装しない)

PIT-safe Dataset Contractの明文化・Price+PIT Universeのみでの単純な
仮説の一気通貫Backtest・Train/Validation/Locked Test分割の`Experiment
Registry`上での表現設計・Fundamentals新規配線設計、の4項目を次Round
の課題として提案した(`PHASE5_READINESS.md` N節)。今回は実装しない。

### Reviewer Pass(pit-auditor 1回・skeptic-reviewer 1回、Findingsは全て独立に再確認の上で採否判定)

1. **pit-auditor**: `2 FINDINGS(highest severity: LOW)`。この監査は
   Claims-Verificationとして実施(A〜I節の各主張を実Codeへ直接照合)、
   Main Claude自身も独立に`git diff --stat ba8d33b..866feca -- core/
   app.py tests/ scripts/`を実行しProtected Path無変更を再確認した
   (pit-auditor自身はBash Tool制約でこの点を検証できなかったため)。
   - **[LOW、採用・修正]** Section Aの`scripts/jquants_lab_pipeline.py`
     Import一覧が「のみ」と主張しつつ、実際には`lib.data_sources.
     base/convert`・`lib.market_calendar`・`lib.registry.provenance`・
     `lib.reproducibility`・`lib.schemas.experiment/hypothesis`・
     `lib.snapshot`・`lib.strategies.fixed_pipeline_validation`を省略
     していたことを実際にFileを読んで確認した。完全なImport一覧へ
     修正し、重要なのは列挙の完全性ではなくPhase4 Capability/Evidence
     Moduleが一切含まれないことである旨を明記した。
   - **[LOW、採用・修正]** Section CのBacklog #26行が「E節で個別判定」
     と誤って参照していた(正しくはF節)ことを確認し修正した。
2. **skeptic-reviewer**: `PASS_WITH_CONCERNS`。1件のHIGH・1件のMEDIUM
   を独立にDocument/実Code両方を読んで再確認した:
   - **[HIGH、採用・修正]** `READY_WITH_RESTRICTIONS`という単一Label
     が、性質の全く異なる2種類の残作業(Fundamentals=Backtest接続点
     自体が未設計、Positioning=既にConnected配線済みで検証のみ残る)
     を同一Tierに見せてしまうという指摘を、Document自身のSection A/
     K/Nの記述と突き合わせて確認した。B-1表のLabelへ
     `(WIRING_UNDESIGNED)`/`(VALIDATION_PENDING)`のSub-tagを付与し、
     両者が同程度にPhase5で使える状態ではないことを明記する注記を
     追加した。DECISIONS.md本entryの該当箇所も同様に修正した。
   - **[MEDIUM、採用・修正]** E節(RevisionHistory Tie-break)の
     NON_BLOCKER判定が、§12 Aの問い(「発生し得るか」)に対し
     「4銘柄で未観測」という弱い論拠を主根拠にしていた、という指摘を
     確認した(より強い論拠は「そもそもPhase5 v1では自動Signal Loop
     に未接続のため実行経路自体が存在しない」というA節/K節の結論から
     直接導かれるもの)。E節の構成を、より強い論拠を主根拠として先に
     示す形へ差し替え、「4銘柄で未観測」は補助的根拠かつ小標本である
     旨を明記する形へ修正した。将来Fundamentals配線設計時にこの判定を
     無条件に引き継がず再評価すべき旨もN節item 4へ追記した。

Blocker/Highはいずれのpassでも重大な事実誤認ではなくDocumentation
Calibration/Cross-reference/論拠強度の問題だった(判定結論自体
[NON_BLOCKER×2、Blockerゼロ件]はいずれのReviewerもそのまま支持)。
Code変更は無し(Docのみ)。修正後、`pytest`(Lab+Screening Tool合計
933件)・`ruff check`・`ruff format --check`・`mypy`いずれもclean、
`git diff --stat -- core/ app.py tests/ scripts/`で変更が無いことを
再確認した。

## D0062 — Phase5 v1: Hypothesis Validation Pipeline実装 + Pre-run Review

D0061のPhase5 Readiness Gate(READY_WITH_RESTRICTIONS、Allowed Data =
Price + PIT Universeのみ)を受け、Phase5 v1 Hypothesis Validation
Pipelineを実装した。

**A. アーキテクチャ**: 新規`Japanese_Equity_Lab/lib/research/`
Package。既存`lib.schemas.hypothesis.Hypothesis`のLOCK-based
Immutability Patternをそのまま踏襲した`Preregistration`
(`preregistration.py`、DRAFT/PREREGISTERED、Core Fields hashによる
改ざん検知、`revise()`による新ID発行、Train/Validation/Locked Test
3期間の厳密な時系列非重複を`__post_init__`で強制)。`DatasetContract`
(`dataset_contract.py`、データ取得・PIT機構・調整方法等の宣言のみ、
データ自体は保持しない)。`LockedTestGate`/`FileBackedLockedTestGate`
(`locked_test.py`、RESEARCH_RULES.md「Hidden Test隔離」Roadmap
[RESEARCH→VALIDATION→LOCKED_TEST→FUTURE_PAPER_TRADE]をそのまま実装、
一度Unlockした後の再Unlockを拒否、Unlock状態はJSON Lines追記専用で
プロセスをまたいで永続化)。`PreregistrationRegistry`
(`registry.py`、`ExperimentRegistry`と同じ追記専用Pattern)。
`run_split()`(`runner.py`、新規Backtest Engineは作らず既存
`lib.backtest.engine.BacktestEngine`をそのまま呼ぶ薄いWrapper、
Preregistration状態Gate・Locked Test Gateを追加)。既存`Experiment`
schemaへ`preregistration_id`/`dataset_contract_hash`をOptional
追加(拡張、複製ではない)。原則ベースTest `VAL-001`〜`VAL-027`
(`13_tests/test_research_validation_pipeline.py`)。

**B. First Hypothesis(H0001: Short-term Reversal)**:
`04_hypotheses/H0001_2026-08-19_short_term_reversal.md`。直近5営業日
Trailing Close-to-Close Returnが負ならBUY、10営業日保有
(`lib/strategies/short_term_reversal.py`)。既存
`lib.strategies.fixed_pipeline_validation`(20営業日Momentum→
60営業日保有、Pipeline配線確認専用)と機構的に対称だが符号が逆であり、
RESEARCH_RULES.mdが既に記録する「燃え尽きた期間」
(2022-01-04〜2024-12-30・7203/6758/8056/3626)とはMechanism・
パラメータ・対象期間の全てで区別した。Preregistration
(`PREREG0001`)は`scripts/phase5_v1_short_term_reversal.py`
`build_preregistration()`で構築し`.preregister()`で固定、
`06_backtests/preregistrations.jsonl`へ記録済み。

**C. データ境界**: このセッションはJ-Quants公式APIへ接続できない
(EGRESS_BLOCKED)ため、Train/Validation/Locked Testの全期間は
既存の合成Fixture(`13_tests/fixtures/synthetic_jquants_v2_bars.json`、
2026-01-05〜2026-07-03、7203/6758/9984/TOPIX_SYNTH)内に収まるよう
選定した(Train 2026-01-05〜03-04、Validation 03-05〜05-01、
Locked Test 05-05〜07-03)。この一連の実験は明示的に**Smoke Run
(Pipeline配線・Infrastructure Validation)であり投資判断のEvidenceでは
ない**(Preregistration/DatasetContract双方に明記)。実データでの
Locked Test実行はユーザーが自身のPCで別途実行する(Local Validation
Guideを別途用意、D0063以降で言及予定)。

**D. Pre-run Reviewの結果と修正**:

1. **[BLOCKER→修正済み] Split境界を越えたPrice参照**: pit-auditorが
   検出。`scripts/phase5_v1_short_term_reversal.py`の
   `_load_fixture_price_data`が常にTrain〜Locked Test全期間の
   データを取得していたため、`TradingCalendar.range_end`がsplit
   自身のend_sessionより先まで伸び、`BacktestEngine`のRight
   Censoring(D0037)がend_session側で機能せず、Train/ValidationのTrade
   がSplit境界を越えた後続期間(最悪Locked Test期間)のPriceで決済
   されうる状態だった。実際に無効化前のTRAIN実行
   (`BT_PHASE5_V1_H0001_SMOKE_TRAIN`、Registryに保持したまま無効化)は
   `censored_count=0`だったが、修正後の再実行
   (`BT_PHASE5_V1_H0001_SMOKE_V2_TRAIN`)では`censored_count=4`と
   なり、正しくRight Censoringが機能することを確認した。
   修正は2段階: (a)`_load_fixture_price_data`をsplit自身の
   end_sessionまでのみデータ取得するよう修正、(b)`lib/research/
   runner.py`の`run_split()`に`SplitBoundaryLeakageError`による
   構造的Gateを追加(trading_calendar.range_end/benchmark_barsが
   end_sessionを越えていれば即座に失敗、将来の呼び出し側の同種Bugを
   恒久的に検知)。修正確認のため再度pit-auditorを実行し、CLEAN
   (残存Riskはprice_historyの独立range検証が無い点のみだが、
   BacktestEngineのExit解決順序[Calendar先→Price後]に構造的に
   依存する形で間接的にカバーされていることをコード追跡で確認、
   MEDIUM未満のObservationとしてrunner.pyのコメントへ明記)。
   回帰Test`VAL-027`を追加(`13_tests/test_research_validation_
   pipeline.py`)。
2. **[MEDIUM→修正済み] lookback_daysの構造的強制が無かった**:
   skeptic-reviewerが検出。`run_split`は`holding_period_days`のみ
   Preregistrationとの一致を検証しており、`lookback_days`は
   `lib.strategies.short_term_reversal.DEFAULT_CONFIG`という
   Module定数を呼び出し側が直接使うだけで、Preregistrationとの
   一致がCode上保証されていなかった(Module定数が静かに書き換わっても
   検知できない)。`config_from_preregistration_parameters()`
   (`lib/strategies/short_term_reversal.py`)を新設し、実行時の
   Strategy Configを必ずPreregistration.parametersから導出する
   よう`scripts/phase5_v1_short_term_reversal.py`を修正。
   単体Test追加(`13_tests/test_short_term_reversal_strategy.py`)。
3. **[LOW→Backlog、このRoundでは変更しない] Alternative
   Explanationsがやや一般的**: skeptic-reviewerが、5営業日
   Lookback/10営業日Holdという具体的なSignal形状に対して最も
   直接的な代替説明である「Bid-Ask Bounce/Microstructure Noise」
   が、既存の2つの代替説明(取引コスト以下のノイズ/対象期間・銘柄
   依存)の中で明示的に区別されていない、と指摘。この指摘は妥当だが、
   Preregistrationの`alternative_explanations`は既に`.preregister()`
   で固定済みのCore Fieldであり、`allowed_adjustments`は
   Transaction Cost前提の変更のみを許可している(Signal・
   Alternative Explanations等の変更は不許可、Phase5 v1要件§51)。
   Preregistration自身が課すこの制約を尊重し、このRoundでは
   `revise()`による新Preregistration発行は行わず、H0002以降の
   Preregistration Templateへの反映事項としてBacklogに記録する。
4. **[LOW→Backlog] Threshold選定(5日/10日)の理由づけが薄い**:
   「燃え尽きた期間の戦略との対称性・単純性」以外の定量的根拠が
   無い、との指摘。妥当な指摘だが、Preregistrationが既に固定済み
   であるため#3と同じ理由でこのRoundでは変更しない。
5. **[LOW→既知の限界として記録] SmokeデータのUniverse Coverageが
   弱い**: Fixtureの7203が単調増加系列のため、5営業日Trailing
   Returnが負になることが無く、Train/Validation双方で実質的に
   9984銘柄のみがSignalを生成していた(`stock_by_stock_
   distribution`で確認)。Pipeline配線確認としては機能するが、
   複数銘柄でのSignal発火を確認する検証としては弱い。実データでの
   Local Validation実行時にはこの制約は無い(合成データ固有の限界)。

**E. Regression**: `ruff check`/`ruff format --check`/`mypy`
(`core app.py scripts Japanese_Equity_Lab/lib`)いずれもclean、
`pytest`(Lab+Screening Tool)974件全てpass。
`git diff --stat -- core/ app.py tests/`で変更が無いことを確認
(Screening Tool不変)。

## D0063 — Phase5 v1: Locked Test実行・Final Review・Closure

D0062の続き。Locked Test split(`PREREG0001`の`locked_test_period`
2026-05-05〜07-03)を`LockedTestGate`経由で一度だけUnlockし
(`06_backtests/locked_test_audit.jsonl`、reason/actor記録)、一度だけ
実行した(`BT_PHASE5_V1_H0001_SMOKE_V2_TEST`)。

**Final pit-audit(post-Locked-Test)**: CLEAN。Unlock機構の正当性
(単一Unlock Record・Gate Enforcement)、Split境界の正しさ(D0062で
修正済みのBugが再発していないこと、`censored_count`の妥当性)、
Feature/Target計算のPIT安全性(Locked Test開始前のPrice HistoryはLookback
Warmupとして正当、Signal自体はLocked Test期間内のDecision Dateのみで
生成)、Forbidden Data Capability不使用、Reproducibility Fingerprintの
整合性(strategy_hashが全split共通=パラメータ不変の直接証拠)を確認した。

**Final skeptic-review(post-Locked-Test)**: PASS_WITH_CONCERNS。
MEDIUM(3 splitとも実質的に単一銘柄[9984]のみでのBacktestであることを
Conclusionへ明記すべき)→`12_reports/experiment/BT_PHASE5_V1_H0001_
SMOKE_V2_2026-08-19_report.md`と`H0001_...md`双方へ明記して対応。
LOW(H0001.md自体に「投資判断のEvidenceではない」旨が無い)→H0001.mdへ
追記して対応。Cherry-pick・Data Snooping・Benchmark誤認については
Findingなし(3 splitとも一貫して`excess_return`が負・`win_rate=0.0`
であり選択的な強調の余地が無いこと、Preregistrationが1版のみで
`revise()`が無いこと、`allowed_adjustments`が一度も適用されていない
ことを確認済み)。

**Conclusion**: `INSUFFICIENT_EVIDENCE`(SUPPORTED/PARTIALLY_
SUPPORTED/INCONCLUSIVE/CONTRADICTEDのいずれでもない)。Locked Test
の`excess_return`はPreregistrationのFalsification Condition
(`<=0`)を機械的に満たしたが、合成Fixtureデータかつ実質的に単一銘柄・
3トレードのみという極小サンプルであるため、Short-term Reversal仮説
そのものへのEvidenceとしては不十分、という誠実な結論とした
(理由の詳細は上記Reportを参照)。実データでのLocked Test実行手順は
`PHASE5_V1_LOCAL_VALIDATION_GUIDE.md`として別途用意した。

**Closure**: `PHASE5_VALIDATION_ARCHITECTURE.md`(`lib/research/`の
設計判断まとめ)を新規作成。Regression(`ruff`/`mypy`/`pytest`)は
Completion Report側で最終確認する。Phase5 v1のScopeはこれで完了とし、
Phase5 v2・Fundamentals/Positioning接続・News/Macro/Consensus使用・
D0057解決・Portfolio/Decision Engine・自動売買のいずれもこのRoundでは
着手しない(Phase5 v1 kickoff要件§73)。

## D0064 — Phase5 v1.1: Real-Data Validation Experiment(Code Complete、実行はローカル待ち)

D0062/D0063(Phase5 v1、合成FixtureによるSmoke Run)を受け、H0001を
**実際のJ-Quants Price + PIT Universeデータ**で検証するRound。目的は
「儲かる戦略を発見すること」ではなく「Phase5 v1 Pipelineが実データ上でも
End-to-Endで正しく・再現可能に動作するか」(Primary Question)と、
副次的に「H0001に実データ上でさらなる調査に値するEvidenceがあるか」
(Secondary Question)を構造的に分離して確認すること。

**A. Repository Reality Check**: このセッションのEgressは
`api.jquants.com:443`/`jpx.gitbook.io:443`いずれもProxy Status Endpoint
(`/__agentproxy/status`)の`recentRelayFailures`で`connect_rejected`
(403、Policy Denial)と確認。`.env`/`JQUANTS_API_KEY`もこのセッションには
存在しない。したがって**実データでのRun自体はこのセッションでは実行
できない**(Phase5 v1.1要件§37に従い、Fake/Mockで代替して「実行した」と
主張しない)。

**B. 実装(`scripts/phase5_v1_1_h0001_real_data.py`、新規)**: 新しい
Backtest Engineは作らず、Phase5 v1で確立済みの`lib.research.*`
(`Preregistration`/`DatasetContract`/`run_split`/`FileBackedLockedTest
Gate`/`PreregistrationRegistry`)をそのまま再利用する薄いDriver。

1. **Preregistration Lineage**: `PREREG0001`(Phase5 v1のSmoke Run)を
   `Preregistration.revise()`し、`preregistration_id=PREREG0001_R1`・
   `parent_preregistration_id=PREREG0001`として新規発行。
   `dataset_contract_id`/`universe_definition`/Train・Validation・
   Locked Test 3期間/`benchmark`のみ上書きし、`primary_metric`/
   `parameters`(`lookback_days=5`/`holding_period_days=10`)/
   `falsification_condition`/`forbidden_capabilities`/
   `alternative_explanations`/`secondary_metrics`/`allowed_adjustments`
   は全て親からそのまま継承(Hypothesis Drift禁止、Phase5 v1.1要件
   §6/§22)。合成H0001のExperiment/Preregistrationは一切上書き・削除
   しない(§5/§36)。`experiment_id=BT_PHASE5_V1_1_H0001_R1`
   (`_TRAIN`/`_VALIDATION`/`_TEST`Suffix)は合成Smoke Runの
   `BT_PHASE5_V1_H0001_SMOKE_V2_*`と明確に別ID。
2. **Dataset Contract**(`DC0002_JQUANTS_REAL_V1`): `/v2/equities/
   bars/daily`・`/v2/markets/calendar`・`/v2/indices/bars/daily/
   topix`・`/v2/equities/master`の実データを宣言。
3. **Real Data Coverage Check**(`--step coverage-check`): Strategy
   Return/Signal件数を一切計算せず、行数・日付Coverage・欠損Bar・
   Corporate Action件数・TOPIX Coverage・PIT Universe該当銘柄数のみを
   表示する(§8/§11、`test_realval003_*`で構造的に保証)。
4. **Real Benchmark**: 実TOPIX(`/v2/indices/bars/daily/topix`)を使用。
   公式公表済みの過去Index値は当時の実際の構成銘柄を反映済みであり、
   「現在の構成銘柄を過去へ遡及適用する」形のLook-aheadを構造的に含まない
   ため、新規Benchmark Engineを作らずにPIT安全性を満たす(§17/§18)。
5. **Universe**: `lib.universe.ListingBasedUniverseProvider`
   (実`/v2/equities/master`由来)を`run_split()`へ渡し、Current
   Universeは使用しない(§12)。
6. **Missing Bars / Split境界**: Phase5 v1で確立済みの`BacktestEngine`
   Missing Bar処理(欠損はUNEXECUTABLE等で明示、0埋め・Flat Price埋め
   なし)と`SplitBoundaryLeakageError`(D0062)をそのまま継承・再利用
   (§14/§46、新規変更なし)。

**C. Pre-run Review**:

1. **pit-auditor MEDIUM(修正済み)**: `lib.universe.UniverseSnapshot.
   resolution`/`survivorship_bias_unresolved`は`BacktestEngine.run()`
   内部でdecision_dateごとに解決されるが、`BacktestMetrics`に該当Field
   が無いため`Experiment`Recordへ伝播しない。`lib/backtest/engine.py`/
   `BacktestMetrics`(複数の既監査済みPipelineが共有)を変更するのは
   このRoundの「最小限のReal-data統合Gapのみ」というScope(§46)を
   超えるため、より小さい修正を選択: `_run_and_record()`が各Split境界
   (開始・終了)で`universe_provider.as_of()`を独自に呼び、
   `resolution`(+`survivorship_bias_unresolved`)のSummaryを
   `Experiment.notes`の`universe_resolution=[...]`として記録する。
   回帰Test(`test_pit_audit_medium_fix_run_and_record_persists_
   universe_resolution_into_notes`、Fake Adapter + tmp-path Registryで
   End-to-Endに`Experiment.notes`の内容を検証)を追加。
2. **pit-auditor LOW(修正済み)**: `DatasetContract.delisting_
   handling`が「PIT UniverseによりSurvivorship Bias防止」を無条件の
   既成事実として記述していたが、実際の`/v2/equities/master`の
   Delisting Field網羅性は未検証であるため、設計意図であり保証では
   ない旨へ文言を修正。
3. **pit-auditor LOW(修正済み、文書化のみ)**: `/v2/equities/master`
   をTrain/Validation/Locked Testの各Split実行ごとに独立して
   (`as_of`Pin留めなしで)取得しているため、実Master Dataが取得
   タイミング間で変化した場合、3 splitが厳密に同一のUniverse基盤を
   共有する保証はない。ただし各Splitの`SnapshotManifest`/
   `dataset_hash_from_snapshots`により個別のRaw Snapshotとして記録
   されるため、サイレントな不整合ではない(再現性検証時にSnapshot
   Hashを比較すれば検出可能)。`DatasetContract.notes`へ明記。
4. **skeptic-reviewer LOW × 3(修正済み)**: (a)モジュールDocstring
   「Result Inspection Cannot Precede Preregistration」の保証根拠が
   誤って「Import欠如」(構造的)と書かれていたが、実際は`lib.
   strategies`/`lib.backtest.engine`をModule Top-levelでImportして
   いる(他Stepで使用するため)。実際の保証は「`step_coverage_check()`
   の関数本体がこれらを呼ばない」という振る舞い的なものであり、
   Docstringを訂正。(b) Primary Question(Pipeline検証)とSecondary
   Question(Hypothesis検証)の区別をDocstringへ明記(§7)。
   (c)既定`--codes`(7203/6758/8056/3626)がRESEARCH_RULES.mdの
   「燃え尽きた期間」記録と同じ銘柄集合であり、独立したUniverse選定
   根拠が無いことをDocstringへ明記。
5. **副次的に発見・修正した実装Gap(Reviewer指摘ではなく自己発見)**:
   `main()`が`load_dotenv()`を呼んでいなかった(既存の`jquants_lab_
   pipeline.py`/`fetch_jquants_local_snapshot.py`は両方とも呼んでいる
   のに、このScriptだけ欠落していた)。`.env`にAPIキーを設定しても
   環境変数へ別途Exportしない限りローカル実行時に「JQUANTS_API_KEY が
   設定されていません」で失敗する状態だった。`main()`冒頭へ
   `load_dotenv()`を追加し、構造Testで回帰防止。

**D. Test**: `Japanese_Equity_Lab/13_tests/test_phase5_v1_1_real_data_
script.py`(新規、11Test、REALVAL-002/003/006/007/009/010相当+
pit-auditor MEDIUM修正の回帰Test+`load_dotenv()`回帰Test)。
REALVAL-004/005/008相当は既存`VAL-027`/`lib.backtest.engine`Test/
`VAL-016`が既にCoverするため重複させない(Module Docstringに明記)。
実ネットワーク通信は一切行わず、`JQuantsAdapter`のDependency
Injection Point(既存`test_data_sources.py`と同じPattern)を使用。

**E. 実行状態**: **`CODE_COMPLETE_AWAITING_LOCAL_REAL_DATA_RUN`**。
実データでのTrain/Validation/Locked Test実行は、このセッションの
Egress制約によりこのRoundでは行っていない(§37/§49に従い、実行した・
COMPLETEだと主張しない)。ユーザー自身のローカル環境での実行手順は
`PHASE5_V1_LOCAL_VALIDATION_GUIDE.md`(新Scriptの実際のCLIを使う形へ
全面更新)を参照。`06_backtests/preregistrations.jsonl`/
`experiment_registry.jsonl`に`PREREG0001_R1`/`BT_PHASE5_V1_1_H0001_R1_*`
は**まだ記録されていない**(このセッションでは`step_preregister`/
`_run_and_record`を実Registryに対して一度も実行していないことを
`grep`で確認済み)。

**F. Regression**: `ruff check`/`ruff format --check`/`mypy`
(`core app.py scripts Japanese_Equity_Lab/lib`)いずれもclean、
`pytest`(Lab+Screening Tool)985件全てpass。
`git diff --stat -- core/ app.py tests/`で変更が無いことを確認
(Screening Tool不変)。Phase5 v1.1のScopeはこれで完了とし、H0002・
Fundamentals/Positioning接続・Phase5 v2・D0057解決・Portfolio/
Decision Engine・自動売買のいずれもこのRoundでは着手しない
(Phase5 v1.1 kickoff要件§51)。

## D0065 — Phase5 v1.1: Real-Data Availability Constraint Resolution(PREREG0001_R1放棄、PREREG0001_R2再設計)

D0064後、ユーザーがローカル環境で`scripts/phase5_v1_1_h0001_real_
data.py --step coverage-check`を実際に実行した。この結果、当初の
`PREREG0001_R1`期間設計(Train 2015-2019/Validation 2020-2021/Locked
Test 2025)は現在の契約プラン下で取得不能と判明した。このRoundは
その事実をResearch Historyへ誠実に記録し、Resultを一切見ないまま
新しい期間設計(`PREREG0001_R2`)へ再設計することが目的である。
**新しいStrategy・パラメータ探索は行っていない。**

**A. Observed API Behavior(このRepositoryが直接確認した事実)**:

| Request範囲 | 結果 |
|---|---|
| 2022-01-04 〜 2022-12-30 | 取得成功 |
| 2025-01-06 〜 2025-12-30 | 取得成功 |
| 2021-01-04 〜 2021-12-30 | HTTP 400 |
| 2020-01-06 〜 2021-12-30 | HTTP 400 |
| 2015-01-05 〜 2025-12-30 | HTTP 400 |

7203/TOPIX/Trading Calendar/PIT Universeの基本経路自体は2022年・
2025年の両方で正常動作しており、`step_coverage_check()`のPipeline
配線自体に問題は無い。Strategy Return/Signal件数は一切確認していない
(Coverage Checkのみ)。

**B. User-reported Plan Constraint(このRepositoryが未検証、区別して
記録)**: ユーザーの認識では現在の契約プラン(Light、D0031で既出)は
過去約5年分のみ履歴取得可能。このセッションはJ-Quants公式ドキュメント
(`jpx.gitbook.io`)へ引き続き接続できない(EGRESS_BLOCKED)ため、
この「約5年」という具体的な数字を公式仕様として確認したものではない。
**Aの表(Observed API Behavior)とBのUser-reported Plan Constraintは
明確に別カテゴリとして記録する**(Observed Factを未検証の推測で
上書きしない、CLAUDE.md「未確認のSource仕様を推測で埋めない」原則)。
2021年と2022年の間に境界があるというObserved Factは、Bの「約5年」
という認識と整合的ではあるが、Aの表それ自体から導かれる結論は
「2022-01-04以降・2025-12-30以前の範囲では少なくとも単年Requestは
成功する」ことのみである。

**C. `PREREG0001_R1`の状態**: **`DESIGN_ABANDONED_PRE_RUN`**
(Formal Run前にData Availability制約により実行不能と判明したため
放棄)。重要な点として、`PREREG0001_R1`は`Preregistration.
preregister()`によってRegistry(`06_backtests/preregistrations.
jsonl`)へ一度も記録されていない(D0064時点でもこのRoundの時点でも
`grep`で0件を確認済み)。したがって**Immutability違反やSilent
Overwriteは発生していない** — `PREREG0001_R1`は単にコード上の定数・
`PHASE5_V1_LOCAL_VALIDATION_GUIDE.md`上の期間案として存在した
「実行前に破棄された計画」であり、Research Registry上のRecordを
書き換えたわけではない。この区別(Registry上のRecordの改ざん
禁止 vs 未実行の計画の変更)は重要であり、後者は当然自由に変更できる。
この経緯自体は消さず、この節として記録する(RESEARCH_RULES.md
「失敗した実験を削除しない」の精神を、実行前の計画放棄にも適用)。

**D. `PREREG0001_R2`の設計(新しいLineage、Resultは一切見ずに決定)**:
`scripts/phase5_v1_1_h0001_real_data.py`の`PREREGISTRATION_ID`/
`EXPERIMENT_ID`定数を`PREREG0001_R2`/`BT_PHASE5_V1_1_H0001_R2`へ
変更した(`PARENT_PREREGISTRATION_ID=PREREG0001`は不変、Lineageは
兄弟関係— `R1`を`revise()`したのではなく、未実行の`R1`計画を
破棄して`PREREG0001`から新規に`R2`を`revise()`する)。変更した
Core Fieldsは実データ固有のもの(`dataset_contract_id`/`universe_
definition`/3期間/`benchmark`)のみで、`primary_metric`/
`parameters`(`lookback_days=5`/`holding_period_days=10`)/
`falsification_condition`/`forbidden_capabilities`/`alternative_
explanations`/`secondary_metrics`/`allowed_adjustments`は一切
変更しない(既存Test`test_realval010_build_real_preregistration_
uses_revise_lineage`が構造的に保証)。

提案期間(Aで確認済みの2022-2025の範囲内、Chronological・非重複):

- Train: 2022-01-04 〜 2023-12-29(約2年)
- Validation: 2024-01-04 〜 2024-12-30(約1年)
- Locked Test: 2025-01-06 〜 2025-12-30(約1年、単独Requestとして
  既に取得成功を確認済み)

**Train/Validation比率(2年/1年)の根拠**(skeptic-reviewer LOW
Finding対応): Locked Test=2025年は独立に取得成功を確認済みの範囲と
一致させることを優先して固定した。残る2022-2024の2年をTrain/
Validationへどう配分するかは、機械学習における一般的な「学習データを
検証データより多く確保する」慣行(Trainを厚めに)以上の、Result依存の
根拠は無い。境界(2023-12-29/2024-01-04)をこれ以外の日付にする
具体的な理由も無い。この点はskeptic-reviewerに指摘されるまで明示
していなかったため、ここに明記する — Strategy Resultを見て選んだ
比率ではないが、「2年/1年」以外の配分(例: 1年/2年)を排除する
積極的な理由も無いことを正直に記録する。

**重要な未確認事項**: `_load_real_price_data()`は`train_period_start`
から各Splitのend_sessionまでを1Requestで要求する設計のため、Locked
Test実行時には2022-01-04〜2025-12-30という約4年分が単一Requestに
なる。Aで確認済みなのは単年Requestの成功と、2015年を含む11年
Requestの失敗のみであり、**2022年以降だけに限定した複数年単一
Requestが成功するかどうかは未確認**。したがって`PREREG0001_R2`は
**このRoundでは`preregister()`によってRegistryへ`freeze`していない**
(このセッション自身がEGRESS_BLOCKEDのため、この確認ができない)。
ユーザーが`PHASE5_V1_LOCAL_VALIDATION_GUIDE.md` C節の追加Coverage
Check(`--start 2022-01-04 --end 2025-12-30`)を実行して成功を確認した
後、同Guide E節の`--step preregister`コマンドで初めてFreezeする
(この段取り自体もResult非依存、純粋なAPI到達可否確認)。

**E. Universe再検討**: 7203/6758/8056/3626をそのまま使用する(変更
しない)。より広いPIT Universe(`lib.universe`)から機械的・
事前定義可能な方法(例: `/v2/equities/master`のPrime Market
共通株式をCode昇順で先頭K件選ぶ等、Strategy Resultに依存しない
選定Rule)で選ぶ代替案を検討したが、このRoundでは実施しない。
理由: (1)現行`step_coverage_check()`は`--codes`で指定された銘柄の
Universe該当性のみを報告する設計であり、全Universe列挙には新しい
出力機能の追加が必要(Phase5 v1.1要件§46「最小限のReal-data統合Gap
のみ」のScopeを超える)、(2)このRoundの目的はStrategyやUniverseの
改善ではなくData Availability制約への対応であり、Universe変更を
同時に行うと変更の原因が混在する。4銘柄に独立した選定根拠が無い
という限界(D0064で既出)は解消されないままBacklogとして残す。
Universe変更を将来行う場合は、既存の`revise()` Lineage機構により
`PREREG0001`(または`R2`)の子として新しいIDを発行し、既存の
Preregistration/Experiment RecordをSilent Overwriteしない
(D0064で確立済みの原則をそのまま適用)。

**F. Confirmation-Bias / Research-Integrity Review**: このRoundの
再設計案が以下のBiasを含まないか、独立したskeptic-reviewer(read-only、
コードは変更しない)に確認させた。

- **Period Cherry-picking**: 提案期間(2022-2025)はAで確認した
  「取得可能」範囲の外側を一切含まない機械的な選択であり、複数の
  候補期間からStrategy Resultを見て選んだものではない(そもそも
  Strategyは一度も実行していない)。
- **Post-hoc Redesign**: このRound自体がPost-hoc Redesignだが、
  その理由は純粋なAPI到達可否(HTTP 400)であり、Strategy Resultの
  観測を理由とした変更ではない。Falsification ConditionもPrimary
  Metricも不変。skeptic-reviewerが確認した追加の間接経路として、
  D0037の合成Fixture以前のE2E疎通確認(20営業日Momentum・燃え尽きた
  期間)で「Censoring[`OUTSIDE_DATA_RANGE`]が期間末尾に集中する」
  という定性的観察が過去に得られていたが、これはExecution/Censoring
  Timing一般の事実であり、H0001(5営業日Reversal)のReturn自体には
  接続しない。実データのReturn数値自体はRepository内のどこにも
  永続化されていない(Registry・Report・Archiveいずれも確認済み)。
- **Insufficient History**: Train+Validation+Locked Testの合計が
  約4年(約1000営業日 × 4銘柄)しかない。5営業日Reversal・10営業日
  保有という短期Strategyであるため、営業日単位のSample数自体は
  Phase5 v1のSmoke Runより大幅に増える見込みだが、複数の市場Regime
  (景気循環・金利環境の変化等)を跨いだ検証は構造的に不可能。
  **`LIMITED_REAL_DATA_WINDOW`として明示的に記録する**(既存の
  `INSUFFICIENT_EVIDENCE` Conclusion Categoryとは別軸の、データ
  提供期間そのものの限界を指すLabelとして、Backlogおよび将来の
  Conclusion Recordで使用する)。skeptic-reviewerのMEDIUM Finding:
  RESEARCH_RULES.md「Sample Metricsの用語とholding期間の重複」節
  (`unique_entry_dates`が`trade_count`より著しく少ない場合は
  「多数の独立した検証」ではなく「少数の市場局面への賭け」である
  ことを明記せよ、という既存Rule)が、4銘柄・10営業日保有という
  このRoundの設計にまさに該当する状況にもかかわらず、当初のGuide
  Falsifiable Checklistに含まれていなかった。`PHASE5_V1_LOCAL_
  VALIDATION_GUIDE.md` H節へ`unique_entry_dates`/`trade_count`の
  比較を明示的な確認項目として追加した(この節末尾に反映)。
- **Universe Cherry-picking / Burned-period Contamination(結合評価)**:
  最も重要な指摘。当初この2つを別々のBullet(4銘柄は変更していない
  こと、期間重複)として個別に評価していたが、skeptic-reviewerの
  MEDIUM Findingにより、**両者を独立に評価するのは不十分**と判断を
  改めた。提案したTrain+Validation期間(2022-01-04〜2024-12-30)は、
  RESEARCH_RULES.mdの「燃え尽きた期間」記録(2022-01-04〜
  2024-12-30・同じ4銘柄[7203/6758/8056/3626]・20営業日Momentum→
  60営業日保有)と**日付範囲・銘柄の両方が完全に一致**する。「燃え尽きた」
  の定義は期間・銘柄・Strategyパラメータの組み合わせ全体であり、
  H0001のMechanism(5営業日Reversal・10営業日保有、燃え尽きた組み合わせ
  の20/60営業日Momentumとは符号・長さとも異なる)は技術的には異なる
  組み合わせのため、Rule上は違反ではない。しかし、**日付軸・銘柄軸の
  いずれか一方でも独立していれば残る「未見性」の余地が、両軸とも
  一致することで完全に失われている**(skeptic-reviewerの表現:
  「技術的な組み合わせの違いはBlindnessを完全には回復しない」)。
  これはAvailability制約から機械的に強制されたものであり
  Confirmation Biasの意図は無い(Strategy Resultを見て期間を選んだ
  のではなく、逆にResultを見る前に制約から導出された)が、この
  重複の「技術的にはRule違反ではない」という結論と「Evidence
  としての解釈上は真のOut-of-Sample Testより弱く扱うべき」という
  結論は両立する、とskeptic-reviewerと合意した。

  **構造的なCommitment(narrativeだけで終わらせない)**: 当初はこの
  懸念をDECISIONS.mdの記述だけに留めていたが、skeptic-reviewerの
  指摘(「三か月後に忘れられても何も失敗しない」)を受け、
  `PHASE5_V1_LOCAL_VALIDATION_GUIDE.md` H節(Falsifiable Checklist)
  へ以下を明示的な必須確認項目として追加した(このRoundの一部として
  既に反映済み): 将来のConclusion Recordは、(1)ticker重複と
  period重複を結合した一文で明示すること(片方だけの言及では不可)、
  (2)この重複のためEvidence Strengthを真のOut-of-Sample Testより
  弱く扱うことを明記すること。これによりQ節(Trade/Ticker
  Concentration)・R節(Synthetic vs Real Comparison)への反映が
  「書き忘れられる」リスクを、Checklist上の必須項目として構造化した
  (完全な強制[Testによる自動検証]ではなく、人間が従うChecklistでの
  強制である点は限界として残る — 将来Round候補としてBacklogに記録)。

**G. PIT Review**: このRoundはコード変更が定数名(`PREREG0001_R1`
→`_R2`、`EXPERIMENT_ID`同様)とDocstring/Guide文面のみであり、
`lib.research.*`/`lib.backtest.engine`本体には一切触れていない。
D0064で確認済みのPIT機構(Split境界Gate・PIT Universe・Missing Bar
処理・Real Benchmark)はそのまま維持される。新しい期間案
(Train 2022-01-04〜2023-12-29/Validation 2024-01-04〜2024-12-30/
Locked Test 2025-01-06〜2025-12-30)はChronological・非重複であり、
`Preregistration.__post_init__`が構造的に強制する制約を満たす。

**H. Files Changed**: `scripts/phase5_v1_1_h0001_real_data.py`
(定数`PREREGISTRATION_ID`/`EXPERIMENT_ID`を`_R1`→`_R2`、
Docstringを新期間・R1放棄の経緯・燃え尽きた期間との重複説明へ
更新)、`Japanese_Equity_Lab/13_tests/test_phase5_v1_1_real_data_
script.py`(ハードコードされた`"PREREG0001_R1"`Literal 2箇所を
`"PREREG0001_R2"`へ更新)、`PHASE5_V1_LOCAL_VALIDATION_GUIDE.md`
(全面更新、Observed API Behavior表・追加Coverage Check手順・
新期間案・燃え尽きた期間との重複の明示を追加)。

**I. 実行状態**: 引き続き**`CODE_COMPLETE_AWAITING_LOCAL_REAL_
DATA_RUN`**。`PREREG0001_R2`はこのRoundでも`preregister()`により
Registryへ記録していない(C節の未確認Multi-year Request確認を
ユーザーがローカルで実施した後にFreezeする設計、D節参照)。
Train/Validation/Locked Testはこのラウンドでも実行していない。

**J. Regression**: `ruff check`/`ruff format --check`/`mypy`
(`core app.py scripts Japanese_Equity_Lab/lib`)いずれもclean、
`pytest`(Lab+Screening Tool)985件全てpass(定数変更に伴う
Test文字列更新2箇所を含む)。`git diff --stat -- core/ app.py
tests/`で変更が無いことを確認(Screening Tool不変)。H0002・
Parameter Search・Fundamentals/Positioning接続・Phase5 v2・
D0057解決・Portfolio/Decision Engineのいずれもこのラウンドでは
着手しない。

## D0066 — Phase5 v1.1: Accidental Preregistration Reconciliation(PREREG0001_R1採用、R2発行取消)

D0065の再設計(`PREREG0001_R2`として発行予定だった2022-2025期間案)を
実行に移す過程で、ユーザーのローカルPC上でID/Process上の事故が発生した。
このRoundはResearch Historyを一切削除・改竄せず、既存Architectureに
沿って最小限の修復で整合させることのみを目的とする。**新しいHypothesis
・Strategy・Universe・Periodの探索は一切行っていない。**

**A. 実際に何が起きたか(ユーザー報告、このセッションはUncommitted
Local Fileを直接検証できないため、報告内容として記録する)**:
ユーザーが最新版を`git pull`する前の旧Version Script(`PREREGISTRATION_
ID`定数がまだ`"PREREG0001_R1"`のまま、かつCLI引数は2022-2025設計の
日付を渡した状態)で`--step preregister`を実行した。その結果、
`06_backtests/preregistrations.jsonl`(Uncommitted、`git status`で
`M`)へ、**中身はD0065で設計した2022-2025のReal-data案そのものだが
IDが`PREREG0001_R1`**というRecordが`PREREGISTERED`状態で追記された。
その後`git pull`し、現在のScriptは(前Roundの結果)`PREREGISTRATION_
ID = "PREREG0001_R2"`を指すようになっていたため、IDが食い違った。

**B. 不整合の原因**: 単純なID/Timing事故であり、Result依存の
Redesignではない。旧Scriptが偶然`PREREG0001_R1`という定数を保持して
いた時点(このセッションが後のRoundで`R2`へRenameする前)で、
ユーザーが既にD0065時点で決定済みだった2022-2025の期間・Universe・
Dataset Contract・Benchmark・ParameterをCLI引数として渡して実行した
ため、「新しい設計が旧IDでFreezeされた」という結果になった。

**C. Research Integrity Impact(実装されたImmutability/Lineage
Semanticsと照合した判定)**:

- **Preregistration Integrity**: **損なわれていない**。
  `lib/research/preregistration.py`の`Preregistration.preregister()`
  は一度呼ばれた後は`PreregistrationImmutabilityError`なしに変更
  できず、`revise()`のみが新IDでの派生を許す。今回の事故はこの
  機構を一切迂回・破壊していない — 単に「どのIDでFreezeされたか」
  という表面的なLabelの食い違いであり、Freezeされた中身(Core
  Fields)自体は一度もRewriteされていない。
- **Confirmatory Status**: **損なわれていない**。`PreregistrationRegistry.
  record()`は重複ID拒否のみを行い、Freeze後にStrategy Return/Signal
  Performanceを見る経路をそもそも持たない。ユーザーは今回の事故の
  前にも後にもTrain/Validation/Locked Testのいずれも実行しておらず
  (§5、ユーザー報告)、Coverage Check(Row数・Missing Bar・PIT
  Universe該当数のみ)以外の観測は一切行われていない。したがって
  「Resultを見てからDesignを決めた」という懐疑対象になる経路が
  存在しない。
- **Locked Test Integrity**: **損なわれていない**。`06_backtests/
  locked_test_audit_real.jsonl`はまだ作成されていない(Unlock未実施)。
  `FileBackedLockedTestGate`のUnlock記録が無いため、Locked Test
  Access自体が構造的に不可能な状態のまま。

**D. 検討した選択肢**:

- **A. R1をAccidentalとして履歴に残し、予定通りR2を正式発行する**:
  却下。R1の中身がR2として発行する予定だった内容と一致するため、
  実質的に同一Experimentの重複Preregistrationを2つ作ることになる
  (Decision Principle #4「Unnecessary experiment proliferationを
  避ける」に反する)。
- **B. R1のCore DesignがR2と同一であることを確認した上でR1を正式な
  Real-data Preregistrationとして採用し、Script/D0065側をR1へ整合
  させる**: **採用**。理由はEを参照。
- **C. 既存Architecture上の正式なabandon/supersede/invalidate
  mechanismを使う**: 該当する専用Mechanismは存在しない
  (`PreregistrationRegistry`はrecord/all/getのみを提供し、削除・
  状態変更APIを持たない、既存の`PreregistrationStatus`もDRAFT/
  PREREGISTEREDのみで「Abandoned」等の中間状態を持たない)。新設する
  ことも検討したが、これは「単なるID事故」のためだけに恒久的な
  新Registry機構を追加することになり、Decision Principle #6
  「今回だけのための複雑なRegistry機構を作らない」に反するため
  見送った。既存の`revise()` Lineage機構(親Recordを変更せず新ID
  で派生する)は、あくまで「Result後に設計を変える」ケース向けの
  Mechanismであり、今回のような「Result前のID Label訂正」には
  そのまま適合しない — これもBの選択(Registry Dataそのものには
  一切触れず、Repository側[Script定数・Doc]をRegistryの実データへ
  合わせる)を後押しする理由になった。

**E. 採用した整合方法(Option B)**: `PREREG0001_R1`(ユーザーの
Registry上に既に`PREREGISTERED`状態で存在するRecord)を正式な
Phase5 v1.1 Real-data Preregistrationとして採用する。`PREREG0001_R2`
は発行しない(取消)。**`preregistrations.jsonl`のRecord自体は一切
変更しない**(手作業削除・書き換え・`git restore`によるRevert、
いずれも行わない — このセッションはそもそもUncommittedな
ローカルFileへ直接アクセスできないため、変更しようにも変更できない、
という制約もこの判断を後押しする)。修復は完全に「Repository側
(Script定数・Docstring・Guide・DECISIONS.md)がRegistry上の実データ
に合わせて自分自身を訂正する」形で行った。これはPrinciple順位1-3
(History不変・Result未閲覧の維持・Immutability非侵害)を自動的に
満たしつつ、Principle 4-6(不要な複製回避・既存Architecture優先・
新規機構不要)も満たす、最小の修復である。

**F. Registry / Preregistration State After Reconciliation**:
`06_backtests/preregistrations.jsonl`はこのセッションからは変更
していない(ユーザーのローカルEnvironmentにある`PREREG0001`+
`PREREG0001_R1`の2Record構成を、そのまま正式な状態として扱う)。
`06_backtests/experiment_registry.jsonl`/`locked_test_audit_real.
jsonl`への新規Recordはこのラウンドでも一切追加していない(Train/
Validation/Locked Testを実行しないため)。

**G. Code Changes**: `scripts/phase5_v1_1_h0001_real_data.py`の
`PREREGISTRATION_ID`/`EXPERIMENT_ID`定数を`_R2`→`_R1`へ戻し、
`Experiment.notes`/`DatasetContract.notes`内の`H0001-R2`Literalも
`H0001-R1`へ戻した。Docstringの「Preregistration Lineage」節・
「対象銘柄の既定値について」節・末尾の使い方例を、今回の2段階の
経緯(放棄された最初のR1計画→R2として計画→事故でR1として実際に
Freeze→R1をそのまま採用)が正確に伝わるよう書き直した。
`PHASE5_V1_LOCAL_VALIDATION_GUIDE.md`はC節(Multi-year Coverage
Checkが既に成功済みであることを反映、978 sessions/4銘柄・
missing_open=0・missing_close=0・TOPIX 978 bars・6758 Corporate
Action 1件・4銘柄PIT Universe eligible)・D/E/F/G節(ID表記を
`_R1`へ統一、E節は「既にFreeze済み、再実行不要」という案内へ
書き換え)を更新した。`Japanese_Equity_Lab/13_tests/test_phase5_
v1_1_real_data_script.py`のHardcoded Literal 2箇所(`"PREREG0001_
R2"`→`"PREREG0001_R1"`)・Module Docstring Title・前Roundで追加した
回帰Testの名前(`_r2_`→`_real_data_`、中身のDate Assertionは変更
なし)を更新した。`lib/research/*`・`lib/backtest/engine.py`等の
Core Library・`Preregistration`/`PreregistrationRegistry`の実装は
一切変更していない(既存Architectureをそのまま使う、新規Mechanism
は追加しない)。

**H. Tests / Regression**: Code Behaviorの変更は無い(定数値と
Docstring/Testのラベル文字列のみ)ため、新規Targeted Testは追加して
いない。既存の回帰Test(前Roundで追加した`test_d0065_r2_period_
design_satisfies_chronological_non_overlap`、Nameのみ`test_d0065_
real_data_period_design_satisfies_chronological_non_overlap`へ
Rename)は`PREREG0001_R1`という新しいID文字列の下でも、D0065の
実際の6期間日付が`Preregistration.__post_init__`のChronological
Checkを通過することを引き続き検証する。`ruff check`/`ruff format
--check`/`mypy`(`core app.py scripts Japanese_Equity_Lab/lib`)
いずれもclean、`pytest`(Lab+Screening Tool)986件全てpass。
`git diff --stat -- core/ app.py tests/`で変更が無いことを確認
(Screening Tool不変)。

**I. 実行状態**: 引き続き**`CODE_COMPLETE_AWAITING_LOCAL_REAL_
DATA_RUN`**。Train/Validation/Locked Testはこのラウンドでも実行
していない。Locked Testはunlockしていない。Strategy Parameter・
Universe・Periodのいずれも変更していない。次にユーザーがローカルで
打つべきコマンドは`PHASE5_V1_LOCAL_VALIDATION_GUIDE.md` F節
(`--step train`)から(E節のPreregisterは既に完了済み、再実行不要)。
H0002・Parameter Search・Fundamentals/Positioning接続・Phase5 v2・
D0057解決・Portfolio/Decision Engineのいずれもこのラウンドでは
着手しない。

## D0067 — Phase5 v1.1: Real-Data Final Audit & Phase Close(PARTIALLY_SUPPORTED、COMPLETE)

ユーザーがローカルPCでTrain/Validation/Locked Test(`PREREG0001_R1`)を
実行し、Registry(`preregistrations.jsonl`/`experiment_registry.jsonl`/
`provenance.jsonl`/`locked_test_audit_real.jsonl`)をCommit `d0da7c3`
としてPushした。このRoundはその実際のArtifactをGitHub上の実体
(Promptの数値ではなく)から再確認し、Final PIT Audit・Final Skeptic
Reviewを実施した上でPhase5 v1.1のClose判定を行う。**新しいExperiment・
Strategyは作らず、Locked Testも再実行しない。**

**A. Repository Reality Check**: `git pull`により4File(`preregistrations.
jsonl`/`experiment_registry.jsonl`/`provenance.jsonl`/`locked_test_
audit_real.jsonl`)への追記のみを確認(Commit差分は+8行、Code変更
ゼロ)。`preregistrations.jsonl`の`PREREG0001_R1`はD0065/D0066の設計
(Train 2022-01-04〜2023-12-29/Validation 2024-01-04〜2024-12-30/
Locked Test 2025-01-06〜2025-12-30/Universe 7203,6758,8056,3626/
`DC0002_JQUANTS_REAL_V1`/実TOPIX/`lookback_days=5`・`holding_period_
days=10`/`parent_preregistration_id=PREREG0001`)と完全一致する
ことを直接確認した。Secret Scan(`api[_-]?key|bearer|authorization`
等)は4Fileいずれもゼロ件。

**B. Actual Run(Promptの数値と独立に再取得)**:

| Split | trade_count | signal_count | excess_return | benchmark_return |
|---|---|---|---|---|
| TRAIN | 139 | 951 | 0.0001435822588633272 | 0.0058431085163198814 |
| VALIDATION | 68 | 443 | 0.0021762375148616083 | 0.006866127907086497 |
| LOCKED TEST | 70 | 445 | 0.004588670657621604 | 0.010445853377711749 |

いずれもPrompt記載値とByte-for-byte一致(独立再確認、Promptを
Source of Truthとして扱っていない)。

**C. Locked Test Integrity**: `locked_test_audit_real.jsonl`は1行のみ
(`unlocked_at=2026-08-19T13:26:58Z`、Validation`created_at=13:26:09`
より後・Locked Test`created_at=13:27:47`より前、正しい順序)。
`experiment_registry.jsonl`の`BT_PHASE5_V1_1_H0001_R1_TEST`は1件のみ。
`FileBackedLockedTestGate`/`LockedTestGate.unlock()`・`ExperimentRegistry.
record()`はいずれも重複を構造的に拒否する実装であることをコード
(`lib/research/locked_test.py`/`lib/registry/experiment_registry.py`)
から確認済み — Unlock回数=1・Run回数=1は「たまたま1回だった」ではなく
「2回目は構造的に拒否される」ことの直接証拠。Unlock Reasonは
「Train and Validation completed with no parameter, universe,
benchmark, or metric changes」であり、Post-lock Retuningは無い。

**D. Final PIT Audit**: pit-auditorを実データPathへ実行、**CLEAN**。
NEXT_SESSION_OPEN執行・`AsOfAdjustedPriceHistory`/`assert_no_
lookahead`・Split境界Gate(`SplitBoundaryLeakageError`)・6758の
Corporate Action(Case B、`announced_at=None`、`build_provider_
derived_adjusted_bars`によるEx-date前のみ調整)・`survivorship_bias_
unresolved`の解釈(7203/6758/8056/3626全て`delisting_date=None`の
ため`_auto_detect_survivorship_bias()`が保守的にPARTIALを返す設計
通りの挙動、この4銘柄自体は期間中未上場廃止のためTrade自体への
実害は低いという評価付き)、いずれも実装と再取得したArtifactの両方
から確認。唯一のLimitationは、Raw J-Quants Payload(`01_data/raw/
jquants/`、Git管理外)がこのセッションから閲覧不能なため、個別
`AdjFactor`値そのものは検証できず、Code Pathの構造的正しさの確認に
留まる、という点(NO_OBSERVED_CASEとして記録)。

**E. Final Skeptic Review**: **PASS_WITH_CONCERNS**。Main Claudeが
実Artifactと照合し確認した主要Finding:

1. **[HIGH、確認済み]** `excess_return = average_return -
   benchmark_return`(`lib/backtest/engine.py`)であり、
   `transaction_cost_adjusted_return`を経由しない。Primary Metricは
   構造的にTransaction Cost非依存。
2. **[MEDIUM、確認済み]** 3 splitとも`transaction_cost_adjusted_
   return`が`average_return`とByte-for-byte一致(Cost前提0bpsのまま、
   Allowed Adjustmentを行使していない)。
3. **[MEDIUM、確認済み]** `sector_benchmark_return`/`sector_excess_
   return`は3 splitとも`null`。RESEARCH_RULES.mdのSector Benchmark
   要件は今回のExperimentでは満たされていない。
4. **[MEDIUM、確認済み]** `stock_by_stock_distribution`は銘柄別平均
   Returnのみを保持し、銘柄別Trade件数・集中度・PnL寄与度は現行
   Schemaで再現不能(構造的Persistence Gap)。
5. **[MEDIUM、確認済み]** `04_hypotheses/H0001_...md`がSynthetic
   Smoke Runの記述のみで、実データExperimentの完了を反映していな
   かった → このRoundで更新(下記H節)。
6. **[HIGH、要再確認としてFlag]** 燃え尽きた期間との二重重複
   (D0065/D0066)について、実際のConclusion Recordが「結合した1文
   で明示・Evidence Strength明示的Downgrade」というGuide §Hの要求
   通りの文言になっているかは、skeptic-reviewer自身は本文を見ていない
   ため確認できないとの指摘 → 本D0067・Conclusion Record(`12_reports/
   experiment/BT_PHASE5_V1_1_H0001_R1_2026-08-19_report.md`)で直接
   確認・反映済み(Negative Evidence節・Conclusion節参照)。
7. **[LOW]** Multiple Testing分母の明記が無かった → Conclusion Record
   へ追加(`ExperimentRegistry.summary()`実測値)。

いずれもFabrication・PIT違反・Locked Test Access迂回は検出されず、
全てDocumentation/Disclosure上のGapであり、Main Claudeが独立に
Repo Evidenceで再確認した上でConclusion Record・H0001.mdへ反映した
(コード変更は無し、Strategy改善目的の変更は一切行っていない)。

**F. Falsification Evaluation**: Locked Test `excess_return =
0.004589 > 0`。Falsification Condition(`<= 0`)は成立しない
→ **仮説はこのExperimentでは棄却されない**。ただし`not falsified`
は`proven`ではない(kickoff要件、Conclusion節で明示)。

**G. Final Conclusion**: **`PARTIALLY_SUPPORTED`**(SUPPORTED /
INCONCLUSIVE / CONTRADICTED / INSUFFICIENT_EVIDENCEのいずれでもない)。
3 split全てPositiveという事実を機械的にSUPPORTEDへ変換せず、
統計的有意性の欠如・Transaction Cost非考慮・燃え尽きた期間との
二重重複・Sector Benchmark未実施・Trade集中度不明・Universe
Resolution PARTIALという複数のNegative Evidenceを踏まえて判断した。
Pipeline Validation(Primary Question、実データ上でPreregistration
固定・Split分離・Locked Test隔離・PIT安全性を保ったままEnd-to-Endで
正常動作)はSUPPORTEDと明示的に分離して記録する。詳細は
`12_reports/experiment/BT_PHASE5_V1_1_H0001_R1_2026-08-19_report.md`
参照。BUY/SELL判断ではない。

**H. Documentation**: `04_hypotheses/H0001_2026-08-19_short_term_
reversal.md`の実行結果節を、Synthetic Smoke RunとReal-Data
Experimentを明示的に分離した形へ更新(実データ実行が完了済みである
ことを反映)。`12_reports/experiment/BT_PHASE5_V1_1_H0001_R1_2026-08
-19_report.md`を新規作成(Facts/Unknowns/Result/Negative Evidence/
Locked Test Integrity/Reviewer Findings/Conclusion/Synthetic vs
Real Comparison/Reproducibility)。

**I. Research Registry / History**: Synthetic H0001(`PREREG0001`)・
D0064の`PREREG0001_R1`放棄計画・D0065の再設計・D0066の事故経緯、
いずれも削除・改変していない(D0064〜D0066は本Roundで一切書き換え
ていない)。実Experiment(`PREREG0001_R1`・`BT_PHASE5_V1_1_H0001_R1_*`)
はRegistryへ追記済み。Registry上書きは発生していない
(`AppendOnlyViolationError`が構造的に保証)。

**J. Code Changes**: このRoundはコード変更なし(`lib/`・`scripts/`
とも無変更)。Strategy Performance改善目的の変更は行っていない。
CURRENT_DEFECTと呼べるPIT/Locked Test Integrity上の問題は発見され
なかった(Final pit-audit CLEAN)。

**K. Tests / Regression**: Code変更が無いためTargeted Testも追加して
いない。`ruff check`/`ruff format --check`/`mypy`(`core app.py
scripts Japanese_Equity_Lab/lib`)いずれもclean、`pytest`(Lab+
Screening Tool)986件全てpass。`git diff --stat -- core/ app.py
tests/`で変更が無いことを確認(Screening Tool不変)。

**L. Completion Gate判定**: 以下17項目全てをActual Repo Evidenceで
確認し、全て満たすことを確認した: (1)実J-Quants Run実行済み、
(2)PIT Universe使用、(3)実TOPIX Benchmark使用、(4)Preregistration
Integrity維持(D0066のID事故もImmutability非侵害、C節・D0066参照)、
(5)Train完了、(6)Validation完了、(7)Locked Test Unlock1回、
(8)Locked Test Run1回、(9)Post-lock Retuning無し、(10)PIT Audit
Pass(CLEAN)、(11)Skeptic Review完了(PASS_WITH_CONCERNS、Finding
全て文書化対応済み)、(12)Negative Evidence保持、(13)Final
Conclusion記録済み(PARTIALLY_SUPPORTED)、(14)Reproducibility
Metadata十分(`strategy_hash`/`dataset_contract_hash`/`code_commit`
記録済み、Raw Snapshot自体はGit管理外という既知の制約付き)、
(15)Secret不在、(16)Forbidden Capability不在(既存REALVAL-007構造
Testで保証継続)、(17)Regression Clean。

**Phase5 v1.1のPhase Statusを`COMPLETE`へ昇格する。** ただしこれは
「Pipelineが実データ上で正しく動作することが実証された」ことを
指し、「H0001が有効な投資戦略である」ことを意味しない
(`PARTIALLY_SUPPORTED`、G節参照)。H0002・Parameter Exploration・
Phase5 v2・Fundamentals/Positioning接続・D0057解決・Portfolio/
Decision Engineのいずれもこのラウンドでは着手しない。

## D0068 — Post-Phase5: Codex Audit Adoption & Safe Cleanup(SessionSchedule削除)

外部のCodexによるIndependent Engineering Audit(Main Repositoryを
Read-onlyで走査、`git archive HEAD`の隔離コピー上でCall Graph調査・
削除実験・Test実行まで実施済み)をEvidence Inputとして受け取った。
このRoundの方針: Codexの報告は鵜呑みにしないが、Repository全体を
ゼロから再調査もしない — 提示されたExact Path/Symbol/Caller Search
/Import Search/Test結果をSpot-checkし、矛盾が無ければそのまま採用
判断へ進む(Heavy Investigation=Codex、Spot Verification+Architecture
Judgment=Main Claude、という役割分担)。

**採用した変更**: `lib/market_calendar.py`の`SessionSchedule`
(dataclass)・`session_schedule()`(factory関数)を削除した。

Spot-check(Codexの主張を独立に再確認、範囲を広げずに実施):
Repository全体をExact Match検索した結果、両Symbolの出現は定義箇所
(`market_calendar.py`)とDECISIONS.md本文中の1箇所(過去の設計経緯の
説明文、コードではない)のみで、他の19ファイル(`lib.market_calendar`
をImportする全ファイル、`test_market_calendar.py`含む)のいずれも
この2 Symbolを一切参照していないことを確認した。動的Dispatch
(`getattr`/`importlib`/`globals()[...]`等によるMarket Calendar経由の
参照)・`__all__`によるRe-export・Star Importのいずれも無い。
実際に使われているのは同モジュール内の独立した`session_open_at()`/
`session_close_at()`(Phase5 v1.1 Real-Data Scriptが直接Import)で
あり、これらは削除対象に含まれず無変更。Codexの「Isolated Copyで
削除後もBaselineと同じPass数・Failure数」という主張は、このSession
自身でも削除後に`13_tests/test_market_calendar.py`(10件)・Phase5
関連Test(68件)・全Regression(986件、Claude標準環境)を実行し直接
再確認した(986/986 pass、新規Failure無し)。

**採用しなかった/据え置いたFinding**:

- `core/cache.py`の`Cache.get_forecast`/`Cache.set_forecast`:
  CodexはHigh ConfidenceでDELETE_CANDIDATEとしたが、`core/`/`app.py`/
  root `tests/`はScreening Tool Protected Pathsであり、Complexity
  Cleanupを理由にPolicyを解除しない。削除しない。Backlogへ
  「Externally Unused Candidate(Codex確認済み、Protected Path
  のため未着手)」として記録するに留める。
- Catalog Invariant Testsのparameterization・Fixture Helperの統合:
  CodexはSAFE_NOWとしたが、Test Case Identity/Failure Mode/Semantic
  Coverageの完全維持をこのRound内で確認する時間的余裕が無く、少しでも
  疑義があれば見送るという方針(§5)に従いこのRoundでは着手しない。
  将来の専用Roundの候補として残す。
- Phase5 Two-CLI Orchestration統合・`AppendOnlyJsonlStore`共通化・
  Generic As-of Resolver・`BacktestEngine.run`/`compute_metrics`/
  `jquants_lab_pipeline.run_pipeline`のRefactor・Evidence Path
  統合・D0057解決・Phase4 Capability削除・Root Screening App
  再構成: CodexもREFACTOR_AFTER_MORE_VALIDATIONまたはFuture
  Capability扱いであり、このRoundでは一切着手しない(Large Refactor
  禁止)。

**Research-Safety Impact**: `PointInTimeRecord`/PIT Universe
Semantics/`AsOfAdjustedPriceHistory`/Corporate Action PIT Semantics/
Preregistration Immutability/Locked Test隔離/Experiment・Research
Registry Semantics/Provenance/Reproducibility Hash/Append-only
History/Negative Evidence/UNKNOWN・Fail-closed/Principle・Semantic・
Adversarial Testsのいずれも変更していない(削除した2 Symbolは
これらのいずれからも参照されていなかったことをSpot-checkで確認済み)。

**Regression**: `ruff check`/`ruff format --check`/`mypy`
(`core app.py scripts Japanese_Equity_Lab/lib`)いずれもclean、
`pytest`(Lab+Screening Tool)986件全てpass(Claude標準環境、
Codexの報告したWindows Baseline[978 pass/8 environment-caused
failure]とは異なるが、新規Failureが無いことのみを確認基準とした
— Codex Windows Baselineをこの環境のTruthとして採用し直すことは
しない、§9)。`git diff --stat -- core/ app.py tests/`で変更が
無いことを確認(Screening Tool不変)。

Phase5 v2・H0002・Large Refactor・D0057解決・Phase4 Capability削除・
Portfolio/Decision Engineのいずれもこのラウンドでは着手しない。

## D0069 — Post-Phase5 Hardening A: Experiment Observability & Reproducibility

Phase5 v1.1 COMPLETE後、D0067(Final Audit)のskeptic-reviewerが実際に
指摘した2件のInfrastructure Gap(新規仮説の探索ではない)のみを対象に、
最小限のHardeningを行った。H0001 Locked Testの再実行・再Unlock・
Parameter/Universe/Benchmark/Metricの変更は一切行っていない
(このRoundはCode変更のみで、Registryへの新規Experiment記録は無い)。

**Gap 1 — Ticker-level Observability**: `BacktestMetrics`
(`lib/backtest/engine.py`)は銘柄別平均リターン(`stock_by_stock_
distribution`)のみを保持し、銘柄別trade数・trade数シェアを事後検証
できなかった(D0067「Trade/Ticker集中度は不可逆的に未回収」指摘に
対応)。`compute_metrics()`が既に内部で構築している`stock_perf: dict[str,
list[float]]`(銘柄別リターンのlist)から、`len(rs)`(trade数)と
`len(rs)/executed_count`(全trade数に占める比率)を追加集計するだけで
実装できたため、新しいデータ収集経路は不要だった。追加した2 Field
(`stock_by_stock_trade_count: dict[str, int]` / `stock_by_stock_trade_
share: dict[str, float]`)はいずれも既存の3 Field(`year_by_year_
performance`等)と同じ`field(default_factory=dict)`パターンを踏襲し、
`BacktestMetrics(**d)`(`lib/registry/experiment_registry.py`の
`_metrics_from_dict`)がキー欠如時に既定値`{}`へ自動fallbackするため、
過去のExperiment RecordのMigrationは不要(後方互換、追記専用Registry
は無変更)。過去のH0001-R1記録(既に固定済み)はこのRoundで一切
書き換えていない。

**Gap 2 — Reproducibility**: 既存の`ReproducibilityFingerprint`
(`lib/schemas/experiment.py`)は`code_commit`+`git_dirty`のみを持ち、
`git_dirty=True`の場合に実際どこがcommit内容と異なるのかを再現できな
かった(H0001-R1の実記録で`code_commit=8011cb6...`・`git_dirty=true`
だったことがD0067で確認済み)。ユーザーからの明示的な制約により、
「`git_dirty==true`なら実行禁止」という設計にはしていない —
Experiment Registry・Reportの生成自体がこのRun自身のworking treeを
変化させるため(`06_backtests/*.jsonl`・`12_reports/`等への書き込み)、
Run開始前にcleanでもRun終了時には必然的にdirtyになりうる。この
汚染を避けるため、gitのcommit/diff状態を一切見ず、呼び出し側が
明示的に指定したSourceパス(`lib/`ディレクトリと実行中のScript自身)
配下の`*.py`ファイル内容だけをhash化する`source_code_state_hash()`
(`lib/reproducibility.py`)を新設した。対象パスに生成物ディレクトリ
(`06_backtests/`・`12_reports/`等)や`.env`を含めない限り、これらは
構造的にhash入力へ混入しない(`*.py`拡張子のみを対象にする点も
Secrets誤混入への追加防御)。gitに一切依存しないため、git repository
外や過去のcommitに関わらず動作する。`ReproducibilityFingerprint`へ
`source_code_state_hash: str | None = None`を追加Field(既定None)で
追加し、`scripts/phase5_v1_1_h0001_real_data.py`・`scripts/phase5_v1_
short_term_reversal.py`・`scripts/jquants_lab_pipeline.py`の3 Script
(全てのReproducibilityFingerprint構築箇所)へ配線した。H0001-R1の
Train/Validation/Locked Testは既にRegistry上に確定記録済みで
`ExperimentRegistry.record()`はexperiment_id重複をAppendOnlyViolation
Errorにするため、`phase5_v1_1_h0001_real_data.py`のこの変更が過去の
H0001-R1記録を書き換えることは構造的に不可能であり、また再実行も
していない。

**後方互換**: 追加した3 Field(`stock_by_stock_trade_count`/
`stock_by_stock_trade_share`/`source_code_state_hash`)はいずれも
Optional/既定値付きで、既存のJSON Lines Registry(追記専用)は無変更。
過去のRecordのMigrationは行っていない。`13_tests/test_experiment_
registry.py`に、新Fieldのキー自体が無い旧形式Recordが引き続き
読み込めることを直接確認する回帰Testを追加した(`price_adjustment`の
既存後方互換Testと同じパターン)。

**Research-Safety Impact**: PIT Semantics/`PointInTimeRecord`/PIT
Universe/Corporate Action Timing/Preregistration Semantics/Locked
Test Semantics/H0001のParameter・Conclusion/既存の実データ結果値の
いずれも変更していない。H0001 Locked Testは再実行していない(この
Roundで実行したのは新規追加した回帰Test[Synthetic/Fixture入力の
みを使用]のみ)。

**Tests**: `13_tests/test_backtest_engine.py`(Gap1の3 Test:
Trade数/Shareの直接確認・trade0件時のZeroDivision非発生・単一銘柄
集中Caseの直接確認)、`13_tests/test_reproducibility.py`(Gap2の
6 Test: 決定性・内容変化での差分・非.pyファイル除外・出力Directory
非混入・空Source時のNone・単一ファイルSource対応)、
`13_tests/test_experiment_registry.py`(新Field往復保持2件+旧形式
Record後方互換2件)を追加。

**Regression**: `ruff check`/`ruff format --check`/`mypy`
(`core app.py scripts Japanese_Equity_Lab/lib`)いずれもclean、
`pytest`(Lab+Screening Tool)997件全てpass(既存986件+新規11件、
新規Failure無し)。`git diff --stat -- core/ app.py tests/`で
変更が無いことを確認(Screening Tool Protected Paths不変)。

H0002・Strategy最適化・Parameter探索・Phase5 v2・Transaction Cost
較正・PIT Universe再設計・D0057解決・Portfolio/Decision Engine・
Complexity Refactorのいずれもこのラウンドでは着手しない。

## D0070 — Post-Phase5 Hardening B: Codex Transaction Cost Audit Finding Resolution

Codexによる独立Transaction Cost Audit(判定PASS_WITH_CONCERNS)のFindingのうち、
ChatGPT reviewでACCEPT済みの4件(Gross/Net Semantic・excess_return母集団
mismatch・Effective Cost Provenance・Non-finite Cost)のみを最小修正した。
「compute_metrics()を外部callerが誤用してnet値を渡す可能性」はActual
Production Callerで再現しないためNOT CURRENT DEFECTとしてOut of Scopeとし、
新しいTransaction Cost Frameworkは作らない(ユーザー指示)。

**Audited HEADについての実測結果(§9 Output A、重要な食い違い)**: ユーザーから
提示されたAudited HEAD(`e8eb683791482d12000e712e915fd9613c2903be`)は、
`git log --all`(fetch後)でこのRepository(ローカル・origin両方)のどのBranch
にも存在しないことを確認した。またFinding2が「既に存在する」と述べた
`gross_excess_return`/`net_excess_return`のPairwise実装、Finding3が述べた
`SplitRunResult.effective_config_hash`、Finding3が述べた`ExecutionAssumptions`
は、実際のRepository全文検索(grep)でいずれも0件で、着手前の時点では
存在しなかった。これはCodexが監査した対象がこのSession手元のRepository
State(直前のRound、D0069時点のHEAD `84e4fd6`)と完全には一致していない
可能性を示す(ローカル/Remote差異は本Session過去のD0066でも実例あり)。
ユーザーからの「鵜呑みにせず、しかしゼロから全部を再調査もしない」という
指示に従い、Finding自体が指す**問題(Defect)の実在**は独立に`lib/backtest/
engine.py`/`lib/research/runner.py`の実コードを読んで直接確認した上で
(全4件とも実際に確認できた、下記参照)、「解決策が既に存在する」という
Findingの前提部分だけを外し、Main Claude自身がFinding記載の設計原則に
沿って新規実装した。

**Finding1確認(Gross/Net Semantic Clarity)**: `lib/backtest/engine.py`の
`BacktestEngine.run()`は`gross_return = exit_bar.open / entry_bar.open - 1`
を計算し、そのまま`TradeResult(..., net_pretax_return=gross_return)`へ
代入していた(取引コスト控除前の値がnet-suffixedなFieldに入っていた)。
`TradeResult`クラスDocstring自体は元から正しく「取引コスト控除前・税引前の
gross return」と説明していたため、意味論自体に矛盾は無かったが、Field名
そのものは誤解を招く。Field名は互換のため変更せず、`gross_pretax_return`
という読み取り専用Property Aliasを追加した。

**Finding2確認・修正(excess_return Population Mismatch)**: `BacktestEngine.
run()`は、各tradeについてBenchmarkのEntry/Exit両方のBarが揃っている場合の
みそのtradeのBenchmark Returnを`matched_benchmark_returns`へ追加していた
一方、`average_return`(→`excess_return`の一方の項)は全executed trade
(Benchmark欠損の有無を問わない)から計算していた。すなわち`excess_return
= average_return(全trade) - benchmark_return(matched部分集合のみ)`という
異なる母集団同士の差分になっていた(Benchmark Barが1件でも欠損すれば
発生する実際のDefect)。修正: `compute_metrics()`に新しいOptional引数
`benchmark_returns_by_trade`(tradesと同じ長さ・同じ順序、対応が取れない
tradeは`None`)を追加し、`BacktestEngine.run()`はtrade単位で位置揃えした
Benchmark Returnの列を渡すよう変更した。渡された場合、`gross_excess_return`
/`net_excess_return`/`excess_return`(`excess_return`は`gross_excess_return`
と同値、Option A)はいずれも「両方観測できたtradeのみ」の同一母集団で
計算する。対応が取れるtradeが1件も無い場合はNone(異なる母集団のまま
残さない)。`benchmark_returns_by_trade`を渡さない直接呼び出し(Event
Study等の既存呼び出し元)は、trade単位の対応情報が無いため従来通りscalar
同士の単純差分にfallbackする(既存呼び出し元・既存Testとの後方互換を
保つため)。`BacktestMetrics`へ`gross_excess_return`/`net_excess_return`
(いずれも`float | None = None`)を追加。過去に記録済みのH0001-R1 Experiment
Recordは追記専用Registryのため一切書き換えていない(この修正は将来の
Experiment記録にのみ影響する)。

**Finding3確認・修正(Effective Cost Provenance)**: `scripts/phase5_v1_1_
h0001_real_data.py`・`scripts/phase5_v1_short_term_reversal.py`はいずれも
`run_split()`へ`transaction_cost`引数を渡していなかった(既定の`Transaction
CostConfig()`=0bpsがそのまま実行された)。両Scriptとも独自に`config_hash =
hash_json_safe({"split": ..., "preregistration_id": ...})`を組み立てて
おり、実際に有効だったTransaction Cost設定を全く反映しないHashだった。
`SplitRunResult`(`lib/research/runner.py`)へ`effective_config_hash`
(`run_split()`が実際に`BacktestEngine.run()`へ渡した`BacktestRunConfig`
全体、Transaction Cost含む、から`hash_json_safe(asdict(config))`で計算)と
`effective_transaction_cost_bps`(同Configの`round_trip_bps()`)を追加し、
Single Source of Truthとした。両Scriptの`config_hash`計算をこの
`result.effective_config_hash`の再利用へ置き換え(重複Hashロジックを
作らない)、`effective_transaction_cost_bps`は既存の`notes`文字列パターン
(D0067 Pre-run PIT Audit対応で確立済みのUniverse Resolution記録と同じ
慣習)へ追記して人間可読な形でも残るようにした。`ExecutionAssumptions`と
いう専用型は新設していない(Frameworkを作らないというユーザー指示)。
H0001-R1は既にRegistryへ確定記録済み(Append-only、experiment_id重複は
`AppendOnlyViolationError`)のため、この変更が過去記録を書き換えることは
構造的に不可能であり、また再実行もしていない。

**Finding4確認・修正(Non-finite Cost)**: `TransactionCostConfig.
__post_init__`は`commission_bps < 0 or slippage_bps < 0`のみを検査して
おり、`NaN < 0`がPythonでは`False`になるためNaNを素通りさせていた
(`+inf`/`-inf`は`< 0`判定自体は正しく動くが、Cost計算を無意味な値に
する点で同様に問題)。`math.isfinite()`によるNaN/±inf拒否を`>=0`
チェックの前に追加した。

**後方互換**: `BacktestMetrics.gross_excess_return`/`net_excess_return`は
`float | None = None`のOptional追加Fieldで、旧Experiment Recordはこの
キーを持たなくても`BacktestMetrics(**d)`のデフォルト適用で読み込める。
`ReproducibilityFingerprint`自体は変更していない(`config_hash`という
既存Fieldの計算式のみが将来のRunから変わる)。`SplitRunResult`は
Experiment Registryへ直接Serializeされない中間結果のため、後方互換
Migrationの対象外(唯一の構築箇所である`run_split()`のみを更新)。

**Research-Safety Impact**: PIT Semantics/`PointInTimeRecord`/PIT Universe/
Corporate Action Timing/Preregistration Semantics/Locked Test Semantics/
H0001のParameter・Conclusion/既存の実データ結果値のいずれも変更していない。
H0001 Locked Testは再実行していない(Synthetic/Fixture入力のみを使う
既存Test Harness `test_phase5_v1_1_real_data_script.py`の`_FakeAdapter`
経由でのみ`_run_and_record()`を呼び出した)。

**Tests**: `13_tests/test_backtest_engine.py`にFinding1(2件)・Finding2
(4件)・Finding4(4件)、`13_tests/test_phase5_v1_1_real_data_script.py`に
Finding3(既存の`_FakeAdapter`End-to-End Harnessを再利用した1件、
config_hashがlegacy式と一致しないこと・`effective_transaction_cost_bps`
がnotesに残ることを確認)を追加。

**Regression**: `ruff check`/`ruff format --check`/`mypy`(`core app.py
scripts Japanese_Equity_Lab/lib`)いずれもclean、`pytest`(Lab+Screening
Tool)1009件全てpass(既存997件+新規12件、新規Failure無し)。
`git diff --stat -- core/ app.py tests/`で変更が無いことを確認
(Screening Tool Protected Paths不変)。

H0002・Strategy最適化・Parameter探索・Phase5 v2・実Broker Cost較正・
Liquidity/Market Impact・PIT Universe再設計・D0057解決・Research/
Discovery/Decision/Portfolio Engine・Complexity Refactorのいずれも
このラウンドでは着手しない。

## D0071 — Japanese Equity Lab: Token-Efficient AI Development Policy

Production機能追加ではなく、AI開発Process(Claude Code / Codex /
Sub-agentのToken消費)に関する運用Policy Decisionである。**Quality /
Research Safety > Token Saving**を最上位原則とし、「AIに読む量を
我慢させる」のではなく「不要なContextを読ませない」ことをToken削減の
目的とする(More Context/Agent/Token = Better Quality/Researchでは
ないことも明記)。

**Repo Reality First(実施済み)**: `git rev-parse HEAD`
(`27db177...`)・`git status --short`(clean)・`git branch --show-current`
(`claude/investment-strategy-pipeline-jyfby5`)を確認した上で、関係する
既存文書のみを選択的に読んだ(`CLAUDE.md`両階層・`CLAUDE_CODE_RESEARCH_
WORKFLOW.md`・`AUDIT_MANIFEST.md`該当Section・DECISIONS.md該当Section
[4A.5.1系・D0052]、全文探索はしていない)。

**既存Policyとの重複回避(§1要件通り)**: 調査の結果、以下が既に存在する
ことを確認したため、新規文書は作らず既存文書へ統合した:
- Context層分類(`ALWAYS`/`ON_DEMAND`/`TASK_ONLY`/`EVIDENCE_ONLY`、
  `CLAUDE_CODE_RESEARCH_WORKFLOW.md`「Context Architecture」、4A.5.1-3)
- Reviewer/Author分離・3 Subagentの役割(同File冒頭)
- Codex Task粒度・Safety-Critical Boundary・Repo Access Gateの前提
  (`AUDIT_MANIFEST.md` §E/G/H、Post-Phase5 Complexity Auditで既に導入
  済み)
- Research Safety原則本体(`Japanese_Equity_Lab/CLAUDE.md`「安全原則・
  禁止事項」「Claude Code Guardrails」・`RESEARCH_RULES.md`)

これらは重複記載せず、`CLAUDE_CODE_RESEARCH_WORKFLOW.md`の新設Section
(「Token-Efficient AI Development Policy」)から相互参照するのみとした。
新規に明文化した内容(既存慣行の追認であり新規Toolingではない):

1. Task Prompt Policy(Thin Task Router、巨大Master Promptの複製禁止)
2. Primary Scope Policy(PRIMARY_SCOPE明示、拡大時は理由記録、Safety
   目的のScope拡大は常に許可)
3. **Codex Report ≠ Source of Truth**(D0068・D0070で実際に運用した
   Spot-check慣行の明文化。特にD0070ではAudited HEADがこのRepositoryの
   どのBranchにも存在せず、Finding本文の「既に実装済み」という前提の
   一部が誤りだった実例を明記し、この原則の根拠として引用した)
4. 1 Codex Task = 1つの明確な調査質問、Codex Evidence Rule(HEAD/Path/
   Symbol/Caller/Test/Search Evidence要求、無条件に真実扱いしない)
5. Agent Policy(Task Independence > Agent数、既定0 Agent、出力budget
   [STATUS/CONFIRMED FINDINGS/EXACT PATHS・SYMBOLS/RISKS/
   RECOMMENDATION]、既存3 Subagentの運用方針自体は変更なし)
6. Task Complexity分類(SMALL/MEDIUM/LARGE/SAFETY_CRITICAL)とVerification
   厚みの対応表、Investigation Stop Rule
7. File Re-read Policy・Verification Staging(targeted→relevant→full
   regression)・Diff/Log段階読み(`git diff --stat`→変更File→Hunk)・
   Stage Handoff Summary(ただしEvidenceの代替にはしない)
8. Documentation Policy(このSection自体を実践例として明記)
9. 「Token節約が上書きしないもの」— PIT/availability/provenance/
   falsification/contradictory evidence/UNKNOWN/Locked Test/
   preregistration整合性/append-only/backward compatibility/final
   regressionのいずれもToken理由で省略しないことを明記
10. Desired Operating Flow(既存2Workflow図を置き換えない追加の俯瞰図)

**変更していないもの**: `Japanese_Equity_Lab/CLAUDE.md`(ALWAYS層は
増やさないという既存原則4A.5.1-3 §3を維持)・`AUDIT_MANIFEST.md`
(Scope変更なしのため無編集)・`.claude/skills/`・`.claude/agents/`・
コード・Test・Registry・Preregistrationのいずれも無変更。Regression
実行は本Round不要と判断した(Doc-only変更、`.py`Fileを1つも変更して
いないため`post_edit_quality_gate.sh`のruff/mypy/pytestは実質的に
no-opで完走することのみ確認、`git diff --stat -- core/ app.py tests/`
も空を確認)。

Production機能追加・H0002・Phase5 v2・新Tooling/Hook/Agent種別の追加
にはこのRoundでは着手しない。

## D0072 — Stage 3 v1: Research Artifact(1企業 + as_of、PIT-safe Evidence合成)

Research Engineの最小Vertical Sliceを実装した。**Research != Decision**
(BUY/SELL/target price/position sizingに相当するFieldは`ResearchArtifact`
のどこにも存在しない、構造的禁止、Phase5 VAL-026と同じPattern)。

**新規Module**: `lib/evidence/research_artifact.py`(`ResearchArtifact`/
`NarrativeCase`/`DataGap`/`ConfidenceLevel`/`DataGapStatus`/
`ResearchConclusion`/`build_research_artifact()`/`price_derived_record_
to_evidence()`)、`lib/registry/research_artifact_registry.py`
(`ResearchArtifactRegistry`、既存`ExperimentRegistry`と同じAppend-only
JSON Linesパターン)。新しいEvidence Frameworkは作らず、既存の
`EvidenceRecord`/`EvidencePacket`/`build_evidence_packet()`/
`ResearchQuestion`/`filter_usable_at()`/`RecordMeta`/Append-only Registry
慣行をそのまま再利用した。

**要件v1充足**: versioned Artifact(`artifact_version`/
`supersedes_artifact_id`、`Hypothesis.revise()`と同じLineage)・Evidence
ID lineage(`included_evidence_ids`)・Bull/Base/Bear(Evidence参照無しの
主張を`__post_init__`で拒否、捏造防止)・SUPPORTS/CONTRADICTS/
ALTERNATIVE_EXPLANATION/NEUTRAL/UNKNOWN(`build_evidence_packet()`を
再利用)・Data/Evidence/Research Confidence 3軸分離・MISSING/UNAVAILABLE/
UNVERIFIED/UNKNOWN(`DataGap`、Bear Caseとは別Field、missing source !=
negative evidence)・Research Conclusion・INSUFFICIENT_EVIDENCE
Abstention(Evidence 0件時に他Conclusionを構造的に禁止)・Append-only
永続化。

**D0057との関係(場当たり的に回避しない)**: このModuleはEvidence Pathの
実際の最初のConsumerである。D0057(ARCHITECTURE_GAP)が確認した
「Positioning Evidence Path(`positioning_record_to_evidence()`、
`retrieved_at`基準)がas_of Path(`resolve_available_at()`、Session
Close基準)より早く「利用可能」と誤判定しうる」問題に対し、
`lib/positioning/evidence.py`/`lib/positioning/derived/price_derived.py`
のいずれも変更せず(D0057自体の解決はこのRoundのScope外)、新規
`price_derived_record_to_evidence()`がas_of Pathの既存の安全な規約
(`resolve_available_at()`)を採用することで、この新規Consumerだけを
安全側にした。

### pit-auditor Review(実施・全4件を独立に再確認の上で対応)

Codex/外部Reviewではなく、このLabの`pit-auditor`Subagent(Read-only)へ
実装完了後にReviewを依頼した(`PIT AUDIT: 4 FINDINGS(highest severity:
HIGH)`)。ユーザー指示・Lab既存方針(Reviewer Findingは無条件に真実
扱いせずMain Claudeが実Codeで再検証する)に従い、全FindingをMain Claude
自身が実際に該当Fileを読み直して再確認した上で対応した。

1. **[HIGH、CONFIRMED、修正済み]** `capability=DataCapability.
   POSITIONING`というTagだけでは、安全な`price_derived_record_to_
   evidence()`(このModule)と、既存の`positioning_record_to_evidence()`
   (D0057でLeak Risk確認済み)のどちらで構築されたEvidenceかを区別
   できない — 両者とも同じ`DataCapability.POSITIONING`をTagし、
   `EvidenceRecord`/`SourceMetadata`のいずれにも構築元を示すFieldが
   無いため。実際に`lib/positioning/evidence.py`を読み直し、同じ
   Price-derived `PositioningRecord`形状が両Converterへ渡せることを
   独立に確認した(CONFIRMED)。**修正**: `build_research_artifact()`
   へ`_uses_session_close_availability()`検証を追加した。新しいField
   追加はせず(Common Core Schema変更はD0057自身が見送った判断であり
   踏襲)、`price_derived_record_to_evidence()`の出力が持つ観測可能な
   性質(`available_at`が`session_close_at(value_date)`と厳密に一致
   する)を直接確認し、一致しないPOSITIONING Evidenceをfail closedで
   拒否する。回帰Test
   (`test_build_research_artifact_rejects_positioning_evidence_from_
   unsafe_converter`)で、既存`positioning_record_to_evidence()`経由の
   Evidenceが実際に拒否されることを直接確認した。
2. **[MEDIUM、CONFIRMED、既知の限界として文書化]** PIT安全性の検証は
   `build_research_artifact()`にのみ存在し、`ResearchArtifact`を直接
   構築(`build_research_artifact()`を経由しない)した場合や
   `ResearchArtifactRegistry.record()`単体では再検証されない。実際に
   `ResearchArtifact.__post_init__`/`ResearchArtifactRegistry.record()`
   を読み直し、いずれもTimestamp検証を持たないことを確認した
   (CONFIRMED)。**対応**: 既存の`Hypothesis`/`SplitRunResult`等でも
   Builder関数を経由しない直接構築自体は禁止していないという既存慣行
   に合わせ、`ResearchArtifact`のDocstringへ「本番用途は必ず
   `build_research_artifact()`を経由すること」を明記するに留めた
   (`ResearchArtifactRegistry`が`evidence_pool`を受け取って再検証する
   設計への拡張は、このRoundの「最小Vertical Slice」の範囲を超える
   ためBacklog、Stage 3 v1では実施しない)。
3. **[LOW、CONFIRMED、修正済み]** `price_derived_record_to_evidence()`
   が計算する`AvailabilityBasis.INFERRED`は`EvidenceRecord`に保持され
   ない(`SourceMetadata`にBasis相当のFieldが無いため、既存の全
   Evidence Converterに共通する制約)。既存`positioning_record_to_
   evidence()`のDocstringにはこの制約への注意書きがあるが、新規関数の
   Docstringに同等の注意書きが無かった(CONFIRMED)。**修正**:
   Docstringへ同等の注意書きを追加した。
4. **[LOW、CONFIRMED、修正済み]** `evidence_pool`内で`evidence_id`が
   重複する場合(呼び出し側のBug)、Future Leakage判定・Evidence捏造
   判定のSet演算が意図しない挙動になりうる。呼び出し側のBugが前提の
   低優先度指摘だが、対応コストが低いため採用した。**修正**:
   `build_research_artifact()`冒頭で`evidence_id`の重複を検知し
   `ValueError`にする。

### Tests

`13_tests/test_research_artifact.py`(24件、Research != Decision・
Evidence捏造防止・Future Leakage防止・Allowed Default Data fail
closed・Confidence 3軸分離・INSUFFICIENT_EVIDENCE Abstention・missing
source != negative evidence・CONTRADICTS/ALTERNATIVE_EXPLANATIONの
生存確認・Versioned Lineage・D0057安全化・pit-auditor Finding回帰2件・
Acceptance End-to-End)、`13_tests/test_research_artifact_registry.py`
(5件、Append-only・重複拒否・delete/update無し・`latest_for()`・
旧Record後方互換読み込み)。

### Regression

`ruff check`/`ruff format --check`/`mypy`(`core app.py scripts
Japanese_Equity_Lab/lib`)いずれもclean、`pytest`(Lab+Screening Tool)
1032件全てpass(既存1009件+新規23件、pit-auditor Finding対応で回帰Test
2件追加、新規Failure無し)。`git diff --stat -- core/ app.py tests/`で
変更が無いことを確認(Screening Tool Protected Paths不変)。

### このRoundで着手していないもの

Discovery Engine・Expectations Engine・Decision Engine・Portfolio
Engine・新規Data Provider・H0002・Phase5 v2・D0057自体の解決(2経路の
どちらを正とするかを決める設計変更)・Agent階層のいずれにも着手して
いない。Macro/News/Consensus(EXPECTATIONS)/non-price Positioning/
Availability未確認のhistorical disclosureは既定で使用しない
(`DEFAULT_ALLOWED_CAPABILITIES`によりfail closed)。

## D0073 — Stage 3.1: Real-Data Research Acceptance(実データ0件、BLOCKED)

Stage 3 v1(`ResearchArtifact`、D0072)を「新しいEngineを作らず、既存
Repoで確認できる実データ1件」でDogfoodする試みを実施した。**結論:
このSessionから到達可能な範囲に、Fundamentals/Disclosures/Positioning
いずれについても実データ(非Fixture)が1件も存在しない。** ユーザーの
明示指示「Research内容を埋めるためにEvidenceを捏造しない。使える
Evidenceが少なければ、その不足自体を結果として残す」に従い、実データを
Fixtureで代替する・Evidenceを捏造する・SUPPORTED/INCONCLUSIVEを無理に
出すのいずれも行わず、この不足そのものをこのEntryとして記録する。

**確認した事実(すべてこのRound内で直接確認、推測なし)**:

1. `Japanese_Equity_Lab/01_data/`配下(`fundamentals/`・`point_in_time/`・
   `sectors/`・`prices/`・`corporate_events/`・`processed/`・`market/`)は
   いずれも`.gitkeep`のみでデータファイルが0件。
2. `01_data/raw/`には`fixture/`のみが存在し、中身はPhase5 Backtest
   Smoke Test用の合成Data(`equity_bars`/`benchmark`/`trading_calendar`/
   `daily_quotes`、`01_data/README.md`が「`fixture/`配下(合成データ)」
   と明記)。Fundamentals/Disclosures/Positioning Domainのデータは
   1件も含まれず、仮に含まれていたとしても合成データである以上使用
   できない。
3. `01_data/raw/jquants/`(実データの置き場、`.gitignore`対象)は
   このSessionのファイルシステム上に**存在しない**(過去に一度も
   Fetchされていない、または本Container起動時に持ち越されていない)。
4. `JQUANTS_API_KEY`は未設定、`.env`ファイルもRepository Root配下に
   存在しない。
5. このSessionから`https://api.jquants.com/`への通信はProxy Level で
   Block されている(`curl`が`CONNECT tunnel failed, response 403`)。
   長期的に確認済みのEGRESS_BLOCKED制約(Phase5 v1.1以降繰り返し確認)
   がこのRoundでも変わっていないことを再確認した。

**実施しなかったこと(禁止事項の遵守)**: 新規Provider実装・新規Fetch
Engine構築・UNKNOWN Availabilityの上書き・Fixtureを実データと称して
使用・Evidence 0件のままSUPPORTED/PARTIALLY_SUPPORTEDを捻出、のいずれも
行っていない。`build_research_artifact()`・
`ResearchArtifactRegistry`・Evidence Converter群(`disclosure_metric_
to_evidence()`/`disclosure_document_to_evidence()`/`price_derived_
record_to_evidence()`)はいずれも無変更(実行を妨げるコード上の欠陥は
見つかっていないため、「実行阻害要因が見つかった場合のみ本番Code変更」
の条件に該当しない)。

**このRoundでの結論**: Stage 3 v1自体の実装(D0072)に欠陥があるという
証拠はない — 阻害要因はCodeではなくDataの不在である。次にStage 3.1を
再試行する場合、ユーザー自身のローカルPC上で(`local-validation`
Skillに従い)既存の`JQuantsAdapter`/`fetch_jquants_local_snapshot.py`を
使って最低1銘柄分のFundamentals(および可能であればDisclosures/Price)
Raw SnapshotをFetchし、`01_data/raw/jquants/`(または同等のLocal
Snapshot)として保存した上で、それを本Sessionへ持ち込む(または
ユーザー環境で直接本Round相当の処理を実行する)必要がある。このLabの
既存の禁止事項(新規Provider・H0002・D0057解決)はいずれも今回の
結論に影響しない — 単に「実データそのものがこのSession内に存在
しない」という、Provider/Architecture以前の問題である。

**Code変更・Test追加**: 無し(コード上の実行阻害要因が見つからなかった
ため、`13_tests/`への新規Test追加もこのRoundでは不要と判断した — Test
すべき新しいCode Pathが無い)。`git diff --stat -- core/ app.py tests/`
で変更が無いことを確認(Screening Tool Protected Paths不変)。Regression
は本Entry・DECISIONS.md追記のみのDoc-only変更のため、Lab全体Regression
の再実行は不要と判断した(D0071 Round同様、Doc-onlyはCode Regression
Scope外)。

## D0074 — Stage 3.1: Real-Data Research Acceptance再試行(ユーザーのローカルPC環境、実行成功)

D0073がBLOCKEDと判定した根拠(実データ0件・Egress遮断)は、D0073自身が
明記した通りその時点のセッション固有の状態だった。今回、ユーザーの
ローカルPC上の別セッションで再確認したところ、以下の事実が確認された
(いずれも直接確認、推測なし):

1. **Egress**: `api.jquants.com`への直接TLS接続を確認(`curl -v`、
   実際のAWS API Gateway応答`x-amzn-RequestId`/`{"message": "The api
   key is required."}`)。Proxy Blockではなく到達可能。
2. **JQUANTS_API_KEY**: 環境変数はSETされていたが、値が実際のAPIキー
   ではなくクリップボード貼り付け用PowerShellコマンド文そのものだった
   (設定ミス、ユーザー環境固有の問題でありCode欠陥ではない)。今回は
   このKeyを使った新規Fetchは行っていない。
3. **Local Raw Snapshot**: `Japanese_Equity_Lab/01_data/raw/
   local_snapshot_input/`(`.gitignore`対象)に、2026-08-16に取得済みの
   実J-Quants Local Snapshot(Financial Summary + Daily Bars、7203/6758/
   8056/3626の4銘柄)が既に存在していた。D0073の「実データ0件」は
   このRoundのセッションには当てはまらない。

### 実施内容(`scripts/stage3_1_research_artifact_7203.py`、新規)

新しいJ-Quants Client・新しいEvidence Framework・新しいEngineは作らず、
既存の`LocalSnapshotAdapter`/`parse_financial_summary_payload`/
`equity_bars_payload_to_raw_bars`/`build_research_artifact`(D0072)を
そのまま再利用し、1社(7203、トヨタ自動車、選定はInvestment
Recommendationではない)+ 明示的`as_of`(2024-11-15T15:00 JST)で
`build_research_artifact()`を実データでEnd-to-End実行した。新規API
呼び出しは一切行っていない(既存Local Snapshotのみ使用)。

**Historical PIT Safetyを「実データである」ことの根拠にしなかった**:
今回のSnapshotの`retrieved_at`は実際には2026-08-16頃(ファイルmtime
起源)である。既存の2つのPIT機構を無変更のまま適用した結果:

- Fundamentals(`disclosure_metric_to_evidence()`、`available_at=
  envelope.retrieved_at`固定、D0049）: 主要Metric(sales/operating_
  profit/net_profit/eps/ordinary_profit)についてEvidence 80件を構築
  したが、`retrieved_at`(2026-08-16)が`as_of`(2024-11-15)より後のため
  `filter_usable_at()`により**全80件が構造的に除外された**。これは
  欠陥ではなく意図通りのFail Closed動作であり、`DataGap`
  (status=UNAVAILABLE)として記録した。
- Positioning(price-derived、`price_derived_record_to_evidence()`、
  `session_close_at(observation_end)`基準でretrieved_atと無関係、
  D0057を安全側に回避する既存Consumer）: 直近10 Session分のTurnover
  Value + Volume Moving Average(20D)、Evidence 20件のうち**18件が
  `as_of`時点で利用可能と判定された**。除外された2件(2024-11-15分)は
  `session_close_at(2024-11-15)`が15:30 JST(2024-11-05のTSE取引時間
  延長を`lib.market_calendar`が正しく反映)であり、`as_of`の15:00 JST
  より後だったため——これもFail Closedの正しい動作であり、意図的に
  `as_of`を調整して回避することはしなかった(値の推測補完・Filter回避
  はいずれも行っていない)。
- Disclosures(EDINET/TDnet): 7203向けの実Documentは未取得のため
  `DataGap`(status=MISSING)。Consensus/Macro/News/Expectations:
  Phase5 v1 Scope外(`DEFAULT_ALLOWED_CAPABILITIES`が構造的に強制、
  変更していない）。

結果、`ResearchArtifact`(`artifact_id=ART_STAGE3_1_7203_20241115_V1`)
はPositioning Evidence 18件のみを`included_evidence_ids`に持ち、Bull/
Bear Caseはいずれも空(Evidence無し)、Base CaseはPositioning Evidenceの
記述統計のみを参照、`conclusion=INSUFFICIENT_EVIDENCE`・
`research_confidence=INSUFFICIENT`(`__post_init__`の整合性検証を
満たす）で構築された。Evidence捏造・Fail Closed回避はいずれも発生して
いない(`ResearchArtifactRegistry`(`lib/registry/research_artifact_
registry.py`)の`record()`で`Japanese_Equity_Lab/02_company_research/
7203_Toyota_Motor/research_artifacts.jsonl`(`.gitignore`対象外、この
Round初のRegistry永続化先として選定——`06_backtests/`と同型のAppend-only
Registryだが、Backtestではなく企業別Researchのため`02_company_research/
<証券コード>_<企業名>/`配下に置いた)へ記録済み)。

### Code変更

`scripts/stage3_1_research_artifact_7203.py`(新規、運用スクリプト、
`core`/`app.py`/`lib/`のいずれも無変更)。`git status --short`で
`lib/`等既存Production Codeへの変更が無いことを確認済み。

### Regression(訂正: Full Regression未実施だった点を訂正。件数表記の誤りはD0072側にあった)

初版は「`lib/`/`core/`/`app.py`を変更していないためLab全体Regressionは
不要」と判断していたが、これは誤り — `scripts/stage3_1_research_
artifact_7203.py`という新規`.py`File自体を追加しており、D0071 §7
(Verification Staging: targeted→relevant→full regression)の基準に
従えばFull Regressionが必要だった。本Roundで訂正し、実際にFull
Regressionを実行した。

**件数表記について**: 初版は「`test_research_artifact.py`(24件)・
`test_research_artifact_registry.py`(5件)、計23件」と書いており、
「24+5=23」という表記の整合性自体が誤りだった。`--collect-only`で
直接数え直したところ、`test_research_artifact.py`は実際には**18件**
(D0072本文中の「24件」という記載自体が誤り——本Entryでは訂正しない、
D0072は既にRegistryへ記録済みのため上書きせず、この食い違いのみここに
記録する)・`test_research_artifact_registry.py`は5件で、**合計23件が
正しい数値**だった。つまり初版の「23件」という合計自体はたまたま
正しく、直す必要は無かった。

**Full Regression結果**(`.venv/Scripts/python.exe -m pytest tests/
Japanese_Equity_Lab/13_tests/ -q`、Windows実Venv):
1031 passed, 1 failed。失敗は`Japanese_Equity_Lab/13_tests/
test_protected_path_hook.py::test_hook_warns_on_protected_screening_
tool_paths`のみで、`git stash`で本Round差分(DECISIONS.md追記・新規
Script・新規Registry出力)を一時退避しSyncした`origin`のPristine HEAD
(`a5d637c`)上で同一Testを再実行しても同じ失敗が再現することを直接確認
した(=本Roundの変更とは無関係な既存環境問題、`.claude/hooks/
protected_path_warning.sh`のWindows Git Bash上でのPath正規化/`jq`
呼び出し起因と推定、Hook自体は修正していない)。`test_research_
artifact.py`(実18件)・`test_research_artifact_registry.py`(5件)は
Full Regressionの一部として引き続き全件pass(計23件)。H0001 Locked
Testは実行していない。

### Quality Gate(ruff / mypy、`requirements-dev.txt`の既存宣言を使用)

`postEdit`Hook(`.claude/hooks/post_edit_quality_gate.sh`)は
`.venv/bin/python`というUnix Venv Layoutを前提としており、この
Windows環境の実際のVenv(`.venv/Scripts/python.exe`)を見つけられず
`python3`(Microsoft Store版、Package無し)へFallbackして毎回失敗する
(本Roundの変更とは無関係な既存Hookの環境依存Bug、Hook自体は指示通り
修正していない)。

`requirements-dev.txt`(`ruff>=0.6`・`mypy>=1.11`、既存宣言)から
`.venv/Scripts/python.exe -m pip install -r requirements-dev.txt`で
インストールし(ruff 0.16.4・mypy 2.3.1が解決された、Versionを独自に
選定してはいない)、実際に実行した:

- `ruff check .`: 新規Scriptに5件の指摘(未使用変数1・行長超過2・
  未使用Import1[後続修正で判明]・未使用Helper関数1)を検出、いずれも
  修正(`ruff format`含む)し、最終的に`All checks passed!`(288 File)。
- `ruff format --check .`: 最終的に全File整形済み。
- `mypy core app.py scripts Japanese_Equity_Lab/lib`: **QUALITY_GATE_
  ENV_BLOCKED**。`.venv/Lib/site-packages/numpy/__init__.pyi:737: error:
  Type statement is only supported in Python 3.12 and greater [syntax]`
  で即座に停止する。`pyproject.toml`の`[tool.mypy] python_version =
  "3.11"`と、`requirements-dev.txt`解決済みのnumpy Stub(3.12構文使用)
  の非互換が原因(`git stash`でPristine HEAD上でも同一Errorを確認済み、
  本Round起因ではない)。numpy/mypyのVersion Pin変更は「勝手にVersionを
  選ぶ」ことになるため今回は行っていない。

### Stage 4候補(初版の断定を訂正)

初版は「Fundamentals Evidence経路へのPolling Log機構、またはA系統の
正式サポートを追加すべき」と断定的に記載したが、これは過大な主張
だった。今回のRoundで実際にCONFIRMEDなのは以下のみ:

- B系統(`disclosure_metric_to_evidence()`、`available_at=envelope.
  retrieved_at`固定)経路では、Historical Fundamentalsが構造的に
  全除外されること(直接確認済み、80件中0件usable)。
- A系統(`AvailabilitySemantics.MARKET_PUBLIC_AT`、`published_at`
  基準)という既存Capability自体は`lib/fundamentals/view.py`の
  `as_of_by_semantics()`に既に存在するが、これが`ResearchArtifact`
  Evidence経路(`disclosure_metric_to_evidence()`→`filter_usable_at()`)
  へ安全に接続可能かどうかは、**今回のRoundでは未検証**(`disclosure_
  metric_to_evidence()`はSemantics引数を持たず、`available_at`を
  常にB系統固定で構築するため、A系統をEvidence経路へ繋ぐには何らかの
  追加設計が要る——ただしそれがPolling Log新設という重い解決策を要する
  のか、既存A系統Viewの再利用で足りるのかは未調査)。

したがって次の候補は「Polling Log機構を追加する」と断定せず、
**「Fundamentals A系統/B系統のAvailability Pathを狭く監査し、
既存A系統(`as_of_by_semantics(availability_semantics=MARKET_PUBLIC_AT)`)
の再利用でEvidence経路への安全な接続が足りるか、それとも実際に
Polling Log相当の新規観測機構が必要かを判断する」**という調査Task
とする(このRoundでは調査・実装いずれも着手していない)。

### Registry Output(`research_artifacts.jsonl`)のCommit方針

`Japanese_Equity_Lab/02_company_research/7203_Toyota_Motor/
research_artifacts.jsonl`の内容を確認した — Secret(APIキー等)・Raw
Payload(生のJ-Quants Response)のいずれも含まない。含むのはArtifact
ID・企業Code・as_of・Evidence ID一覧・Bull/Base/Bear要約文・DataGap・
Confidence・Conclusionのみ(Evidence本体ではなく、そのID参照のみ)。

`.gitignore`を確認した結果、`02_company_research/`にも本Fileパターンにも
除外ルールは無い。一方、同型のAppend-only Registry(`lib/registry/
research_artifact_registry.py`はD0072で「既存`ExperimentRegistry`と
同じAppend-only JSON Linesパターン」と明記済み)である
`Japanese_Equity_Lab/06_backtests/{experiment_registry,provenance,
preregistrations,locked_test_audit,locked_test_audit_real}.jsonl`は
いずれも`git ls-files`で追跡済み(=既にCommit対象として運用されている)
ことを確認した。したがって「明確な既存方針が無い」わけではなく、
**既存の同型Registryは一貫してCommit対象として扱われている**、という
Precedentがある。ただし`02_company_research/`配下という新しいPath自体は
今回が初のRegistry設置であり、この判断が正しいかはユーザー確認を要する
ため、本Roundではgit addせず報告に留める(Commit実行はしていない)。

## D0075 — Fundamentals A-Path → ResearchArtifact Minimal Bridge(A/B Availability Semanticsの明示的分離)

D0074で確認されたFundamentals Availability Architecture Gap(B系統
(`disclosure_metric_to_evidence()`、`available_at=envelope.retrieved_at`
固定)経路では、Local Snapshotのretrieved_at(実際には2026-08-16頃)が
歴史的`as_of`より後になるため、Historical Fundamentalsが構造的に全除外
される)を最小限解消した。**Polling Logは実装していない**(B系統の
Future Capabilityとして保留、要件通り)。

### 事前確認(Before Implementation)

「Codex Fundamentals PIT Audit」という文書をリポジトリ全体(DECISIONS.md・
`12_reports/`・`AUDIT_MANIFEST.md`含む)から`grep`したが**見つからな
かった**(該当ゼロ件)。HEADはLocal/Remoteとも`15edf30`で同期済み
(未Sync分は無い)。したがってこのRoundは、この文書の内容ではなく、
ユーザー自身が指示中で明示したArchitecture Decision(A系統/B系統の定義)
と、実際に読み直したD0049(`lib/fundamentals/evidence.py`のPIT Bugfix)
・D0057(Cross-Capability PIT Gate、Positioning Evidence Pathの2経路
不一致)・D0072(ResearchArtifact、POSITIONING構築元検証のPrecedent)・
D0074(A系統再検証)を根拠に設計・実装した。ユーザー提示のArchitecture
Decision(A=Market Information Research/B=Reproducible System
Simulation)は、実Codeで確認した`lib.evidence.model.AvailabilitySemantics`
(`MARKET_PUBLIC_AT`/`PROVIDER_AVAILABLE_AT`、D0042で新設済みのEnum)の
既存定義と完全に一致することを確認した(新規Enum追加は不要と判断)。

### Architecture Decision(既存Enumの再利用のみ、新規Enumは追加していない)

- A = `AvailabilitySemantics.MARKET_PUBLIC_AT`(既存Enum、Market
  Information Research、「その時点で市場へ公表済みだった情報」)。
- B = `AvailabilitySemantics.PROVIDER_AVAILABLE_AT`(既存Enum、
  Reproducible System Simulation、「その時点でLab/Providerから実際に
  取得可能だった情報」、既定)。

### 実施内容

1. **`lib/fundamentals/evidence.py`(新規関数追加のみ、既存
   `disclosure_metric_to_evidence()`は無変更)**: `source_version_to_
   evidence_market_public_at(version: SourceVersion, *, entity_code:
   str) -> EvidenceRecord`を追加。Flow: `fundamentals_as_of(availability_
   semantics=MARKET_PUBLIC_AT)`が選定した`SourceVersion`のみを受け取り、
   `available_at=version.published_at`(市場公表時刻そのもの)を使う。
   `version.published_at is None`(UNKNOWN)の場合は`ValueError`で
   fail closed(要件v1-3)。`SourceMetadata.source_type`へ`MARKET_
   PUBLIC_AT_SOURCE_TYPE`("JQUANTS_FINS_SUMMARY_MARKET_PUBLIC_AT")と
   いうTag文字列を付与——新しいSchema Fieldは追加せず、既存の自由文字列
   Fieldへ異なる値を入れるだけでA/B構築元を判別可能にする(D0072
   pit-auditor HIGH Finding[POSITIONING構築元検証]と同じ設計思想を
   Fundamentalsへ適用)。
2. **`lib/evidence/research_artifact.py`**: `ResearchArtifact`へ
   `fundamentals_availability_semantics: AvailabilitySemantics =
   PROVIDER_AVAILABLE_AT`(既定=B系統、後方互換)Fieldを追加。`build_
   research_artifact()`へ同名引数(既定値同じ)を追加し、`evidence_pool`
   内のFUNDAMENTAL capability Evidenceの実際の構築元(`source.
   source_type == MARKET_PUBLIC_AT_SOURCE_TYPE`か否か)と、宣言された
   `fundamentals_availability_semantics`が一致しない場合、POSITIONING
   の`_uses_session_close_availability()`と同型のfail closed Validation
   で`ValueError`にする(A/B混在防止、要件v1-5)。
3. **`lib/registry/research_artifact_registry.py`**: `_artifact_to_
   dict`/`_artifact_from_dict`へ`fundamentals_availability_semantics`
   のSerialize/Deserializeを追加。旧Record(このField無し)は`.get()`
   Defaultで`PROVIDER_AVAILABLE_AT`として後方互換Load可能(既存の
   `data_gaps`後方互換Patternと同じ、回帰Testで確認)。
4. **`scripts/stage3_1_research_artifact_7203.py`**: `--semantics
   {B,A}`(既定B)を追加。B実行は既存Behaviorとbyte-identical
   (`fundamentals_evidence_built=80 usable=0`・`positioning usable=18`、
   再実行で確認済み)。A実行は`build_revision_histories()`→
   `fundamentals_as_of(availability_semantics=MARKET_PUBLIC_AT)`→
   `source_version_to_evidence_market_public_at()`のFlowで、主要Metric
   (sales/operating_profit/net_profit/eps/ordinary_profit)のうち
   `value_availability=PRESENT`のみ(IFRS下でNOT_APPLICABLEな
   ordinary_profitは除外——実装中に一度この絞り込みを漏らし、20series
   全件が「選定」されたが中身が空文字列のMetricを含んでいたBugを発見・
   修正した)を対象に、実際に`as_of`(2024-11-15T15:00 JST)時点で市場
   公表済みだった16件のみをEvidence化した(16 series評価・16件選定・
   16件全件usable、80件を無理に通したわけではないことを実行結果で確認、
   要件v1-8)。

### Source Vintage Guard(要件v1-7、大きなFrameworkは作っていない)

J-Quants Financial Summaryが「訂正前値を必ずhistorical rowとして保持
する」ことを公式仕様から完全確認できていないため、A系統実行のArtifactは
Source-vintage completenessをSUPPORTEDと断定しない。既存の`ConfidenceLevel`
(`data_confidence=LOW`・`research_confidence=LOW`)・`DataGap`
(`status=UNVERIFIED`、topic="J-Quants Financial Summary Source Vintage
Completeness")のみで表現し、新しいProvider Validation Frameworkは
作っていない。`conclusion=ResearchConclusion.INCONCLUSIVE`(SUPPORTED/
PARTIALLY_SUPPORTEDへは倒さない)。

### PIT Safety(A/B/Future Leakage)

`fundamentals_as_of()`自体(D0042既存実装、無変更)が`published_at <=
decision_at`の候補のみに絞り込み最新Versionを選ぶため、Future Revision/
Correctionのas_of以前への漏洩は構造的に発生しない——このBridge自体は
selection Logicを持たない(要件v1-6)。B系統(`disclosure_metric_to_
evidence()`)は一切変更していない(D0049 rollbackなし)。D0057自体
(Positioning Evidence Path 2経路不一致の一般解決)にも着手していない
(Do Not §10)。

### Tests(新規17件、全てpass)

- `13_tests/test_fundamentals_evidence_market_public_at.py`(新規、6件):
  A path開示前unavailable・A path開示後usable・future revision非leak・
  future correction非leak・UNKNOWN market_public_at拒否(Bridge単体+
  `fundamentals_as_of()`両方)。
- `13_tests/test_research_artifact.py`(既存24件[実18件]に4件追加、
  計22件[実測]): Semantics既定値記録(B変更なし確認)・A Semantics記録・
  B evidence宣言時のA混在拒否・A宣言時のB混在拒否・A path開示前PIT除外。
- `13_tests/test_research_artifact_registry.py`(既存5件に1件追加、
  計6件): 旧Record(Field無し)の後方互換Load。

### Regression

`pytest tests/ Japanese_Equity_Lab/13_tests/`: **1042 passed, 1 failed**
(失敗は`test_protected_path_hook.py::test_hook_warns_on_protected_
screening_tool_paths`のみ、D0074で確認済みの既存環境問題[Windows Git
Bash上の`protected_path_warning.sh`]と同一、本Round無関係)。`ruff
check .`/`ruff format --check .`いずれも`All checks passed!`(初回
`ruff check`で新規Fileに軽微な指摘[未使用変数・行長超過]2件、`ruff
format`で解消)。`mypy core app.py scripts Japanese_Equity_Lab/lib`は
D0074と同一の**QUALITY_GATE_ENV_BLOCKED**(numpy stub/python_version
非互換、pre-existing、本Round起因ではない)。`git diff --stat -- core/
app.py tests/`で変更が無いことを確認済み(Screening Tool Protected
Paths不変)。H0001 Locked Testは実行していない。

### このRoundでやらないこと(Do Not §10、遵守確認)

Polling/first-seen Log実装・D0049 rollback・D0057一般解決・新規Provider・
Stage 4広範実装・Expectations Engine・Decision Engine・Discovery Engine・
H0001再実行のいずれにも着手していない。`generic available_at`を
`market_public_at`へ戻す変更(既存`disclosure_metric_to_evidence()`)も
行っていない。

## D0076 — Stage 3.2: MARKET_PUBLIC_AT Real-Data Acceptance(D0075のDogfood、Code変更なし)

D0075で実装したFundamentals A-Path Bridgeを、既存7203 Local Snapshot
(新規Fetchなし、Raw Snapshot無変更)で実際に実行し、B系統(既定)との
比較・Research Usefulness評価・次のBottleneck特定を行った。**新機能は
追加していない、Code欠陥も発見されなかったため無変更。**

### 実行結果(`scripts/stage3_1_research_artifact_7203.py --semantics
{B,A}`、いずれも既存artifact_idのためAppendOnlyViolationErrorで
Persistenceは拒否されたが、Print出力はRegistry書き込み前に実行される
ため前Round[D0075]の記録値とByte-identicalであることを確認した——
決定論的な再現性の直接確認、Registryの重複拒否も期待通り機能):

| 項目 | B(既定、retrieved_at基準) | A(MARKET_PUBLIC_AT) |
|---|---|---|
| Fundamentals raw(PRESENTのみ、全20開示×主要Metric) | 80 | 16 series評価 |
| as_of選択後 | (B系統はSeries選択を経ない) | 16(16/16選択、全series該当) |
| Fundamentals usable Evidence | 0 | 16 |
| Positioning usable | 18 | 18(A/Bで不変) |
| Total Evidence | 18 | 34 |
| data_confidence | LOW | LOW |
| evidence_confidence | MEDIUM | MEDIUM |
| research_confidence | INSUFFICIENT | LOW |
| conclusion | INSUFFICIENT_EVIDENCE | INCONCLUSIVE |

### A-Path選択内容の直接検証(Read-only Inspection Script、Repo変更なし)

16件の内訳を実際に読み出して確認した: `sales`/`operating_profit`/
`net_profit`/`eps`の4 Metric × `1Q`(2024-08-01公表、対象期2024-06-30)・
`2Q`(2024-11-06公表、対象期2024-09-30)・`3Q`(2024-02-06公表、対象期
2023-12-31)・`FY`(2024-05-08公表、対象期2024-03-31)の4 Period、全て
`ActualOrForecast.ACTUAL`(Forecast/Guidance系Metricは今回のKey Metric
Setに含めていない、Bridge自体の制約ではなくScript側のScope選択)。
`ordinary_profit`はIFRS下`NOT_APPLICABLE`のため実装中に一度誤って
20 series全件を選定してしまうBugを作りかけたが、`value_availability=
PRESENT`絞り込みを追加して修正済み(D0075で記録済み、本Roundで再確認の
み、新規修正なし)。4 Period(1Q/2Q/3Q/FY)は`PeriodBasis.CUMULATIVE`
(累計値)であり、かつ1Q/2Qは会計年度2025年3月期、3Q/FYは2024年3月期
(異なる会計年度)であるため、この4値をそのまま「直近4四半期の連続
Trend」として単純比較すると異なる会計年度の累計期間を混同する
(Growth評価をPARTIALに留めた理由、下記)。

### Source Vintage Constraint(推測禁止、確認事項のみ)

A系統でEvidenceが16件usableになったことは、「2026年取得Snapshotが
2024年当時のOriginal Provider Snapshotを完全に保存している」ことを
意味しない。J-Quants Financial SummaryのHistorical Revision/Correction
Completenessは今回も確認していない(確認する手段がこのRoundには無い)。
`data_confidence=LOW`・`research_confidence=LOW`・`DataGap(status=
UNVERIFIED、topic="J-Quants Financial Summary Source Vintage
Completeness")`として既存Confidence/DataGap機構へ反映済み(D0075と
同一の扱いを維持、この制約を消すための推測・断定は行っていない)。

### Research Usefulness Evaluation(実際のEvidence内容に基づく判定)

| Section | 判定 | 根拠 |
|---|---|---|
| Business/Earnings | SUPPORTED_BY_DATA | Sales/OP/NP実績4期分(ACTUAL)を直接確認できる |
| Growth | PARTIAL | 4期分はあるが異なる会計年度のCUMULATIVE値混在のため単純比較不可、真のYoY比較(例: 2Q FY2025 vs 2Q FY2024)はas_of選択の性質上1系列につき1Versionのみ保持のため今回のEvidence Poolには含まれない |
| Financial Quality | UNAVAILABLE | TA/Eq/EqAR/CFO/CFI/CFF等はそもそも`lib.fundamentals.normalize._METRIC_FIELD_MAP`に未マッピング(A/B系統どちらの問題でもない、Normalize層の既存制約) |
| Guidance | UNAVAILABLE | 会社予想系Metric(`*_current_year_forecast`等)は今回のScript実行のKey Metric Setに含めていない(Bridge自体はForecast Metricも同じ経路で扱える設計、次Roundで追加可能な狭いScope) |
| Valuation | UNAVAILABLE | 生Close PriceがEvidence化されていない(Positioning EvidenceはTurnover Value/Volume MAのみ)・BPS未マッピングのため、PER/PBR等の倍率を計算できない |
| Catalysts | UNAVAILABLE | Disclosure Documents(EDINET/TDnet)・NewsともにMISSING DataGap |
| Risks | UNAVAILABLE | 同上、定性的Risk Factor記述の情報源が無い |

### Bull/Base/Bear

`scripts/stage3_1_research_artifact_7203.py`の既存実装(D0075時点)が
そのまま要件を満たしていることを確認した(追加変更なし): Bull/Bear
Caseはいずれも空(方向性のあるClaimを主張しない、Evidence無し)。Base
Caseのみ、実際にincluded_evidence_idsに含まれる34件(Fundamentals
16 + Positioning 18)を`supporting_evidence_ids`として参照する記述的
要約(Research != Decision、Narrative完成を目的にしていない)。

### Key Question: 次にResearch Qualityを最も制限しているものは何か

**Valuation dataと判定した**(想像ではなく今回のActual Run結果から
消去法で評価):

- Consensus/Expectations・Macro: Phase5 v1 Scope外(`DEFAULT_ALLOWED_
  CAPABILITIES`が構造的に除外、そもそも今回の対象外であり「次に閉じる
  べきGap」ではない)。
- Disclosure content/News/Catalysts: 依然MISSING。ただしEDINET/TDnet
  接続は既存`PHASE5_READINESS.md`監査で`NOT_READY_FOR_PHASE5`(License/
  Spec未確認)と既に判定済みの大きめのGapであり、新規Provider統合相当の
  作業を要する。
- Source Vintage reliability: Confidenceの天井を作っているが、
  「何も評価できない」原因ではなく「評価の確からしさを下げる」制約
  である(質的に異なる種類の制限)。
- Research synthesis: 今回のMechanical Pipeline自体は正しく機能して
  おり、Synthesis能力自体のGapではない。
- **Valuation data**: 今回のRunで唯一「材料(生Close Price・EPS)は
  ほぼ手元にあるのに、Evidence化されていないために計算できない」
  という、Scopeが狭く・新規Provider不要な残存Gapである(Price Data
  自体は既存`01_data/raw/local_snapshot_input/`に既にある、Positioning
  Evidence Converterが生Priceを持たないだけ)。

### Do Not(§7、遵守確認)

Polling Log・D0057一般解決・新規Provider・Expectations/Decision/
Discovery/Portfolio Engine・H0002・Phase5 v2・BUY/SELL・target price・
Optimizationのいずれにも着手していない。

### Code Change / Verification

Code変更なし(Execution/Semantic Defect未発見、「データが足りない」は
Code欠陥として扱っていない)。Verification Policy(§10)に従い、Code
変更が無いためTargeted Smokeのみ実施(`--semantics B`/`--semantics A`
再実行、いずれも前Round[D0075]記録値とByte-identicalな出力を確認)。
Full Regression・`ruff`/`mypy`は本Roundでは再実行していない(Code変更
無しのため、D0071/D0074と同じ判断基準)。既知のWindows Hook/mypy
Environment Issue(D0074/D0075既出)は本Roundでも未修正。H0001 Locked
Testは実行していない。

### Persistence

Runtime ResearchArtifact(A/B双方)はLocal保持のまま(`02_company_
research/7203_Toyota_Motor/research_artifacts.jsonl`、Registry
Long-term Commit Policy未確定のため今回もCommit対象外)。Raw Snapshot
も無変更・Commit対象外。本RoundでCommitするのはこのDECISIONS.md追記
(Doc-only)のみ。

## D0077 — Stage 3.3: LATEST_REPORTED_FY_PER v1(Valuation: Price + Fundamental Denominator → 決定論的Derived Fact)

D0076で特定した残存Gap(「生Close PriceとFY実績EPSはほぼ手元にあるのに、
Evidence化されていないために計算できない」)へ対応し、新しい`lib.valuation`
モジュールを新設した。新規Provider・新規Price/Fundamentals取得経路は作らず、
既存の`session_close_at`(PIT Price Selector)・D0075 Fundamentals A-Path
Bridge(`fundamentals_as_of(availability_semantics=MARKET_PUBLIC_AT)`)・
`detect_corporate_action_events_from_equity_bars`・`ProvenanceStore`/
`ProvenanceLink`をそのまま再利用する。

### Metric定義とArchitecture Guard

- Metric名は`LATEST_REPORTED_FY_PER`のみ。「Trailing PER」「TTM PER」とは
  呼ばない(TTM合算は四半期を合算する新しいDerivation Logicが必要になり、
  v1のScopeを超えるため今回は構築しない)。
- `LATEST_REPORTED_FY_PER = 選定Close Price ÷ 市場公表済みの最新FY実績EPS`
  (会社発表の通期実績値そのまま、四半期累計値ではない)。「割安/割高」
  「Cheap/Expensive」「BUY/SELL」「target price」等のInterpretationは
  一切含まない、単なる比率のFact(禁止語チェックをTestで直接確認)。
- `DataCapability.VALUATION`(`lib.sources.catalog`)を新設し、
  `DEFAULT_ALLOWED_CAPABILITIES`へ追加した。`MARKET_PRICE`単独にも
  `FUNDAMENTAL`単独にも属さない、Price+Fundamentalの2入力を要する
  Derived Fact専用の分類。

### PIT安全性

- Price Selector: `session_close_at(bar.session_date) <= as_of`を満たす
  最新Barのみを選ぶ(`select_latest_close_bar`)。Intraday Priceは推測
  しない。7203/as_of=2024-11-15 15:00 JSTで実データ検証: 2024-11-15
  Close(2704)は当日大引け未確定のため拒否され、2024-11-14 Close(2666、
  前日大引け確定済み)が選定されることを確認。
- EPS Denominator: D0075 A-Path(`fundamentals_as_of(availability_
  semantics=MARKET_PUBLIC_AT)`)が選定した`SourceVersion`を呼び出し側
  から受け取り、`build_latest_reported_fy_per()`内で`metric_type=eps`・
  `actual_or_forecast=ACTUAL`・`period_type=FY`・`consolidation_scope=
  CONSOLIDATED`であることをDefense-in-depthで再検証する(Series選定
  自体はD0075のBridgeで既に実装済みのため二重実装しない)。`published_at`
  がUNKNOWN、またはas_ofより後(Future Disclosure Leakage)の場合は
  fail closed(`ValueError`/`LookAheadBiasError`)。
- Corporate Action Guard: `fiscal_period_end <= event.effective_date <=
  price_date`のWindowに、Split/Reverse-Split等のShare Basis変更Event
  が1件でも検出された場合、Record自体を生成しない(`None`、fail closed、
  値の推測補正はしない)。v1ではEPS/BPSのSplit Adjustmentは実装しない。
  7203の今回Snapshotでは`detect_corporate_action_events_from_equity_
  bars()`によるEvent検出0件を実データで確認した。

### Provenance

`LatestReportedFyPerRecord`はPrice(`price_date`/`price_value`/
`price_available_at`)とEPS(`eps_value`/`fiscal_period_end`/
`published_at`/`source_version_id`)の両方のLineage情報を型付きFieldと
して保持する。既存`ProvenanceStore`/`ProvenanceLink`は`to_id`が同一の
複数`ProvenanceLink`(`from_type="price_bar"`と`from_type=
"fundamental_source_version"`)をそのまま許容するため、Dual-Parent
Provenanceは既存契約内で正直に表現できることを確認した
(`PROVENANCE_SCHEMA_GAP`には該当しない、Testで2件のParent Linkを直接
確認)。単一Primary Sourceへの偽装はしていない。

### Evidence / ResearchArtifact統合

`latest_reported_fy_per_to_evidence()`は`EvidenceType.FACT` +
`DataLayer.DERIVED` + `DataCapability.VALUATION`のEvidenceRecordを生成
する。`available_at = max(price_available_at, published_at)`(Price/EPS
両方が実際に公開された時刻のうち遅い方)。D0049(B系統`available_at`
Fallback禁止)には抵触しない(このEvidence自体がB系統を名乗っていない
ため)。ResearchArtifactは`EvidenceRelation.NEUTRAL`でVALUATION Evidence
を受理し、Bull/Bear Caseへ自動反映しない(Confidence自動昇格もしない)
ことをTestで確認した。

### 実データ検証(7203、既存Local Snapshot、Hard-code無し)

`as_of=2024-11-15 15:00 JST`で`build_latest_reported_fy_per()`を実行
(Read-onlyの検証Scriptから、`scripts/stage3_1_research_artifact_7203.py`
と同じLocal Snapshot Loadingパターンを再利用、Repo/`02_company_
research/7203_Toyota_Motor/`は無変更):

- Price = 2666(price_date=2024-11-14、実データからPIT Selectorが計算)
- FY実績EPS(連結) = 365.94(envelope=ENV_7203_20240424575411、
  published_at=2024-05-08 13:55 JST)
- `LATEST_REPORTED_FY_PER` = 2666 / 365.94 ≈ 7.2853(≈7.29x)
- Corporate Action Event検出数 = 0

割安/割高等の判断はしていない(「計算可能」の確認に留める)。

### Tests

`13_tests/test_valuation_latest_reported_fy_per.py`(13件、全てPASS):
Price Selector(同日Close拒否/前日Close選定/未確定時None)、FY実績EPS
選定、2Q累計EPS拒否、Future Disclosure拒否、UNKNOWN published_at拒否、
Corporate Action Guard(あり→fail closed/なし→成功)、Entity Mismatch
拒否、Evidence(DERIVED+VALUATION、禁止語不在)、Dual-Parent Provenance、
ResearchArtifactのVALUATION受理。Fundamentals A/B Guard・B系統の不変性
は既存Regression Suiteで確認(専用の新規Testは追加していない、既存
Testが引き続きPASSすることで確認)。

### Verification

- `ast.parse` + Import解決: 全対象ファイルOK。
- Targeted(`test_valuation_latest_reported_fy_per.py`): 13/13 PASS。
- Relevant(`-k "fundamental or research_artifact or catalog or
  evidence"`): 295/295 PASS。
- Full Regression(`13_tests/`): 1018/1019 PASS。唯一の失敗は
  `test_protected_path_hook.py::test_hook_warns_on_protected_screening_
  tool_paths`で、今回のScope外(`lib/valuation`等とは無関係な
  Repo Root Hookスクリプトのテスト)。既存の未修正Test(D0071/D0074/
  D0075で既出のWindows/Encoding系Environment Issue、`core/models.py`等
  非Japanese_Equity_Labパスに対するBash Hookの挙動)であることを、
  無関係な既存Test(`test_fundamentals_view.py`)でも同一のmypy
  Environment Issueが再現することと合わせて確認した——本Round由来の
  Regressionではない。
- `ruff check`: 対象ファイル全てPASS(初回`E501`1件は`__import__`経由の
  遠回しなImportを通常のTop-level Importへ書き換えて解消)。
- `ruff format --check`: 対象ファイル全てPASS(`builder.py`の1関数
  シグネチャを`ruff format`で整形)。
- `mypy`(`lib/valuation/`・`lib/sources/catalog.py`・`lib/evidence/
  research_artifact.py`): Success、0 issues。Test File側は既知の
  Windows/numpy/Python 3.14 Environment Issue(`numpy/__init__.pyi`の
  `type`文構文、Python 3.12+専用構文が今回のmypyバージョンで誤検出)が
  Pristine HEADの既存Testファイルでも同一再現するため
  `QUALITY_GATE_ENV_BLOCKED`として記録、修正はしない。

### Commit対象

`lib/valuation/`(新規)・`lib/sources/catalog.py`・`lib/evidence/
research_artifact.py`・`13_tests/test_valuation_latest_reported_fy_per.py`
・このDECISIONS.md追記。`02_company_research/7203_Toyota_Motor/`
(Runtime JSONL、既存D0075/D0076由来、今回変更なし)とRaw Snapshotは
今回もCommit対象外(既存方針を継続)。

### Do Not(遵守確認)

Forward PER・PBR・Stage 4のいずれにも着手していない。既存の禁止Hook
問題(`test_protected_path_hook.py`)・H0001 Locked Testの再実行もして
いない。

## D0078 — Stage 3.4: Valuation-Integrated Real Research Acceptance(D0077のResearchArtifact統合Dogfood、Measurement Only・Code変更なし)

D0077で完成した`LATEST_REPORTED_FY_PER`を、7203の実データFundamentals
A-Path(D0075)+ Positioning(D0072)と1つのEvidence Poolへ統合し、
`build_research_artifact()`経由でReal ResearchArtifactを構築、次の
Research Bottleneckを実測した。**新機能は追加していない、Code欠陥も
発見されなかったため無変更(scratch実行のみ、Repo変更なし)。**

### 実行結果(Read-only Scratch Script、既存`scripts/
stage3_1_research_artifact_7203.py --semantics A`と同じLoadingパターン
+ D0077 Valuation Moduleを追加統合、`build_research_artifact()`のみ
使用・`ResearchArtifact(...)`直接構築はしていない)

| Evidence種別 | usable件数 |
|---|---|
| Fundamentals(A系統、MARKET_PUBLIC_AT) | 16 |
| Positioning(price-derived) | 18 |
| Valuation(LATEST_REPORTED_FY_PER) | 1 |
| **Total** | **35** |

`artifact_id=ART_STAGE3_4_7203_20241115_A_VALUATION_V2`(Local
`02_company_research/7203_Toyota_Motor/research_artifacts.jsonl`へ記録
済み、Commit対象外)。`data_confidence=LOW`/`evidence_confidence=
MEDIUM`/`research_confidence=LOW`/`conclusion=INCONCLUSIVE`——Valuation
Evidenceが1件増えたことだけを理由に機械的に引き上げていない(D0075/D0076
と同水準を維持)。

**V1→V2の訂正(Append-Only、V1は削除・上書きせず保持)**: 初回組立てた
`base_case`のNarrative Summaryに「倍率が割安/割高かは...判断しない」
という否定文を書いたが、たとえ否定形でも§4で明示的に禁止された語
(割安/割高)がArtifact内に文字列として残ること自体を避けるため、
「その水準についての方向性のある判断はしない」という言い換えへ訂正した
`ART_STAGE3_4_7203_20241115_A_VALUATION_V2`(`supersedes_artifact_id=
ART_STAGE3_4_7203_20241115_A_VALUATION_V1`)を新規記録した。V1は
Registryに残したまま(Append-Only、元Artifactを削除・上書きしない
という要件どおり)。V2のArtifact全体を機械的にScanし、禁止語(Cheap/
Expensive/Undervalued/Overvalued/Attractive/Bullish/Bearish/BUY/SELL/
target price/割安/割高/買い/売り/魅力的/目標株価)が0件であることを
確認した。

### Valuation Interpretation Boundary(§4の実装確認)

`LATEST_REPORTED_FY_PER=7.2853`(≈7.29x)は`SUPPORTED_BY_DATA`として
Base Caseへ含めたが、これが高いか低いかの判断(Interpretation)は
Peer/Historical Baselineが無いため`UNAVAILABLE`のまま分離して保持した
(Bull/Bear Caseへ倍率単独を理由に追加していない)。

### Research Usefulness Re-evaluation(実Evidenceに基づく分類)

| 項目 | 分類 | 根拠 |
|---|---|---|
| Business / Earnings | SUPPORTED_BY_DATA | sales/operating_profit/net_profit/eps/ordinary_profitのACTUAL実績値(1Q/2Q/3Q/FY、16 series)を確認 |
| Growth | PARTIAL | 複数期間の実績値はあるが、D0076で既出のとおり選定された4期が異なる会計年度(2024/3期3Q・FYと2025/3期1Q・2Q)の累計値混在であり、YoY成長率の計算Logic自体が未実装(値の推測補完はしていない) |
| Financial Quality | UNAVAILABLE | **今回実測**: Raw Local Snapshot(`financial_summary_7203.json`)にはBPS/ROE/TA(総資産)/Eq(純資産)/EqAR/CFO/CFI/CFF等のField自体は存在するが、`lib.fundamentals.normalize.parse_financial_summary_payload()`はP&L項目(sales/operating_profit/net_profit/eps/ordinary_profit)とそのCompany Forecastのみを`FundamentalMetric`化しており、これらはParse対象外(実Parser Capability Gap、単なるRaw Data不足ではない) |
| Guidance | PARTIAL | **今回実測**: Company Forecast(`sales_current_year_forecast`/`operating_profit_current_year_forecast`/`net_profit_current_year_forecast`/`eps_current_year_forecast`とその`next_year_forecast`版、`ActualOrForecast.COMPANY_FORECAST`で正しくLabel付け済み)は既に`parse_financial_summary_payload()`でParse済みだが、今回のKey Metric Set(Scope選択)には含めなかった。新規Parsing Codeは不要、Evidence Pool Scopeへの追加のみで済む |
| Valuation Multiple | SUPPORTED_BY_DATA | D0077 `LATEST_REPORTED_FY_PER`=7.2853 |
| Valuation Interpretation | UNAVAILABLE | Peer/Historical Baseline無し(上記参照) |
| Catalysts | OUT_OF_SCOPE | News/Disclosure Document Capabilityは`DEFAULT_ALLOWED_CAPABILITIES`に含まれず、7203向けの実Disclosure Documentも未取得 |
| Risks | UNAVAILABLE | 同上(Disclosure Document Content未取得) |
| Expectations / Priced-in(Consensus) | OUT_OF_SCOPE | Consensus/Analyst Estimates Adapter未実装(Phase5 v1 Scope外、既定で不使用) |

### Key Measurement: 次のResearch Quality制限要因

「実装が簡単だから」ではなく実Evidenceから判断した結果:

**最大のBottleneck = Valuation Interpretation(比較基準の不在)**。
D0077でValuation Multiple自体はSUPPORTED_BY_DATAになったが、その直後に
「高いか低いか判断できない」という壁に直接ぶつかった(今回のRoundで
実際に観測した制約)。このうち:

- **Historical Valuation Context(自社の過去Multiple推移)**: 既存
  `01_data/raw/local_snapshot_input/`(7203の2024年通期Bar・20件の
  開示)だけで、複数のas_of時点について既存`build_latest_reported_fy_
  per()`をそのまま繰り返し適用すれば計算できる(新規Provider・新規
  Parsing不要、Orchestrationのみ追加)——最もTractableな解消経路。
- **Peer Valuation Context**: Local Snapshotには他に6758/8056/3626の
  実データも存在するが、これらが7203と同業種の意味あるPeerかは未検証
  (`equities_master.json`のSector情報を今回確認していない)。Data存在
  ≠ 意味のあるPeer Setであるため、今回は弱いCandidateとして扱う。
- **Consensus/Analyst Expectations**: 完全に未取得、新規Provider統合
  相当(最も大きいGap、今回のScope外)。

### 副次的発見(今回実測、次Roundへの参考)

- **Guidance**: Data自体は既にParse済み・Label付け済み(新規Parsing
  Code不要)。Financial Qualityとは異なる種類のGapである(Wiring Gap
  であり、Parser Capability Gapではない)。
- **Financial Quality**: Raw Fieldは存在するが未Parseの実Parser
  Capability Gap(新しいField Mappingが必要、Guidanceより一段重い作業)。

この区別自体が今回のMeasurementの主要な成果の一つ。

### What Improved From D0076

D0076時点では「生Close PriceとFY実績EPSはほぼ手元にあるのに、Evidence
化されていないために計算できない」ことが唯一の明示Gapだった。D0077で
そのGapを解消し、本Round(D0078)で実際にResearchArtifactへ統合・実測
した結果、Evidence件数はFundamentals16+Positioning18のみ(D0076時点の
34件)からValuation1件を加えた35件へ増加。Confidence/Conclusionは意図
的に据え置き(INCONCLUSIVE/LOW、Evidence 1件増加だけを理由に昇格しない)。

### Good Company != Good Stock Check

Business/Earnings Fact(実績P&L)とValuation Fact(倍率そのもの)を
両方Evidence Poolへ含めたが、Bull/Base/Bear Caseのいずれにも「良い
企業」「良い株」の判断や、投資期待Returnについての言及を含めていない
ことを確認した(NarrativeはFactの列挙のみ、方向性のある結論を導いて
いない)。

### Code Change Policy(遵守確認)

Production Code変更なし。Read-only Scratch Scriptによる統合Acceptance
のみ(Repo外Scratchpadで実行、Repoへは追加していない)。実行上の
Semantic Defectは発見されなかった(「新しいResearch項目が足りない」は
Code Defectとして扱っていない、§10どおり)。

### Verification

Code変更が無いため、Targeted Smokeのみ実施
(`test_valuation_latest_reported_fy_per.py`13/13 PASS)。Full
Regression・`ruff`/`mypy`は本Roundでは再実行していない(Code変更無し、
D0071/D0074/D0076と同じ判断基準)。既知のWindows Hook/mypy Environment
Issueは本Roundでも未修正。H0001 Locked Testは実行していない。

### Persistence / Commit対象

Runtime ResearchArtifact(3件目、V1+V2両方)はLocal保持のまま
(`02_company_research/7203_Toyota_Motor/research_artifacts.jsonl`、
Commit対象外・既存2件は無変更)。Raw Snapshotも無変更・Commit対象外。
本RoundでCommitするのはこのDECISIONS.md追記(Doc-only)のみ。

### Do Not(§遵守確認)

Forward PER・PBR・Expectations Engineのいずれにも着手していない。
H0001 Locked Testの再実行もしていない。

## D0079 — Stage 3.5: Historical Valuation Context Real-Data Acceptance(D0078最大Bottleneckの検証、Measurement Only・Code変更なし)

D0078で確認された最大のResearch Bottleneck「Valuation Interpretation(比較
基準の不在)」について、既存7203 Local Snapshot(Price + Fundamentals)だけを
使い、D0077 `build_latest_reported_fy_per()`を2024年の複数PIT時点へ繰り返し
適用してHistorical Valuation Contextを構築できるかを実測した。新規Metric定義・
新規Provider・新規Parsingはいずれも追加していない(Read-only Scratch Script、
Repoへは未追加)。

### 実行方法

`scripts/stage3_1_research_artifact_7203.py`と同じLocal Snapshot Loading
パターンを再利用。2024年の各月について、実データのSession Date集合から
機械的に月末最終取引Sessionを選び(手書き日付なし)、`market_calendar.
session_close_at()`(ハードコードした15:00/15:30ではなく、2024-11-05の
取引時間延長制度変更を自動反映する既存関数)でas_ofを構築。各as_ofについて
`fundamentals_as_of(availability_semantics=MARKET_PUBLIC_AT)`でFY実績・連結
EPS Series(`series_id=7203|eps|CURRENT_FISCAL_YEAR|FY|CONSOLIDATED|IFRS`、
今回実測で確認: 7203はこのSeries以外にIFRS以外のFY実績連結EPS Seriesを持たず、
単一Series)を選定し、対応するMetric/Envelopeを取得した上で
`build_latest_reported_fy_per()`をそのまま呼び出した。Corporate Action Guard
用のPrice Payloadは、最古のGuard Window開始点(2023-03-31、Jan〜Apr 2024
AnchorのFY実績EPS基準期)をカバーするため2023-01-01〜2024-12-31を取得した。

### 実行結果(実データ、7203)

```
ANCHORS_ATTEMPTED=12
VALID_OBSERVATIONS=12
UNAVAILABLE_OBSERVATIONS=0
```

| as_of(月末Session Close) | price_date | price | FY実績EPS(連結) | EPS公表日 | PER |
|---|---|---|---|---|---|
| 2024-01-31 15:00 | 2024-01-31 | 3000.0 | 179.47(FY2023/3) | 2023-05-10 | 16.7159 |
| 2024-02-29 15:00 | 2024-02-29 | 3621.0 | 179.47(FY2023/3) | 2023-05-10 | 20.1761 |
| 2024-03-29 15:00 | 2024-03-29 | 3792.0 | 179.47(FY2023/3) | 2023-05-10 | 21.1289 |
| 2024-04-30 15:00 | 2024-04-30 | 3638.0 | 179.47(FY2023/3) | 2023-05-10 | 20.2708 |
| 2024-05-31 15:00 | 2024-05-31 | 3401.0 | 365.94(FY2024/3) | 2024-05-08 | 9.2939 |
| 2024-06-28 15:00 | 2024-06-28 | 3290.0 | 365.94(FY2024/3) | 2024-05-08 | 8.9905 |
| 2024-07-31 15:00 | 2024-07-31 | 2949.0 | 365.94(FY2024/3) | 2024-05-08 | 8.0587 |
| 2024-08-30 15:00 | 2024-08-30 | 2759.5 | 365.94(FY2024/3) | 2024-05-08 | 7.5409 |
| 2024-09-30 15:00 | 2024-09-30 | 2542.5 | 365.94(FY2024/3) | 2024-05-08 | 6.9479 |
| 2024-10-31 15:00 | 2024-10-31 | 2682.5 | 365.94(FY2024/3) | 2024-05-08 | 7.3304 |
| 2024-11-29 15:30 | 2024-11-29 | 2551.5 | 365.94(FY2024/3) | 2024-05-08 | 6.9725 |
| 2024-12-30 15:30 | 2024-12-30 | 3146.0 | 365.94(FY2024/3) | 2024-05-08 | 8.5970 |

`as_of`のTime部分が2024-11-05以降で自動的に15:00→15:30へ切り替わっている
ことを確認した(`session_close_at()`が制度変更を正しく反映、手書きTimeは
使っていない)。

Current Reference(D0077/D0078と同一as_of=2024-11-15 15:00 JST): `PER=
7.2853`(≈7.29x、D0077/D0078と完全一致、再計算しても同一値)。

統計(Valid 12点のみ):

```
HISTORICAL_MIN=6.9479
HISTORICAL_MEDIAN=8.7938
HISTORICAL_MAX=21.1289
CURRENT_PERCENTILE=16.7 (n=12、Current以下のHistorical Monthly Point割合)
```

「割安/割高」等の方向性判断はしていない。Percentileは12点のうち何点が
Current値以下かを示すFactとしてのみ記録する。

### PIT安全性 / Corporate Action

全12 Anchorで`published_at <= as_of`(Future Disclosure Leakage無し)、
`price session_close_at <= as_of`を満たすPrice Barのみ選定。Corporate Action
Guard(`detect_corporate_action_events_from_equity_bars()`、2023-01-01〜
2024-12-31のPrice Payload全体をScan)はEvent検出0件(D0077の2024単年結果と
一致)。全12 AnchorでGuardによる除外は発生していない
(`UNAVAILABLE_OBSERVATIONS=0`)。EPS Denominator選定は全期間`accounting_
standard=IFRS`で一貫しており、会計基準変更によるSeries分裂は発生していない
(実測で確認)。

### Sample Sufficiency(§8の実装確認)

**12点を「長期Historical Valuation」と誇張しない。** 今回のLocal Snapshotの
Price Bar Coverageは実測の結果`2024-01-04〜2024-12-30`(245 Session)のみで
あり、**2024年が取得可能な唯一の年**(2024年より前のPrice Barはこの
Local Snapshotに存在しない)。したがって2024年を超えてAnchorを増やすことは
今回のLocal Snapshotのままでは不可能(新規Fetchが必要、今回はScope外)。

さらに、12点のうちFY実績EPS Denominatorは実質2種類(Jan〜Apr: FY2023/3実績
179.47、May〜Dec: FY2024/3実績365.94)にしか分かれない。したがって12点は
独立した12個のValuation Regimeではなく、「1年間のPrice変動 × 2つの開示
Denominator」という限定的な構造を持つ。この点を明示せずに「12点のHistorical
Range」とだけ報告すると実態より豊富に見える誤解を招くため、明記する。

**HISTORICAL_CONTEXT_STATUS = HISTORICAL_CONTEXT_PARTIAL**(SUPPORTEDではなく
PARTIAL): 実データからPIT安全に計算できた点自体はUNAVAILABLE 0件で完全に
成功したが、Windowが単年かつDenominator Regimeが実質2種類のみのため、
Confidenceを機械的にSUPPORTEDへ引き上げない。

### Peer Valuationの実行可能性(D0078の"弱いCandidate"を実測で検証)

D0078では「Local Snapshotに他に6758/8056/3626が存在するが、7203と同業種の
意味あるPeerかは未検証」と留保していた。今回`01_data/raw/local_snapshot_
input/equities_master.json`のSector Code(S17=17-Sector、S33=33-Sector)を
実データで確認した結果:

| Code | S17 | S33 |
|---|---|---|
| 7203(トヨタ自動車) | 6 | 3700 |
| 6758 | 9 | 3650 |
| 8056 | 10 | 5250 |
| 3626 | 10 | 5250 |

**7203と同一S17/S33を持つ銘柄は残り3件中0件**(全て異なるSector)。したがって
既存Local SnapshotだけではPeer Valuationは構築できないことを実測で確定した
(D0078時点の「未検証の弱いCandidate」を「検証済みかつ現状データでは不成立」
へ更新)。新しいPeer Universe取得は新規Provider/新規Fetch相当のためScope外。

### ResearchArtifact統合(§9の判断)

今回はMeasurementのみ。既存`ART_STAGE3_4_7203_20241115_A_VALUATION_V2`への
Historical Context統合は行っていない。Historical Contextを再利用可能な
Evidence/Derived Factとして正式導入する場合、最小実装候補は「複数as_ofに
対する`build_latest_reported_fy_per()`のOrchestration Wrapper + 統計Summary
のEvidence化」であり、新しいCore Metric定義・新しいCorporate Action Logicは
不要と判断できる(が、本Roundでは実装しない、§9の指示通り)。

### 次のResearch Bottleneck再評価(実測に基づく)

D0078の3候補のうち2つが今回のRoundで実測により評価が変わった:

- **Longer Historical Valuation History**: 実測の結果、既存Local Snapshotの
  Price Coverageが2024年単年のみであることが判明し、**現状データでは拡張
  不可**(新規Fetch必須、今回Scope外)。D0078時点で最もTractableと見積もって
  いたが、実際には既存データの限界に即座に到達した。
- **Peer Valuation Context**: 上記の通りSector Code実測により**既存4銘柄では
  0/3が同業種、構築不可**と確定。
- **Consensus/Analyst Expectations**: 未着手(既存判断を維持、最大の新規実装
  Gap)。

したがって、既存Local Snapshotの範囲内で新規Provider無しに前進可能な
Research項目は、D0078で副次的に確認された次の2つに絞られる:

| 項目 | 種別 | 今回の判断 |
|---|---|---|
| Financial Quality(BPS/ROE/TA/Eq/CFO/CFI/CFF) | Parser Capability Gap(Raw Fieldは存在、未Parse) | **次点候補として推奨** |
| Guidance(Company Forecast) | Wiring Gap(Parse済み、Evidence Pool Scope未追加) | 実装コストは最小だが、Valuation Interpretation自体への寄与は間接的 |

**推奨: Financial Quality**。Historical/Peerの両方の比較基準構築が今回の
実測で行き止まりになったため、「Valuation Multiple単体をどう解釈するか」
という問いには、比較基準ではなく企業の財務健全性という別軸(高いか低いかの
判断ではなく、低い倍率が財務的な脆弱性の反映なのか単なる市場評価のズレ
なのかを区別する材料)からアプローチする以外に、既存Local Snapshotで
Tractableな経路が残っていない。実装が最小だからではなく、Historical/Peer
両方が実測でDead Endになったという消去法の結果として選定した。

### Code Change Policy(§13遵守確認)

Production Code変更なし。Read-only Scratch Script
(`stage3_5_historical_valuation_context_7203.py`、Repo外Scratchpadで実行、
Repoへは追加していない)による測定のみ。「2024年より前のPrice Barが無い」
「Peer候補3件が0/3で同業種不一致」はいずれもCode Defectではなくデータの
限界として記録する(§13どおり)。

### Verification

Code変更が無いため、Targeted Smokeのみ実施
(`test_valuation_latest_reported_fy_per.py`13/13 PASS)。Full Regression・
`ruff`/`mypy`は本Roundでは再実行していない(既存判断基準を継続)。H0001
Locked Testは実行していない。

### Persistence / Commit対象

`02_company_research/7203_Toyota_Motor/`・Raw Snapshotはいずれも今回無変更・
Commit対象外。Historical Context Scratch Outputも長期保存Policy未決定のため
Repoへコミットしない(Repo外Scratchpadに保持)。本RoundでCommitするのは
このDECISIONS.md追記(Doc-only)のみ。

### Do Not(§遵守確認)

Forward PER・PBR・Peer Selection・Consensus・Expectations Engine・DCF・
target price・BUY/SELL・Decision Engine・Portfolio Engine・新規Providerの
いずれにも着手していない。D0057 General Fix・H0001 Locked Testの再実行も
していない。

## D0080 — Stage 3.6: Cash Flow Financial Quality v1(CFO/CFI/CFFのみ、Codex Financial Quality Readiness AuditでREADY_WITH_GUARDSと判定された最小Slice)

D0079後のFinancial Quality Readiness Auditで示された最小Slice(CFO/CFI/CFF)
のみを既存Fundamentals A-Pathへ追加した。TA/Eq/ShEq/EqAR/BPS/ROE(Stock/
Point-in-Time系指標)は`PeriodBasis.POINT_IN_TIME`が未実装のため今回は
追加しない(意味論上のGapを埋めずに追加すると誤った累計/時点の混同を招く)。

### Metric定義(§1-3)

3つのみ追加: `cash_flow_from_operations`(CFO)・`cash_flow_from_investing`
(CFI)・`cash_flow_from_financing`(CFF)。いずれも`ActualOrForecast.ACTUAL`・
`FiscalYearTarget.CURRENT_FISCAL_YEAR`・`ConsolidationScope.CONSOLIDATED`・
`PeriodBasis.CUMULATIVE`(既存Sales/OP/NP等と同じ累計Flow、2Q値を2Q単独へ
Derivationしない)。`lib/fundamentals/normalize.py`の`_METRIC_FIELD_MAP`へ
3エントリ追加のみ(既存Mapping・既存Metric Type名との衝突無し)。

**実データで確認**: 7203 Local Snapshot(全20件のDisclosure)全件でCFO/CFI/
CFFフィールドが実在し、`CurPerSt`が常にFY開始日(1Q/2Q/3Qいずれも)である
ことを実測で確認した(2Qの`CurPerSt`が2024-04-01であり、Q2単独開始日
2024-07-01ではないことをTestで明示的に確認、2Q値をQ2 standalone値と誤解釈
しないことの裏付け)。CFIは全期間で負値、CFFは正負混在(実データで負値・
0の双方が有効なDecimalとして扱われることを確認)。

### Evidence Converter(§4-6)

既存`source_version_to_evidence_market_public_at()`(P&L用、`SourceVersion`
のみを引数に取り、series_id文字列以外にperiod_start/period_endを保持
しない)は変更していない。新規`financial_quality_metric_to_evidence_
market_public_at()`(`lib/fundamentals/evidence.py`)を追加し、`SourceVersion`
に加えて対応する`FundamentalMetric`/`DisclosureEnvelope`を受け取ることで、
`content`へperiod_start/period_end/period_type/period_basis/
consolidation_scope/accounting_standardを型付きFieldから直接埋め込む
(series_id文字列のfree-form parseはしていない)。`source_type=
MARKET_PUBLIC_AT_SOURCE_TYPE`・`available_at=version.published_at`は
既存A系統と完全に同一のPIT Semanticsを再利用しており、`build_research_
artifact()`のA/B混在Guard(`source.source_type`ベース)をそのまま通過する
ことをTestで確認した。Unit/Currencyは`FundamentalMetric.currency`/`.unit`
が確認できない限り`UNIT_STATUS_UNVERIFIED`("UNVERIFIED"、"JPY"/"yen"/"円"
等の推測は一切していない)。Defense-in-depthとして`metric.metric_id !=
version.source_version_id`・`metric.envelope_id != envelope.envelope_id`
はfail closedで`ValueError`にする(既存`build_latest_reported_fy_per()`と
同じ設計方針)。

### Interpretation Boundary(§7の実装確認)

Evidence Contentは常に「CFO=Xとして開示された」というFACT文言のみで、
「healthy」「strong」「良い」「健全」等の解釈語は一切含めていない(禁止語
Scanで確認)。符号(正負)自体は単なるDecimal値として保持するのみで、
これ単体からResearch Conclusionを導いていない。

### 実データ受け入れ(§10、7203、as_of=2024-11-15 15:00 JST)

`fundamentals_as_of(availability_semantics=MARKET_PUBLIC_AT)`でas_of時点の
最新CFO/CFI/CFFを確認(hard-code無し、Local Snapshotから読み取り):

| metric | value | period_start | period_end | published_at |
|---|---|---|---|---|
| cash_flow_from_operations | 1817177000000 | 2024-04-01 | 2024-09-30 | 2024-11-06 13:55 JST |
| cash_flow_from_investing | -3085752000000 | 2024-04-01 | 2024-09-30 | 2024-11-06 13:55 JST |
| cash_flow_from_financing | -289752000000 | 2024-04-01 | 2024-09-30 | 2024-11-06 13:55 JST |

想定通り、2024-11-06公表のFY2025 2Q Disclosureがas_of時点で利用可能な最新
2Q累計Cash Flowとして選定された。

### Stage 3.1/ResearchArtifact統合実測(§11、Read-only Scratch、Repo未追加)

A系統Key Metric SetへCFO/CFI/CFFを追加し(既存P&L 5 Metric Typeは無変更)、
`build_research_artifact()`経由で実測:

| 項目 | 件数 |
|---|---|
| Fundamentals series評価対象(P&L 16 + Cash Flow 12) | 28 |
| Fundamentals A系統Evidence usable | 28 |
| うちCash Flow(CFO/CFI/CFF、1Q/2Q/3Q/FY各1件ずつ選定) | 12 |
| Positioning usable | 18 |
| **Total Artifact Evidence** | **46** |

Cash Flowが12件なのは、既存P&L Metric(Sales/OP等)と同じく、A系統が
period_type(1Q/2Q/3Q/FY)ごとに独立したSeriesとしてas_of時点の最新値を
選定する既存挙動(D0075)をそのまま踏襲した結果であり、CFO/CFI/CFFの
3 Metric × 4 Period Type = 12(新しいSelection Logicは追加していない)。
既存P&L 16件は無変更。Valuation Evidence(D0077)は今回のScratch Scriptへは
含めていない(Scope外、Cash Flow単体の測定に限定)。

### Financial Quality再評価(§12)

**Cash Flow Coverage = SUPPORTED_BY_DATA**(CFO/CFI/CFFがas_of時点で
PIT安全に取得できることを実データで確認)。ただし**Overall Financial
Quality = PARTIAL**(Balance Sheet/ROE/BPS等のStock系指標は未実装のため、
Cash Flowの符号だけで企業のFinancial Qualityを「良い/悪い」と判断しない、
今回もそのような判断は一切していない)。

### Source Vintage / Confidence(§16)

D0075 Source Vintage Guard(UNVERIFIED)を継続。Cash Flow Evidence追加を
理由に`data_confidence`/`research_confidence`を自動昇格しない。

### Do Not(§13遵守確認)

`PeriodBasis.POINT_IN_TIME`・TA・Eq・ShEq・EqAR・BPS・ROE・Forward PER・
PBR・Peer・Historical Valuation extension・Guidance wiring・Consensus・
Expectations・News・Disclosure・Decision Engine・Portfolio Engine・D0057
General Fix・新規Provider・H0001 Locked Testのいずれにも着手していない。

### Tests(§14)

新規: `13_tests/test_fundamentals_financial_quality_evidence.py`(9件)、
`13_tests/test_fundamentals_normalize.py`へCash Flow専用13件追加、
`13_tests/test_research_artifact.py`へA/B混在Guard確認2件追加(計24件
新規)。Fixture(`financial_summary_v2.json`)は既存行へCFO/CFI/CFF追加+
1Q/2Q(FY開始日基準のPeriod境界確認用)2行追加(既存行は削除・変更なし)。

### Verification(§15)

- Syntax/Compile: 全対象ファイルOK(`ast.parse`)。
- Targeted(新規24件): 全PASS。
- Relevant(`-k "fundamental or research_artifact or catalog or
  evidence"`): 319/319 PASS。
- Full Regression(`13_tests/`): 1042/1043 PASS。唯一の失敗は
  `test_protected_path_hook.py::test_hook_warns_on_protected_screening_
  tool_paths`で、D0074/D0075/D0077と同一の既知Windows Hook Environment
  Issue(今回のScopeと無関係、修正していない)。
- `ruff check`: 対象ファイル全てPASS。
- `ruff format --check`: 初回2ファイルで長い行/未整形を検出、`ruff format`
  で整形して解消(内容の変更なし)。
- `mypy`(`lib/fundamentals/normalize.py`・`lib/fundamentals/evidence.py`):
  Success、0 issues。Test File側はD0077と同一の既知Windows/numpy/Python
  3.14 Environment Issue(`numpy/__init__.pyi`のPython 3.12+専用構文)が
  Pristine HEADの既存Testファイルでも再現するため`QUALITY_GATE_ENV_
  BLOCKED`として記録、修正していない。H0001 Locked Testは実行していない。

### Persistence / Commit対象(§18)

`lib/fundamentals/normalize.py`・`lib/fundamentals/evidence.py`・
`13_tests/test_fundamentals_normalize.py`(既存へ追記)・
`13_tests/test_fundamentals_financial_quality_evidence.py`(新規)・
`13_tests/test_research_artifact.py`(既存へ追記)・
`13_tests/fixtures/financial_summary_v2.json`(既存へ追記)・このDECISIONS.md
追記をCommit対象とする。Raw Snapshot・`02_company_research/7203_Toyota_
Motor/`(今回無変更)はいずれもCommit対象外。Historical Valuation Context
関連(D0079)は今回のScope外、無変更。

## D0081 — Stage 3.7: Balance Sheet Point-in-Time v1(TA/ShEq/EqARのみ、Codex Stock Metric / Point-in-Time Semantics AuditでREADY_WITH_GUARDSと判定された最小Set)

D0080 Cash Flow Financial Quality v1の次Sliceとして、Balance Sheet系Fact
(TA/ShEq/EqAR)をPIT-safeに追加した。BPS/Eq/ROE/PBRは実装していない。

### Architecture Decision(§1)

`lib/fundamentals/model.py`の`PeriodBasis`へ`POINT_IN_TIME = "POINT_IN_TIME"`
を追加した(既存`CUMULATIVE`/`STANDALONE`の値は無変更、`{member.value for
member in PeriodBasis} == {"CUMULATIVE", "STANDALONE", "POINT_IN_TIME"}`を
Testで確認)。新しい`MetricNature` enum等は作っていない。

### Explicit PeriodBasis Mapping(§2)

`_METRIC_FIELD_MAP`の型を`tuple[str, ActualOrForecast, FiscalYearTarget,
ConsolidationScope]`から`tuple[str, ActualOrForecast, FiscalYearTarget,
ConsolidationScope, PeriodBasis]`へ変更し、全23エントリ(既存20 + 新規3)が
PeriodBasisを明示するようにした。Normalizer末尾の暗黙`period_basis=
PeriodBasis.CUMULATIVE`一律設定は廃止し、各Descriptorの値をそのまま使う
方式へ変更した。既存P&L/EPS/Forecast/Cash Flow(20エントリ)は意味を
再設計せず、全て明示的に`CUMULATIVE`を指定(既存挙動を完全維持)。新規
Stock Metric(3エントリ)のみ`POINT_IN_TIME`。`_METRIC_FIELD_MAP`の全
Descriptorが5要素Tupleであることを構造Testで確認した(暗黙defaultが
残っていないことの確認)。

### Metric追加(§3-4)

3つのみ: `total_assets`(TA)・`provider_reported_sheq`(ShEq)・
`provider_reported_eqar`(EqAR)。ShEq/EqARの正式Provider長名称が未確認の
ため、`provider_reported_`接頭辞で意味を過剰確定しない中立的な名称を採用
(`shareholders_equity`等の確定的な名称は使わない)。Raw Payloadに別Field
`Eq`が実在し値がShEqと異なることを実データで確認したため、統合していない。
全て`ActualOrForecast.ACTUAL`・`FiscalYearTarget.CURRENT_FISCAL_YEAR`・
`ConsolidationScope.CONSOLIDATED`・`PeriodBasis.POINT_IN_TIME`。

### Stock Period Semantics(§5)

Stock MetricのPeriodType(1Q/2Q/3Q/FY)は「どのDisclosure cadenceで報告
されたSnapshotか」を表すのみで、その期間を累積した値という意味ではない
ことをTestで明示的に確認した(`current_period_start`を値の期間開始として
扱わない)。

### Evidence Converter(§6-7)

D0080の`financial_quality_metric_to_evidence_market_public_at()`を再利用し、
`metric.period_basis`でTyped Branchするよう拡張した:
`CUMULATIVE`(Cash Flow等)は`period=start..end`を含む既存Content書式を
Byte-Equivalentに維持(既存`test_fundamentals_financial_quality_evidence.py`
のCash Flow系Testが無変更でPASSすることを確認)。`POINT_IN_TIME`(Stock)は
`period_start`を表示せず、代わりに`value_date=current_period_end`を明示。
それ以外の`PeriodBasis`(将来の`STANDALONE`等)は暗黙のContent生成をせず
`ValueError`でfail closed(Test確認済み)。Unit/Currencyは引き続き
`UNIT_STATUS_UNVERIFIED`("JPY"/"yen"/"円"の推測は一切していない)。

### TA/ShEq/EqAR(§8-10)

いずれもProvider供給のRaw Fieldをそのまま使い、Labで再計算・上書きしない。
実データ(7203、全20件のDisclosure)でTA/ShEq/EqARが全件に実在すること、
`EqAR ≈ ShEq/TA`が丸め誤差0.001未満で整合すること(2024-11-06 2Q:
34368513000000/89169296000000≈0.3855 vs Provider EqAR=0.385)を確認した
うえで、Provider供給のEqAR自体(raw_value="0.385")がそのままMetric.valueと
して保持され、ShEq/TAの計算結果で上書きされていないことをTestで確認した
(Validation目的の確認に限定、Primary ValueはRaw provider EqAR)。0.385は
Percentage表示("38.5%")等へ変換せず、Raw Decimal Representationのまま
保持している。

### 実データ受け入れ(§13、7203、as_of=2024-11-15 15:00 JST)

`fundamentals_as_of(availability_semantics=MARKET_PUBLIC_AT)`でas_of時点の
最新TA/ShEq/EqAR(2Q cadence)を確認(hard-code無し、Local Snapshotから
読み取り):

| metric | source_field | value | value_date | period_type | published_at |
|---|---|---|---|---|---|
| total_assets | TA | 89169296000000 | 2024-09-30 | 2Q | 2024-11-06 13:55 JST |
| provider_reported_sheq | ShEq | 34368513000000 | 2024-09-30 | 2Q | 2024-11-06 13:55 JST |
| provider_reported_eqar | EqAR | 0.385 | 2024-09-30 | 2Q | 2024-11-06 13:55 JST |

想定通り、2024-11-06公表のFY2025 2Q Disclosureがas_of時点で利用可能な最新
2Q Balance Sheet Snapshotとして選定された。

### 異なるPeriodTypeのSnapshot共存(§12)

TA/ShEq/EqARそれぞれについて、1Q/2Q/3Q/FYのas-of-latest Evidenceが同時に
存在することを実測で確認した(1Q=2024-06-30、2Q=2024-09-30、3Q=
2023-12-31[まだFY2025 3Qが未開示のため]、FY=2024-03-31)。これはPIT Leak
ではなく既存Series Key(PeriodType込み)の設計どおりの挙動。`max(value_date)
=2024-09-30`が現在の最新Snapshotであることをmeasurementとして報告したのみ
で、新しい「最新Balance Sheet Selector」はProductionへ追加していない。

### Stage 3.1/ResearchArtifact統合実測(§14、Read-only Scratch、Repo未追加)

A系統Key Metric SetへTA/ShEq/EqARを追加し(既存P&L/Cash Flow Evidenceは
無変更)、`build_research_artifact()`経由で実測:

| 項目 | 件数 |
|---|---|
| Fundamentals series評価対象(P&L 16 + Cash Flow 12 + Balance Sheet 12) | 40 |
| Fundamentals A系統Evidence usable | 40 |
| うちCash Flow(D0080から無変更) | 12 |
| うちBalance Sheet(TA/ShEq/EqAR、1Q/2Q/3Q/FY各1件ずつ) | 12 |
| Positioning usable | 18 |
| **Total Artifact Evidence** | **58** |

### Financial Quality再評価(§15)

**Cash Flow Coverage = SUPPORTED_BY_DATA**(D0080から変わらず)。
**Balance Sheet Coverage = SUPPORTED_BY_DATA**(TA/ShEq/EqARがas_of時点で
PIT安全に取得できることを実データで確認)。**Overall Financial Quality =
PARTIAL**(BPS/ROE/PBR/Debt Metrics等の派生比率が未実装のため。TA/ShEq/
EqARの値だけから健全性・危険性の判断はしていない)。

### Interpretation Boundary(§16)

Evidence Content・DECISIONS本文いずれにも「healthy/unhealthy/strong/weak/
safe/risky/good/bad/健全/脆弱/安全/危険/良い/悪い/undervalued/overvalued/
cheap/expensive/割安/割高」等の解釈語を含めていない(禁止語Scanで確認)。

### Do Not(§20遵守確認)

BPS・Eq・ROE・PBR・Forward PER・Guidance wiring・Consensus・
Expectations・Peer・新規Historical Fetch・新規Provider・`MetricNature`
enum・Latest Balance Sheet Engine・Decision Engine・Portfolio Engine・
D0057 General Fix・H0001 Locked Testのいずれにも着手していない。

### Migration / Regression Safety(§19)

`lib/`全体を`grep`し、`PeriodBasis`を参照する箇所が`lib/fundamentals/
model.py`/`lib/fundamentals/normalize.py`以外に存在しない(Exhaustive
Match/Set Check相当のコードが無い)ことを確認したうえでEnum追加を行った。
既存`CUMULATIVE`/`STANDALONE`のTest・値は全てPASSしたまま。

### Tests(§17-18)

新規/置換: `test_fundamentals_model.py`へPeriodBasis後方互換Test2件、
`test_fundamentals_normalize.py`の旧`test_period_basis_is_always_
cumulative_never_derived_standalone`を「Flow=CUMULATIVE/Stock=
POINT_IN_TIME/STANDALONE自動生成なし」の3Test+構造Test1件へ置換し、
Stock Metric専用Test8件を追加、`test_fundamentals_financial_quality_
evidence.py`へPOINT_IN_TIME系Test7件(Content分岐・Unit/Currency・A-path
Tag・Future Disclosure除外・UNKNOWN published_at拒否・Future Revision
非漏洩・未対応PeriodBasisのFail Closed)を追加、`test_research_artifact.py`
のA/B混在Guard Testを拡張しStock Evidenceも同一Poolへ混在できることを
確認(計41件新規/置換)。Fixture(`financial_summary_v2.json`)は既存行へ
TA/ShEq/EqAR追加(FY/1Q/2Q)+ Zero/Negative値確認用2Field追加(既存Assertion
に影響する変更なし)。

### Verification(§21)

- Syntax/Compile: 全対象ファイルOK。
- Targeted(新規/置換41件): 全PASS。
- Relevant(`-k "fundamental or research_artifact or catalog or
  evidence"`): 339/339 PASS。
- Full Regression(`13_tests/`): 1062/1063 PASS。唯一の失敗は
  `test_protected_path_hook.py::test_hook_warns_on_protected_screening_
  tool_paths`で、D0074/D0075/D0077/D0080と同一の既知Windows Hook
  Environment Issue(今回のScopeと無関係、修正していない)。
- `ruff check`: 対象ファイル全てPASS。
- `ruff format --check`: 対象ファイル全てPASS(追加整形不要)。
- `mypy`(`lib/fundamentals/model.py`・`normalize.py`・`evidence.py`):
  Success、0 issues。Test File側はD0080と同一の既知Windows/numpy/Python
  3.14 Environment Issueが再現するため`QUALITY_GATE_ENV_BLOCKED`として
  記録、修正していない。H0001 Locked Testは実行していない。

### Source Vintage / Confidence(§22)

D0075 Source Vintage Guard(UNVERIFIED)を継続。Balance Sheet Evidence
追加を理由に`data_confidence`/`research_confidence`を自動昇格しない。

### Persistence / Commit対象(§24)

`lib/fundamentals/model.py`・`normalize.py`・`evidence.py`・
`13_tests/test_fundamentals_model.py`・`test_fundamentals_normalize.py`
(既存へ追記)・`test_fundamentals_financial_quality_evidence.py`(既存へ
追記)・`test_research_artifact.py`(既存へ追記)・`13_tests/fixtures/
financial_summary_v2.json`(既存へ追記)・このDECISIONS.md追記をCommit
対象とする。Raw Snapshot・`02_company_research/7203_Toyota_Motor/`(今回
無変更)はいずれもCommit対象外。

## D0082 — Stage 3.8: Financial Quality Integrated Research Acceptance(D0080 Cash Flow + D0081 Balance Sheet + D0077 ValuationをReal ResearchArtifactへ統合、Measurement Only・Code変更なし)

D0080(Cash Flow)とD0081(Balance Sheet)を、既存P&L(D0075)・Positioning・
Valuation(D0077)と1つの実ResearchArtifactへ統合し、次のResearch Quality
Bottleneckを実測した。**新機能は追加していない、Code欠陥も発見されな
かったため無変更(Read-only Scratch Script、Repoへは追加していない)。**

D0081実装ログのDECISIONS.md D0081節をRead-onlyで確認したが、重複段落は
存在しなかった(Edit Tool呼び出し表示上の重複はTool UIの差分プレビューに
起因するもので、実際のCommit済みMarkdownには反映されていなかった)。
Doc-only Cleanupは不要と判断し、何も変更していない。

### 実行結果(7203、as_of=2024-11-15 15:00 JST、既存Local Snapshotのみ)

| Evidence種別 | usable件数 |
|---|---|
| P&L(A系統、sales/OP/NP/EPS等) | 16 |
| Cash Flow(CFO/CFI/CFF、D0080) | 12 |
| Balance Sheet(TA/ShEq/EqAR、D0081) | 12 |
| Positioning(price-derived) | 18 |
| Valuation(LATEST_REPORTED_FY_PER、D0077) | 1 |
| **Total** | **59** |

`artifact_id=ART_STAGE3_8_7203_20241115_A_INTEGRATED_V1`(`build_research_
artifact()`経由、直接構築はしていない、Local登録はしていない)。
`VALUATION_MULTIPLE=7.2853`(D0077/D0078/D0079と完全一致)。
`data_confidence=LOW`/`evidence_confidence=MEDIUM`/`research_confidence=
LOW`/`conclusion=INCONCLUSIVE`(Evidence件数増加を理由に機械的昇格していない)。

### Latest Balance Sheet Snapshot(§5)

`max(value_date)`をMeasurementとして報告: TA/ShEq/EqARのうち最新のvalue_
dateは`2024-09-30`(2Q cadence、published_at=2024-11-06 13:55 JST)。1Q
(2024-06-30)・3Q(2023-12-31、FY2025 3Q未開示のため)・FY(2024-03-31)の
Evidenceも同時に存在するが、いずれも「Current Balance Sheet」と呼んで
いない。新しいSelector EngineはProductionへ追加していない。

### Research Usefulness再評価(実Evidenceに基づく)

| 項目 | 分類 | 根拠 |
|---|---|---|
| Business / Earnings | SUPPORTED_BY_DATA | P&L 16件(sales/OP/NP/EPS等の実績値) |
| Growth | PARTIAL | D0076/D0078から不変(異なる会計年度の累計値混在、YoY計算未実装) |
| Cash Flow Coverage | SUPPORTED_BY_DATA | CFO/CFI/CFF 12件、1Q/2Q/3Q/FY全Cadence確認 |
| Balance Sheet Coverage | SUPPORTED_BY_DATA | TA/ShEq/EqAR 12件、同上 |
| Overall Financial Quality | PARTIAL | BPS/ROE/PBR/Debt Metrics未実装のため、Cash Flow+Balance Sheetが揃っても総合判断はできない |
| Guidance | PARTIAL(不変) | 今回実測: 15series中15件がas_of時点で公表済み(Parser Gapではなく引き続きWiring Gap、Evidence Poolへは今回も追加せず) |
| Valuation Multiple | SUPPORTED_BY_DATA | LATEST_REPORTED_FY_PER=7.2853 |
| Valuation Interpretation | UNAVAILABLE | D0079測定済み: Historical Context=PARTIAL(単年・実質2 Regime)、Peer=構築不可(Sector不一致0/3) |
| Catalysts | OUT_OF_SCOPE | Disclosure Document Capability未取得(DEFAULT_ALLOWED_CAPABILITIES外) |
| Risks | UNAVAILABLE | 同上 |
| Expectations / Priced-in(Consensus) | OUT_OF_SCOPE | Adapter未実装 |

### Financial Quality Boundary(§8遵守確認)

Evidence Content・Narrative・DECISIONS本文いずれにも「healthy/unhealthy/
strong/weak/safe/risky/good/bad/健全/脆弱/安全/危険/良い/悪い/
undervalued/overvalued/cheap/expensive/割安/割高/BUY/SELL」を含めていない
ことを機械的Scanで確認した(EqAR=0.385等のRatio自体はFactとして保持する
のみ)。**このRound中に1件、Narrative草稿に「財務健全性」という表現を
書いてしまい(「健全」を部分文字列として含む)、機械的Scanで検出した。**
D0078のV1→V2訂正(「割安/割高」がたとえ否定文でも文字列として残ること
自体を避ける)と同じ原則に従い、Scratch Script内で「個々の値の大小・
符号だけから、企業や株価の水準についての方向性のある判断はしない」へ
言い換えて再Scanし、0件であることを確認した(この訂正はScratch Script内
のみ、Repoへの影響なし)。

### BPS再評価(§9)

**今回の実測で新たに確認**: `BPS`は`TA`/`ShEq`/`EqAR`と同じくProvider
供給のRaw Fieldとして存在するが、**FY Disclosureでのみ値を持ち、1Q/2Q/3Q
では空文字列**(実データで確認、`ROE`も同じFY限定Pattern)。したがって
BPSを追加しても、as_of=2024-11-15時点で得られる最新値は2024-05-08公表の
FY2024/3実績(半年以上前)に留まり、既存TA/ShEq/EqAR(2024-11-06公表、
2024-09-30時点)より鮮度が劣る。実装自体はTA/ShEq/EqARと完全に同一Pattern
(新規Architecture不要)だが、**Research Quality全体への追加寄与は小さい**
(既にSUPPORTED_BY_DATAのBalance Sheet Coverage軸を補強するのみで、新しい
Research軸を開かない上、鮮度の面ではむしろ既存Evidenceより劣る)。

### Guidance再評価(§10)

D0078の判定(Parser Gapではなく Wiring Gap)を今回Actual Repoで再確認:
`sales_current_year_forecast`/`operating_profit_current_year_forecast`/
`net_profit_current_year_forecast`/`eps_current_year_forecast`(Next-Year
Forecast含む)は評価対象15 series中15件全てがas_of時点で公表済みと確認
できた(直近: 2024-11-06公表のCurrent Year Forecast、Sales=46兆円/OP=
4.3兆円/NP=3.57兆円/EPS=268.77、いずれもLocal Snapshotから読み取り、
hard-code無し)。Guidanceは四半期ごとに更新される(BPS/ROEのFY限定Pattern
とは異なる)。今回もEvidence Poolへは追加していない(§10の指示どおり、
評価のみ)。

### 次のBottleneck判断(§11、実装容易性のみで決めない)

3軸(Research Qualityへの寄与 × 現在のData Surface × Semantic Safety)で
評価:

- **BPS/ROE**: Data Surface即座に利用可能(Architecture上TA/ShEq/EqARと
  同一)だが、既にSUPPORTED_BY_DATAのBalance Sheet軸を補強するのみで
  新しいResearch軸を開かない、かつFY限定Cadenceのため鮮度面で既存
  Evidenceに劣る(今回実測で判明)。
- **Guidance Wiring**: Data Surface即座に利用可能(15/15件確認済み、
  Parser Gapなし)。既存Actual実績とは異なる「会社自身の将来見通し」
  という**新しいResearch軸**を開く。四半期更新のためBPS/ROEより鮮度が
  高い。Semantic Safetyも既存`ActualOrForecast.COMPANY_FORECAST`
  Labelingで担保済み(ルートCLAUDE.md規約1「予想値には必ずラベルと出典日」
  にも合致)。
- **Historical/Peer Valuation拡張**: D0079で既にData Surface側がBlocked
  と確定(Price Snapshotが2024年単年のみ、既存4銘柄はSector不一致)。
  新規Fetch必須のため今回Scope外(§18 Do Not)。
- **Disclosure Content(EDINET/TDnet)**: Catalysts/Risks軸を完全に開く
  大きなResearch Quality寄与があるが、新しいDocument取得経路が必要で
  Wiringより重い実装。
- **Consensus/Expectations**: 最大のGapだが、Expectations Engine相当の
  新規実装が必要(§18 Do Not)。
- **Source Vintage Reliability**: J-Quants公式仕様への疎通不能という
  Session固有の制約(D0043以来継続)によりCode変更では解消できない。

**推奨 = Guidance Wiring**。実装容易性(BPS/Guidanceは同程度に軽い)では
決めず、(1) BPSは既存軸の補強に留まり鮮度面でも劣る、(2) Guidanceは
新しいResearch軸を開き鮮度も高い、という実測結果の差で選定した。

### Good Company != Good Stock Check(§12)

P&L・Cash Flow・Balance Sheet・Valuation Multiple全てが揃っても、Bull/
Base/Bear Caseのいずれにも投資期待Return・BUY/SELL判断は含めていない
ことを確認した(Narrativeは統合されたFactの列挙のみ)。

### Confidence(§13)

Evidence件数が35(D0078)→59(今回)へ増加したが、`data_confidence`/
`research_confidence`は自動昇格していない(LOW据え置き)。Source Vintage
Completenessは引き続きUNVERIFIED。

### Code Change Policy(§14)

Production Code変更なし。Read-only Scratch Script
(`stage3_8_integrated_acceptance_7203.py`、Repo外Scratchpadで実行)による
統合Measurementのみ。実行上のSemantic Defectは発見されなかった。

### Verification(§15)

Code変更が無いため、Targeted Smokeのみ実施: `test_fundamentals_financial_
quality_evidence.py`(16件)・`test_valuation_latest_reported_fy_per.py`
(13件)・`test_research_artifact.py`(24件)、計53件全てPASS。Full
Regression・`ruff`/`mypy`は本Roundでは再実行していない(Code変更無し、
D0071/D0074/D0076/D0078/D0079と同じ判断基準)。H0001 Locked Testは実行
していない。

### Persistence / Commit対象(§16)

Runtime ResearchArtifact(`ART_STAGE3_8_7203_20241115_A_INTEGRATED_V1`)は
Local Registryへ記録していない(Scratch Script内でのMeasurementのみ、
`02_company_research/7203_Toyota_Motor/`は今回無変更)。Raw Snapshotも
無変更。本RoundでCommitするのはこのDECISIONS.md追記(Doc-only)のみ。

### Do Not(§18遵守確認)

BPS実装・ROE・PBR・Guidance実装・Forward PER・Consensus・Expectations
Engine・Peer・新規Historical Fetch・新規Provider・Decision Engine・
Portfolio Engine・D0057 General Fixのいずれにも着手していない。H0001
Locked Testの再実行もしていない。

## D0083 — Stage 3.9: Company Guidance Wiring v1(Current Fiscal Year Company Forecastのみ、D0082で最大の次候補と実測されたGuidance WiringをEvidence Poolへ接続)

D0082で実測された次候補(Guidance Wiring)を最小実装した。既にNormalizer
でParse済みの会社予想Metric(sales/operating_profit/net_profit/eps、
current_year_forecastのみ)を、明示的に`COMPANY_FORECAST`とLabelした
PIT-safe Evidenceとしてはじめて`ResearchArtifact`へ接続した。Next-Year
Forecast・Forward PERはいずれも今回実装していない。

### Critical Forecast Semantics(§2の実装確認)

`lib/fundamentals/evidence.py`へ新規`guidance_metric_to_evidence_market_
public_at()`を追加した。D0080/D0081の`financial_quality_metric_to_
evidence_market_public_at()`はそのまま流用していない(CUMULATIVE Branchの
`period=current_period_start..current_period_end`表示は、Company全体の
FY Forecastを「この開示のCurrent Period(1Q/2Q/3Q等)の予想」であるかの
ように誤表現するため)。新Converterは`forecast_period_start`/
`forecast_period_end`に`envelope.current_fiscal_year_start`/`.
current_fiscal_year_end`のみを使い、`current_period_start`/`.
current_period_end`は一切参照しない。`metric.period_type`(1Q/2Q/3Q/FY)は
`disclosure_period_type`としてのみContentへ含める(Forecast Horizonとして
扱わない)。

### Structural Guards(§5)

Converter自身が以下をfail closedで検証する: `metric.actual_or_forecast !=
ActualOrForecast.COMPANY_FORECAST`(ACTUAL Metricの誤混入防止)、
`metric.fiscal_year_target != FiscalYearTarget.CURRENT_FISCAL_YEAR`
(Next-Year ForecastをSilent Acceptせず`ValueError`、v1はCurrent Yearのみ)、
`metric.metric_id != version.source_version_id`、`metric.envelope_id !=
envelope.envelope_id`(既存Defense-in-depth Pattern)、
`version.published_at is None`。全てTestで確認済み。

### Availability != Forecast Horizon(§7)

`source.available_at`/`published_at`は既存A系統と同じく`version.
published_at`のまま(Forecast Period Endが未来でもEvidenceの利用可能時刻を
未来にしない)。`EvidenceRecord.value_date`は`forecast_period_end`との
整合性がActual Repoで確認できていないため、既定の`None`のままとした
(安易な代入をしない、Testで確認)。

### Unit/Currency(§8)

引き続き`UNIT_STATUS_UNVERIFIED`("JPY"/"yen"/"円"の推測は一切していない)。

### 実データ受け入れ(§12、7203、as_of=2024-11-15 15:00 JST)

`fundamentals_as_of(availability_semantics=MARKET_PUBLIC_AT)`でas_of時点の
最新Current-Year Company Forecastを確認(hard-code無し、Local Snapshotから
読み取り):

| metric_type | source_field | value | forecast_period | disclosure_period_type | published_at |
|---|---|---|---|---|---|
| sales_current_year_forecast | FSales | 46000000000000 | 2024-04-01..2025-03-31 | 2Q | 2024-11-06 13:55 JST |
| operating_profit_current_year_forecast | FOP | 4300000000000 | 2024-04-01..2025-03-31 | 2Q | 2024-11-06 13:55 JST |
| net_profit_current_year_forecast | FNP | 3570000000000 | 2024-04-01..2025-03-31 | 2Q | 2024-11-06 13:55 JST |
| eps_current_year_forecast | FEPS | 268.77 | 2024-04-01..2025-03-31 | 2Q | 2024-11-06 13:55 JST |

D0082測定時の概算値と完全一致した(hard-codeではなくSnapshot読み取りで
再現)。`LATEST_GUIDANCE_PUBLISHED_AT=2024-11-06 13:55 JST`。

**副次的発見(今回実測)**: FY Cadence Disclosure(2024-05-08)では
`current_year_forecast`系Fieldが全て空文字列であり、代わりに`next_year_
forecast`系Field(NxFSales等)にFY2025向けの初回Guidanceが入っていることを
確認した。これは欠陥ではなく、FY実績開示時点では「Current Year」の予想が
既に無意味になる(その期が終わったばかりのため)という構造上自然な挙動
であり、FY Cadenceの`current_year_forecast` Evidenceが存在しないことの
説明となる。

### 複数Disclosure Cadence(§11)

1Q/2Q/3Q Cadenceそれぞれについて、as-of-latestのCurrent-Year-Forecast
Evidenceが同時に存在することを実測で確認した(1Q=2024-08-01公表、2Q=
2024-11-06公表)。**3Q Cadenceの値は2024-02-06公表(旧FY2024向けの3Q時点
Guidance)のまま**であり、FY2025向けの3Q Guidanceはまだ開示されていない
(次回3Q開示は2025-02が想定)。これは「1つのCurrent Guidance」ではなく、
異なるCadence・異なる対象年度のSnapshotが混在しうることの実例であり、
DECISIONS本文でも「Current Guidance」と一括りにせず、各値に
`disclosure_period_type`/`published_at`/`forecast_period`を必ず併記する。
新しいLatest Guidance Selector等はProductionへ追加していない。

### Stage 3.1/ResearchArtifact統合実測(§14、23、Read-only Scratch、Repo未追加)

D0082のIntegrated ArtifactへGuidance Evidenceを追加し、`build_research_
artifact()`経由で実測:

| Evidence種別 | usable件数 |
|---|---|
| P&L(D0075、無変更) | 16 |
| Cash Flow(D0080、無変更) | 12 |
| Balance Sheet(D0081、無変更) | 12 |
| Guidance(Stage 3.9、新規) | 12 |
| Positioning(無変更) | 18 |
| Valuation(D0077、無変更) | 1 |
| **Total** | **71** |

`artifact_id=ART_STAGE3_9_7203_20241115_A_GUIDANCE_V1`(`build_research_
artifact()`経由、直接構築はしていない、Local登録はしていない)。既存
P&L/Cash Flow/Balance Sheet/Positioning/Valuation Evidence件数はいずれも
D0082から不変。`VALUATION_MULTIPLE=7.2853`も不変。

### Interpretation Boundary(§13遵守確認)

Evidence Content・Narrative・DECISIONS本文いずれにも「optimistic/
conservative/beat/miss/upside/downside/上振れ/下振れ/強気/弱気/達成可能/
未達見込み」および既存の禁止語群を含めていないことを機械的Scanで確認した
(0件)。Forecast Revision Relationshipの推論(「上方修正した」等)も
生成していない(単一`FundamentalMetric`のみを扱う既存D0043原則を維持)。

### Guidance Research Status再評価(§15)

**Guidance Coverage = SUPPORTED_BY_DATA**(Current Year Forecast 4 Metric
Type × 3 Cadence = 12件、PIT安全に取得できることを実データで確認)。
**Guidance Interpretation**は別軸として引き続き扱わない(会社予想が存在
すること自体から方向性判断を作らない、Forecast vs Actualの比較Derived
Factも今回作っていない)。

### No Latest-Guidance Engine Yet(§16遵守確認)

`latest_guidance_published_at`はAcceptance Measurementとしてのみ算出した
(`max(published_at)`)。Latest Guidance Selector・Forecast Revision
Engine・Guidance Trend EngineのいずれもProductionへ追加していない。

### Forward PER Boundary(§18遵守確認)

`FEPS=268.77`が利用可能になったが、Forward PERは今回実装していない
(次Bottleneck候補としてのみ評価、§次のBottleneck判断参照)。

### 次のBottleneck判断(§24、実装容易性のみで決めない)

Guidance追加後のActual Artifactを踏まえ、3軸(Research Qualityへの寄与 ×
Data Surface × Semantic Safety)で評価:

- **Forward PER(Company Forecast EPS基準)**: Data Surface即座に利用可能
  (FEPS=268.77が既にEvidence化済み)。D0077の`LATEST_REPORTED_FY_PER`と
  対になる新しいValuation軸(実績basisとForecast basisの並置)を開く。
  Semantic Safetyは、既存`LATEST_REPORTED_FY_PER`のPIT設計(Price Selector
  + Corporate Action Guard)をForecast EPS Denominatorへ再利用できるため
  比較的低リスクと見積もれる——ただし「Forward」という言葉自体が
  Investment Interpretationと混同されやすく、Naming/Boundary設計は要
  注意。
- **BPS**: D0082で既に「既存Balance Sheet軸の補強のみ、FY限定Cadenceで
  鮮度が劣る」と判定済み、変わらず優先度低。
- **ROE**: BPSと同じFY限定Cadence制約、同様に優先度低。
- **Latest Guidance Selector / Guidance Revision**: 今回Measurementで
  「1つのCurrent Guidanceに一括りにできない」ことを確認したが、Selector
  Engine自体はSemantic Safety上まだ時期尚早(Cadence横断でどれを
  "Latest"とすべきかの定義がPIT/Coverage両面で未確定)。
- **Disclosure Content / Consensus / Peer / Historical拡張**: D0079/D0082
  で確認済みのとおり、いずれもより重い新規統合(新規Document取得・新規
  Provider・新規Fetch)が必要でScope外。

**推奨 = Forward PER(Company Forecast EPS基準)を次のResearch Bottleneck
候補として評価してよいが、今回は実装しない**(§18 Do Not、§30 Output
指示どおり自動着手しない)。

### Confidence(§27)

Evidence件数が59(D0082)→71(今回)へ増加したが、`data_confidence`/
`research_confidence`は自動昇格していない(LOW据え置き)。Source Vintage
Completenessは引き続きUNVERIFIED。

### Tests(§19-22)

新規: `13_tests/test_fundamentals_guidance_evidence.py`(23件、Converter
Guard・Forecast Horizon・A-path Real Selection)、`test_fundamentals_
normalize.py`へGuidance専用Test3件追加、`test_research_artifact.py`へ
A/B混在Guard Test(Guidance参加確認+単独Reject確認)2件追加(計28件
新規)。Fixture(`financial_summary_v2.json`)は既存7203行(FY/1Q/2Q)へ
FSales/FOP/FNP/FEPS追加、6758行へZero/Negative Forecast確認用Field追加
(既存Assertionに影響する変更なし)。

### Verification(§26)

- Syntax/Compile: 全対象ファイルOK。
- Targeted(新規28件): 全PASS。
- Relevant(`-k "fundamental or evidence"`): 282/282 PASS。
- ResearchArtifact関連(`-k "research_artifact"`): 32/32 PASS。
- Valuation関連(`-k "valuation"`): 13/13 PASS。
- Full Regression(`13_tests/`): 1089/1090 PASS。唯一の失敗は
  `test_protected_path_hook.py::test_hook_warns_on_protected_screening_
  tool_paths`で、D0074/D0075/D0077/D0080/D0081と同一の既知Windows Hook
  Environment Issue(今回のScopeと無関係、修正していない)。
- `ruff check`: 対象ファイル全てPASS。
- `ruff format --check`: 初回1ファイルで長い行を検出、`ruff format`で
  整形して解消(内容の変更なし)。
- `mypy`(`lib/fundamentals/evidence.py`): Success、0 issues。Test File側は
  D0080/D0081と同一の既知Windows/numpy/Python 3.14 Environment Issueが
  再現するため`QUALITY_GATE_ENV_BLOCKED`として記録、修正していない。
  H0001 Locked Testは実行していない。

### Persistence / Commit対象(§29)

`lib/fundamentals/evidence.py`・`13_tests/test_fundamentals_guidance_
evidence.py`(新規)・`test_fundamentals_normalize.py`(既存へ追記)・
`test_research_artifact.py`(既存へ追記)・`13_tests/fixtures/financial_
summary_v2.json`(既存へ追記)・このDECISIONS.md追記をCommit対象とする。
Raw Snapshot・`02_company_research/7203_Toyota_Motor/`(今回無変更)・
Scratch ScriptはいずれもCommit対象外。

### Do Not(§25遵守確認)

Next-Year Guidance Wiring・Forecast Revision Interpretation・Forward PER
実装・BPS・ROE・PBR・Peer・Consensus・Expectations Engine・新規Provider・
新規Historical Fetch・Decision Engine・Portfolio Engine・D0057 General
Fixのいずれにも着手していない。H0001 Locked Testの再実行もしていない。

## D0084 — Stage 3.10: Current FY Company Forecast PER v1 + D0077 Non-Positive EPS Hardening

D0083でPIT安全にEvidence化されたCurrent Fiscal Year Company Forecast EPS
(FEPS)とcompleted-session Closeを組み合わせ、`CURRENT_FY_COMPANY_
FORECAST_PER`という新しいValuation Derived Factを実装した。同時にCodex
Auditで確認されたD0077既存欠陥(EPS<=0の無条件除算)を狭くHardeningした。

### Architecture Decision(§1)

Codex Audit Verdict = READY_WITH_GUARDS、採用Architecture = Option A
(新Record + 新Builder)。新Metric名は`CURRENT_FY_COMPANY_FORECAST_PER`
(genericな`FORWARD_PER`は使わない、Consensus Forward EPSではなく会社
自身のCurrent FY Forecast EPSであることを明示)。D0077の`LATEST_
REPORTED_FY_PER`とはDenominator選定・Target Semantics・Corporate Action
Windowがいずれも異なるため、共通Builderへ早期に統合しなかった(§3)。
再利用したのは`select_latest_close_bar()`・`session_close_at()`・
Corporate Action Window Predicate(`has_share_basis_action_in_window()`、
D0077の`_has_share_basis_action_in_window()`をPublic化して再利用)・
`positive_eps_or_none()`(新設、D0077/D0084共通)のみ。

### 新Record(§2)

`lib/valuation/model.py`へ`CurrentFyCompanyForecastPerRecord`を追加
(entity_code/as_of/price系/eps_value/forecast_period_start/forecast_
period_end/guidance_published_at/source_version_id/source_field/
fiscal_year_target/disclosure_period_type/consolidation_scope/
accounting_standard/calculation_expression/multiple/corporate_action_
basis_statusを型付きFieldとして保持)。`DENOMINATOR_TYPE_CURRENT_FY_
COMPANY_FORECAST_EPS_CONSOLIDATED`を新設。既存`LatestReportedFyPerRecord`
のField/意味は変更していない。

### Current FY Forecast EPS Candidate Contract(§4)とTyped Selector(§5)

`lib/valuation/current_fy_forecast_builder.py`(新規Module)へ:

- `select_current_fy_company_forecast_eps_candidate()`: `(SourceVersion,
  FundamentalMetric, DisclosureEnvelope)`のTuple集合から、§4の全Contract
  (metric_type=eps_current_year_forecast、source_field=FEPS、
  COMPANY_FORECAST、CURRENT_FISCAL_YEAR、CONSOLIDATED、PRESENT、value>0、
  published_at非UNKNOWN・as_of以前、metric/version/envelope相互ID一致、
  Decimal(version.value)==metric.value、current_fiscal_year_start/end
  非None・start<=end)を満たす候補だけへ絞り込み、`forecast_period_start
  <= as_of.date() <= forecast_period_end`でWindow Filterし、`(forecast_
  period_start, forecast_period_end)`をTarget FY識別子としてGroup化する。
  異なるTargetが複数残る場合・同一published_atで値/metric_idが異なる
  Candidateが複数残る場合はいずれも`ValueError`でfail closed(推測で
  選ばない)。`selected.values()`から適当に1件取ることを禁止した設計を
  実装で体現した。
- `build_current_fy_company_forecast_per()`: Selectorを経由しない直接
  呼び出しにも安全なよう、§4のContractを全てDefense-in-depthで再検証する
  (D0083 Guidance Converterを代わりのValidatorとして使わない)。

### Forecast Horizon != Disclosure Current Period(§2、D0083から継続)

`forecast_period_start`/`forecast_period_end`は常に`envelope.current_
fiscal_year_start`/`.current_fiscal_year_end`のみを使い、`current_
period_start`/`.current_period_end`は一切参照しない。`disclosure_
period_type`はDisclosure Cadenceを表すのみ。

### Coverage Boundary(§6)

`CURRENT_FISCAL_YEAR`限定。FEPSが空でNxFEPSに新年度予想が存在する期間
でも、NxFEPSへFallbackしない(D0083で確認済みのFY Cadence Disclosure
特有の挙動と整合)。Candidateが無ければ`None`(正しいCoverage Gap)。
Generic`LATEST_COMPANY_FORECAST_FY_PER`は作っていない。

### Forecast-Specific Corporate Action Guard(§9)

D0077 Actual EPS用のWindow(`fiscal_period_end..price_date`)をそのまま
流用せず、Forecast v1専用のWindow(`forecast_period_start <= action.
effective_date <= price_date`、両端Inclusive)を使う。1件でもEventが
Window内にあればRecordを生成しない。Provider FEPSのShare Basisへの
独自Adjustmentはしていない。

### Non-Positive EPS(§10)とD0077 Hardening(§11-12)

`positive_eps_or_none()`(`lib/valuation/builder.py`新設、D0077/D0084
共通)を導入し、EPS<=0の場合は`CURRENT_FY_COMPANY_FORECAST_PER`/
`LATEST_REPORTED_FY_PER`いずれもRecordを生成しない(`None`、fail
closed)。**D0077の既存欠陥Hardening**: `build_latest_reported_fy_per()`
は以前EPSを無条件除算していた(EPS=0で`ZeroDivisionError`、EPS<0で
Negative PERをそのまま通常のValuation Multiple FACTとして生成)。今回
この2ケースいずれも`None`を返すよう修正した。**既存Positive Path
(7203、multiple≈7.2853)のBehaviorは完全に維持されていることをTestで
確認した**(`test_positive_eps_path_unchanged_after_hardening`)。

**Codex Audit Finding 6 Hardening(§12)**: `build_latest_reported_fy_
per()`へ、`eps_metric.metric_id == eps_version.source_version_id`・
`eps_version.source_record_id == eps_metric.series_id`・
`Decimal(eps_version.value) == eps_metric.value`のDefense-in-depth
Validationを追加した(既存13件のTestが無変更でPASSすることを確認済み、
既存Test Helperがこれらの不変条件を既に満たしていたため)。

### Provenance(§17)

D0077と同じPattern(Evidence Converter自体は内部でProvenance登録せず、
呼び出し側/Test側が`ProvenanceStore`へ`price_bar`/`fundamental_source_
version`の2 Parent Linkを追加する)をそのまま踏襲した。

### 実データ受け入れ(§25、7203、as_of=2024-11-15 15:00 JST)

hard-code無し、Local Snapshotから読み取り:

```
REAL_PRICE=2666.0 (price_date=2024-11-14)
REAL_FEPS=268.77
REAL_FORECAST_PERIOD=2024-04-01..2025-03-31
REAL_GUIDANCE_PUBLISHED_AT=2024-11-06 13:55:00+09:00
REAL_CORPORATE_ACTION_EVENTS=0
CURRENT_FY_COMPANY_FORECAST_PER=9.919261822376009227220299885(≈9.9193x)
LATEST_REPORTED_FY_PER=7.285347324698037929715253867(≈7.2853x、D0077-D0083と完全一致・不変)
```

2024-11-15 15:00 JST時点の当日Close(2704)は15:30大引け未確定のため拒否
され、2024-11-14 Close(2666)が選定されたことを実データで確認した(D0077
と同一挙動)。

### Stage 3.1/ResearchArtifact統合実測(§26、Read-only Scratch、Repo未追加)

D0083のIntegrated ArtifactへCurrent FY Company Forecast PER Evidenceを
1件追加し、`build_research_artifact()`経由で実測:

| Evidence種別 | usable件数 |
|---|---|
| P&L(D0075、無変更) | 16 |
| Cash Flow(D0080、無変更) | 12 |
| Balance Sheet(D0081、無変更) | 12 |
| Guidance(D0083、無変更) | 12 |
| Positioning(無変更) | 18 |
| Valuation(Actual FY PER 1件 + Current FY Company Forecast PER 1件) | 2 |
| **Total** | **72** |

`artifact_id=ART_STAGE3_10_7203_20241115_A_FORECASTPER_V1`。既存P&L/Cash
Flow/Balance Sheet/Guidance/Positioning Evidence件数はいずれもD0083から
不変。Actual FY PER Multipleも不変。禁止語Scan(cheap/expensive/
undervalued/overvalued/attractive/upside/downside/割安/割高/買い/売り/
BUY/SELL)は0件。

### Valuation Multiple Coverage再評価(§27)

**Actual FY basis + Current FY Company Forecast basisの両方が
SUPPORTED_BY_DATAまで言える**(実データで2種類のMultipleを同時に取得・
Evidence化できることを確認)。**Valuation Interpretationは依然UNAVAILABLE
/PARTIAL**(D0079で確認済みのHistorical Comparator/Peer不足が未解消の
まま)。9.9193そのものから「高い/安い」の判断は一切していない。

### Do Not Build Actual-vs-Forecast Delta Yet(§19遵守確認)

`Forecast PER - Actual PER`・`Forecast PER / Actual PER`・Actual EPS vs
Forecast EPSの比較・Earnings Decline/Growth Interpretation・Priced-in
Interpretationはいずれも作っていない(2つのMultipleを同一ResearchArtifact
内へ並べて保持できることを確認したのみ)。

### 次のBottleneck測定(§28)

Actual Resultから評価:

- **Actual-vs-Company-Forecast EPS Derived Fact**: Data Surfaceは既に
  両方揃っている(Actual FY EPS=365.94、Current FY Forecast EPS=268.77)
  が、比較Derived Fact自体を作ると即座にGrowth/Decline方向のNarrativeを
  誘発しやすく、Semantic Safety上最も慎重な設計が必要(単なるDelta表示
  でも「減益」という含意を持ちうる)。
- **Generic Latest Published Company Forecast FY PER**: D0083/D0084で
  「異なるCadenceが異なるTarget FYを指しうる」構造が既に明確になった
  ため、Genericな「Latest」Selector自体の必要性はまだ低い(Current FY
  限定Scopeで十分に実用的なCoverageを確認済み)。
- **Next-Year Guidance Wiring**: 実装コストはCurrent FY版と同程度に
  低いが、Research Quality上はActual-vs-Forecast同様、まだ比較対象が
  無い単独のNext-Year Multipleを作ることになり、寄与は限定的。
- **BPS/ROE・Historical/Peer拡張・Disclosure Content・Consensus**:
  D0082/D0079で既に評価済みの理由(FY限定Cadenceで鮮度劣化・Data Surface
  Blocked・より重い新規統合が必要)から変わらず優先度低〜Scope外。

**推奨候補は次回のRoundで評価**(自動実装しない、§25/§18 Do Not
遵守)。

### Confidence(§29)

Evidence件数が71(D0083)→72(今回)へ増加したが、`data_confidence`/
`research_confidence`は自動昇格していない(LOW据え置き)。Source Vintage
Completenessは引き続きUNVERIFIED。

### Tests(§20-24)

新規: `13_tests/test_valuation_current_fy_company_forecast_per.py`
(38件、Selector 14件・Join/Value 8件・Price/Corporate Action 8件・
Evidence/Provenance 8件)。`test_valuation_latest_reported_fy_per.py`へ
D0077 Hardening確認Test6件追加(計44件新規)。

### Verification(§30)

- Syntax/Compile: 全対象ファイルOK。
- Targeted(新規44件): 全PASS。
- Fundamentals/Guidance関連(`-k "fundamental or guidance or evidence"`):
  292/292 PASS。
- ResearchArtifact/Valuation関連(`-k "research_artifact or valuation"`):
  88/88 PASS。
- Full Regression(`13_tests/`): 1133/1134 PASS。唯一の失敗は
  `test_protected_path_hook.py::test_hook_warns_on_protected_screening_
  tool_paths`で、D0074以来の既知Windows Hook Environment Issue(今回の
  Scopeと無関係、修正していない)。
- `ruff check`: 対象ファイル全てPASS。
- `ruff format --check`: 対象ファイル全てPASS(整形適用済み)。
- `mypy`(`lib/valuation/model.py`・`builder.py`・`evidence.py`・
  `current_fy_forecast_builder.py`): Success、0 issues。Test File側は
  既知のWindows/numpy/Python 3.14 Environment Issueが再現するため
  `QUALITY_GATE_ENV_BLOCKED`として記録、修正していない。H0001 Locked
  Testは実行していない。

### Persistence / Commit対象(§32)

`lib/valuation/model.py`・`builder.py`・`evidence.py`・
`current_fy_forecast_builder.py`(新規)・`13_tests/test_valuation_
current_fy_company_forecast_per.py`(新規)・`test_valuation_latest_
reported_fy_per.py`(既存へ追記)・このDECISIONS.md追記をCommit対象と
する。Raw Snapshot・`02_company_research/7203_Toyota_Motor/`(今回無
変更)・Scratch ScriptはいずれもCommit対象外。

## D0085 — Stage 3.11: Post-Valuation Research Bottleneck Re-measurement(D0084完了後、Buildせず次候補を再測定、Production Code変更なし)

D0084完了時点の7203 Integrated ResearchArtifact(72 Evidence)を基準に、
次に追加すべきResearch Capabilityを、実装せずActual Repo調査+実データ
再確認のみで再測定した。

### 実行結果(D0084 Scratch Scriptを再実行、Repo未変更で再現性確認)

```
PL=16 CashFlow=12 BalanceSheet=12 Guidance=12 Positioning=18 Valuation=2
Total=72
LATEST_REPORTED_FY_PER≈7.2853
CURRENT_FY_COMPANY_FORECAST_PER≈9.9193
forbidden_term_hits=[]
```

D0084から完全に不変(Repo無変更のため当然だが、hard-code再現ではなく
実行して確認)。

### Actual Repo調査による新規判明事項(推測ではなく確認)

1. **Disclosure Content(EDINET)**: `01_data/raw/EDINET/edinet_document_
   S100TD9S_type1_smoketest.bin`が実在し、中身は7203(EDINET Filer Code
   `E02144`)の**実XBRL Document**(`2024-05-08`付、既存FY実績/Guidance
   Workと同一の開示日)であることを確認した。ただし`EDINET_LOCAL_
   VALIDATION_GUIDE.md`により、`EdinetAdapter`はRaw HTTP Fetchのみで
   `DisclosureDocument`へのField Mapping(Title/DocKind/公表時刻等の
   Metadata)は実施しておらず、そのMetadataは別のEDINET Documents List
   API呼び出しが必要(ローカルには存在しない、このSessionはEDINET関連
   Hostへ疎通不可)。したがって「Codeはあるが実データがfixtureのみ」
   ではなく、**「実Document本体はローカルにあるが、それをEvidence化する
   ために必要なMetadata取得が新規Fetch相当でBlocked」**という、より
   精密な状態であることが判明した。さらに`lib/disclosures/model.py`の
   設計自体が「本文Semantic Extraction(数値抽出・Event分類・Claim
   抽出)はScope外(将来Phase)」と明記しており、Wiringが完了しても
   得られるのは「Documentが公開されたというFACT」のみで、Catalysts/
   Risksの内容そのものは依然埋まらないことも確認した。
2. **Consensus/Expectations**: `lib/consensus/`(Phase4E-4、`catalog.py`
   /`evidence.py`/`model.py`/`normalize.py`/`view.py`、計631行)が既に
   存在し、`RevisionHistory`/`SourceVersion`等Fundamentals既存Primitive
   を再利用したPIT-safe/Vintage-aware Data Foundationとして設計済みで
   あることを確認した。ただし実Provider Adapter(Finnhub等)・実7203
   Consensusデータはいずれも存在しない(`lib/data_sources/`にConsensus
   系Adapter無し、Local Snapshotにも無し)。したがって「未着手」ではなく
   「Data Foundationは完成済み、Provider接続のみが無い」状態であることが
   判明した(既存Round(D0078等)の「Adapter未実装」という表現は正しい
   が、Data Foundationの完成度についての新情報)。
3. **Source Vintage Reliability**: D0075 Source Vintage Guardの原文
   ("J-Quants Financial Summaryが「訂正前値を必ずhistorical rowとして
   保持する」ことを公式仕様から完全確認できていない")を再確認した。
   これはCode Gapでも Historical Snapshot Gapでもなく、**Provider
   Verification Gap**(公式仕様への疎通不能というSession制約に起因、
   D0043以来継続)であり、今回のSessionでCodeによって解消できるもの
   ではないことを確認した。
4. **Historical Valuation Context / Peer Valuation**: Price Snapshot
   Coverage(`2024-01-04`〜`2024-12-30`、245 Session)を再実行で再確認
   した。D0079から不変。新規Fetchなしでは拡張不可。

### Capability Comparison Table(§17)

| Capability | Research Impact | Data Availability | PIT Readiness | Semantic Safety | Implementation Cost | What It Unlocks | Current Blocker | Verdict |
|---|---|---|---|---|---|---|---|---|
| Actual-vs-Forecast EPS | Medium | High | High | **Low** | Low | 実績/予想の橋渡しFactのみ | なし(Data Ready) | 非推奨(Semantic Risk) |
| Growth/YoY | **High** | High | High | Medium | Medium | D0076以来のPARTIAL Gapを解消、新Research軸 | なし(Data Ready) | **推奨** |
| Next-Year Guidance | Low-Medium | High | High | High | Low | 季節的Coverage Gap(年3か月程度)のみ | なし(Data Ready) | 低優先(影響小) |
| Guidance Revision/Trend | Medium | High | High | **Low** | Medium | Forecast推移の可視化 | なし(Data Ready) | 非推奨(Semantic Risk) |
| Disclosure Content | High(理論上) | **Blocked** | Unverified | High | Blocked | Document公開FACTのみ(本文内容は別Phase) | 新規Fetch必須(EDINET Host疎通不可) | **Blocked** |
| Consensus/Expectations | High | **Blocked**(Foundationのみ) | Architecture Ready | Medium-High | High | Valuation Interpretationの比較基準 | NEW_PROVIDER_REQUIRED | **Blocked** |
| Historical Valuation | High(理論上) | **Blocked** | N/A | N/A | 新規Fetch必須 | 自己Historical比較基準 | Price Snapshot単年のみ | **Blocked**(D0079不変) |
| Peer Valuation | High(理論上) | **Blocked** | N/A | N/A | 新規Fetch/新規銘柄必須 | Peer比較基準 | Sector不一致0/3 | **Blocked**(D0079不変) |
| BPS/ROE | Low | High | High | High | Low | 既存Balance Sheet軸の補強のみ | なし | 低優先(D0082判定継続) |
| Source Vintage Reliability | High(理論上) | N/A | N/A | N/A | **Code非対応** | Confidence昇格 | 公式仕様疎通不可(Session制約) | **Blocked** |

### Verdict Rationale(§18、実装容易性のみで選ばない)

Blocked(Disclosure Content・Consensus・Historical・Peer・Source
Vintage)を除いた残り5候補のうち、Next-Year Guidance・BPS/ROEは低実装
コストだが影響が限定的(既存軸の補強、または季節的な狭いGapのみ)。
Actual-vs-Forecast EPSとGuidance Revision/TrendはいずれもSemantic
Safetyが低い(前者は異なる会計年度のActual/Forecastを並べることで
「減益」を暗示しやすく、後者はForecast推移の提示が「上方修正/下方修正」
という文言の自動生成へ直結しやすい、§9で明示的に禁止)。

Growth/YoYのみが、(1) D0076以来のNamed Gap(Growth=PARTIAL)を直接
解消する、(2) 既存RevisionHistoryが複数年分の同一Period Type実績を
既に保持しておりData Surfaceは即座に利用可能、(3) Actual-to-Actualの
比較でありActual-vs-Forecastより方向性を暗示しにくい、(4) D0084で
実装したTarget FY Grouping SelectorのPatternがそのまま転用できる、
という4条件を同時に満たした。

### Good Company != Good Stock(§13遵守確認)

本Round自体はMeasurementのみで、いかなるCapabilityも実装していない。
Growth/YoYを推奨したこと自体も投資判断ではなく、次のResearch Capability
選定の優先順位付けに留まる。

### Do Not(§15遵守確認)

Production Code変更なし。Raw Snapshot変更なし。新規Fetchなし。H0001
Locked Testは実行していない。

### Verification(§16)

Code変更が無いため、D0084のScratch Script(`stage3_10_current_fy_
forecast_per_acceptance_7203.py`)をRead-onlyで再実行し、既存Evidence
Countと両Valuation Multipleが再現することのみ確認した(Targeted Smoke
相当)。Full Regressionは実施していない。

### Persistence / Commit対象

このDECISIONS.md追記(Doc-only)のみCommit対象。Raw Snapshot・
`02_company_research/7203_Toyota_Motor/`(今回無変更)・Scratch Script
はいずれもCommit対象外。

## D0086 — Stage 3.12: Same-Period YoY Change v1(D0085で選定されたGrowth/YoYを最小実装)

D0085で最大のnon-blocked Research Gapとして選定されたGrowth/YoYを実装
した。既存の複数年Actual Fundamentals(RevisionHistoryが既に保持していた
2021-2026分の同一Period Type実績)を使い、`SAME_PERIOD_YOY_CHANGE_RATIO`
というDerived Factを構築した。Actual-to-Actualのみ、Company Forecastとの
比較は行っていない。

### Metric Naming(§2)

`SAME_PERIOD_YOY_CHANGE_RATIO`(Genericな案を採用、`GROWTH_RATE`は使わ
ない)。負値でも成立するChange Factであるため「成長率」ではなく「変化率」
として扱う。対象Underlying Metricは`underlying_metric_type`Fieldで型付き
保持する(`metric_type`自体はこのDerived Fact固有の固定値、D0077/D0084の
`metric_type`/`denominator_type`分離パターンを踏襲)。

### Architecture(§3、D0084パターンの再利用)

Price/Corporate Actionを扱わない純Fundamentals-to-Fundamentals Derived
Factのため、`lib.valuation`とは独立させ、`lib/fundamentals/same_period_
yoy_model.py`(`SamePeriodYoYChangeRecord`)・`same_period_yoy_builder.py`
(Typed Selector + Defense-in-depth Builder)・`same_period_yoy_evidence.py`
(Evidence Converter)の3ファイルへ新規実装した。既存`lib.valuation`
Builderとの共通化はしていない(Denominator選定・Corporate Action Window
が根本的に異なるため)。再利用したのは`select_latest_close_bar()`等の
Priceに触れない部分のみ(Typed Selector + Defense-in-depth Builderという
2層設計そのもの、D0084と同型)。

Capabilityは新設せず、既存`DataCapability.FUNDAMENTAL` + `DataLayer.
DERIVED`を使った(Opaque Architecture Expansion禁止、§13)。`source_type`
は既存`MARKET_PUBLIC_AT_SOURCE_TYPE`をそのまま再利用し、Current/Prior
双方がA系統(`MARKET_PUBLIC_AT`)で選定されたVersionのみを使うことを
`build_research_artifact()`のA/B混在Guardが正しく検知できるようにした。

### Typed Fiscal-Year Matching(§5)

Series Key自体には絶対Fiscal Yearが含まれない(`series_id`は`entity|
metric_type|CURRENT_FISCAL_YEAR|period_type|scope|accounting_standard`
のみ、複数年の同一Period Type実績が同一Seriesへ蓄積される)ため、
Selector自身が`DisclosureEnvelope`のTyped Dates(`current_fiscal_year_
start/end`・`current_period_start/end`)から以下を実施する: (1) Contract
適合Candidateを`(fiscal_year_start, fiscal_year_end, period_type)`で
Group化(同一Group内の複数Candidateはpublished_at最大のみ残し、値/
metric_idが異なるTieはAmbiguityとしてfail closed)、(2) `fiscal_year_
start`最大のGroup群を「Current Fiscal Year」とし、その中でpublished_at
最大のCandidateをCurrent Cadenceとする(D0084のTarget FY Grouping +
Max Published Atと同型)、(3) Currentの1年前のFiscal Yearを持ち、かつ
**同一Period Type**のCandidateのみをPriorとして採用(Cadenceの代用は
しない)。series_id文字列のFree-form Parseは一切行っていない(Testで
明示的に確認)。

### Corporate Calendar Mismatch(§5、17)

Prior候補のFiscal Year/Period境界がCurrentのちょうど1年前と一致しない
場合(`_one_fiscal_year_earlier()`による厳密なTyped Date比較)は`None`
(Coverage Gap、推測で比較しない)。

### Prior<=0 Safety(§10)

`prior_metric.value <= 0`の場合、`ZeroDivisionError`任せにも、Negative
DenominatorからのPercentage Change生成にもせず、Record自体を生成しない
(`None`、fail closed)。Fundamental Factとしてzero/negativeがPRESENTで
あること自体は正しい(既存D0043以来の原則)——Derived Ratioとしての
NOT APPLICABLEは別レイヤーとして扱う。

### Current Valueの符号制限(§11の判断)

`current_value`の符号(Positive/Zero/Negative)は制限していない
(`prior_value>0`であれば全て許容)。Actual Repo上、これをさらに制限
すべき明確な理由は見つからなかった——既存Fundamentals Evidenceで
Zero/Negative Actualが既にPRESENTとして扱われている(D0080 Cash Flow
Evidence等)のと同じ原則を維持しただけであり、新しい制限を追加する
根拠は無いと判断した。

### 実データ受け入れ(§18、7203、as_of=2024-11-15 15:00 JST)

hard-code無し、Local Snapshotから読み取り(Current/Prior共に2Q Cadence、
Expected通り):

| Metric | Current(FY2025 2Q) | Prior(FY2024 2Q) | YoY Ratio |
|---|---|---|---|
| sales | 23,282,450,000,000 | 21,981,617,000,000 | +0.0592 |
| operating_profit | 2,464,217,000,000 | 2,559,294,000,000 | -0.0371 |
| net_profit | 1,907,113,000,000 | 2,589,428,000,000 | -0.2635 |
| eps | 142.15 | 191.26 | -0.2568 |

全4 Metricとも`published_at`はCurrent=2024-11-06 13:55 JST、Prior=
2023-11-01 13:55 JST(Current/Prior共にas_of以前に公表済み)。
`SAFE_COMPARABLE_HISTORY_DEPTH`(2Q Cadence Series内のVersion数)は
全4 Metricとも5件(2021-2026分の2Q実績、D0085で確認済みの多年History
保持と一致)。値自体からの「増収/減収」「改善/悪化」等の判断はしていない。

### ResearchArtifact統合実測(§20、Read-only Scratch、Repo未追加)

D0084/D0085の72 EvidenceへSame-Period YoY Evidence 4件(sales/
operating_profit/net_profit/eps)を追加し、`build_research_artifact()`
経由で実測:

| Evidence種別 | usable件数 |
|---|---|
| P&L(D0075、無変更) | 16 |
| Cash Flow(D0080、無変更) | 12 |
| Balance Sheet(D0081、無変更) | 12 |
| Guidance(D0083、無変更) | 12 |
| Positioning(無変更) | 18 |
| Valuation(D0077+D0084、無変更) | 2 |
| Same-Period YoY(Stage 3.12、新規) | 4 |
| **Total** | **76** |

`artifact_id=ART_STAGE3_12_7203_20241115_A_YOY_V1`。ordinary_profitは
§1どおり除外(IFRS NOT_APPLICABLE問題)。禁止語Scan(growth/decline/
improved/deteriorated/増収/減収/増益/減益/改善/悪化/成長/cheap/
expensive/割安/割高/BUY/SELL)は0件。

### 既存Regression確認(§27)

P&L 16・Cash Flow 12・Balance Sheet 12・Guidance 12・Positioning 18・
`LATEST_REPORTED_FY_PER≈7.2853`・`CURRENT_FY_COMPANY_FORECAST_PER≈9.9193`
はいずれもD0084から完全に不変であることを実行結果で確認した。

### Growth Coverage再評価(§21)

**Growth Coverage = SUPPORTED_BY_DATA**(D0076以来のPARTIALから昇格
——sales/operating_profit/net_profit/eps全4 Metricについて、PIT安全な
Same-Period YoY Pairが実データで得られることを確認した)。**Growth
Interpretation**は依然として扱わない(YoY Ratioが存在すること自体から
方向性判断を作らない、増収/増益等のLabelは一切付与していない)。

### Good Company != Good Stock(§22遵守確認)

Positive YoY(sales +5.92%)とNegative YoY(operating_profit -3.71%、
net_profit -26.35%、eps -25.68%)が同一Artifact内に混在するが、いずれも
Investment Judgment(Good Stock/Bad Stock、BUY/SELL)へは接続していない。

### Confidence(§29)

Evidence件数が72(D0085時点)→76(今回)へ増加したが、`data_confidence`/
`research_confidence`は自動昇格していない(LOW据え置き)。Source Vintage
Completenessは引き続きUNVERIFIED。

### Tests(§23-26)

新規: `13_tests/test_fundamentals_same_period_yoy.py`(38件、Matching
14件・PIT/Revision 8件・Math 9件・Evidence 9件、既存Fileの変更は無し
——全て新規Fileへの追加)。

### Verification(§29)

- Syntax/Compile: 全対象ファイルOK。
- Targeted(新規38件): 全PASS。
- Fundamentals/Same-Period関連(`-k "fundamental or same_period"`):
  202/202 PASS。
- ResearchArtifact関連(`-k "research_artifact"`): 34/34 PASS。
- Valuation Regression(`test_valuation_latest_reported_fy_per.py`+
  `test_valuation_current_fy_company_forecast_per.py`): 57/57 PASS
  (無変更ファイル、影響が無いことの確認)。
- Full Regression(`13_tests/`): 1171/1172 PASS。唯一の失敗は
  `test_protected_path_hook.py::test_hook_warns_on_protected_screening_
  tool_paths`で、D0074以来の既知Windows Hook Environment Issue(今回の
  Scopeと無関係、修正していない)。
- `ruff check`: 対象ファイル全てPASS。
- `ruff format --check`: 対象ファイル全てPASS。
- `mypy`(`lib/fundamentals/same_period_yoy_model.py`・`_builder.py`・
  `_evidence.py`): Success、0 issues(Optional Narrowing用に`_require_
  date()`/`_require_datetime()`Helperを追加し、`# type: ignore`無しで
  クリーンに解決)。Test File側は既知のWindows/numpy/Python 3.14
  Environment Issueが再現するため`QUALITY_GATE_ENV_BLOCKED`として記録、
  修正していない。H0001 Locked Testは実行していない。

### Do Not(§28遵守確認)

Quarter-only Derivation(2Q-1Q)・Forecast比較・Actual-vs-Forecast・
Guidance Revision・Next-Year Guidance・BPS・ROE・PBR・Historical Fetch・
Peer・Consensus・Disclosure Content・Decision Engine・Portfolio Engine
のいずれにも着手していない。H0001 Locked Testの再実行もしていない。

### Persistence / Commit対象(§31)

`lib/fundamentals/same_period_yoy_model.py`・`same_period_yoy_builder.py`
・`same_period_yoy_evidence.py`(いずれも新規、既存Fileへの変更は無し)・
`13_tests/test_fundamentals_same_period_yoy.py`(新規)・このDECISIONS.md
追記をCommit対象とする。Raw Snapshot・`02_company_research/7203_Toyota_
Motor/`(今回無変更)・Scratch ScriptはいずれもCommit対象外。

## D0087 — Stage 3.14: 7203 Multi-Year Price Snapshot拡張(2021-08-30〜
2024-12-30)+ Historical PER Re-measurement(D0079 Bottleneck解除、
Local Data Extension + Measurement Only・Production Code変更なし)

### 経緯・前提状態

前回Round(Stage 3.14着手時)はWindows User-scope環境変数に壊れた
`JQUANTS_API_KEY`が残存しており、これが`.env`の正常な値をShadowして
J-Quants Authentication前にScriptが停止していた。Decision/commit/push
いずれも発生しなかったため、Decision番号は消費されていない。今回Round
開始時、ユーザーが当該User-scope環境変数を削除済みであることを確認した
上で再開した。

### Pre-flight Secret Hygiene確認(値は非表示)

`.env`の`JQUANTS_API_KEY`について、値そのものを一切表示せずに以下のみ
確認した: `exists=True`・`length=43`(行末改行・前後空白を除く)・値内部
への CR/LF混入なし(ファイル自体はCRLF改行だが値自体はクリーン)。
Windows User-scope / Machine-scope / Process環境変数のいずれにも
`JQUANTS_API_KEY`は存在せず(前回問題だったShadowingは解消済み)、
`.env`の値がShadowされずにそのままAdapterへ渡ることを確認してから
Candidate取得へ進んだ。

### Scope確定(ユーザー指示、推測なし)

- Candidate: `code=7203`のみ(6758/8056/3626は対象外、2025-2026への延長も
  対象外)。
- 目的: D0079で「Price Bar Coverageが2024年単年のみ」と実測された
  Bottleneckの解除(`HISTORICAL_CONTEXT_PARTIAL`の主因の一つ)。
- Canonical参照: `01_data/raw/jquants_local/SNAP_RUN_20260816T163755994043_
  equity_bars.json`(既に記録済みのImmutable Raw Snapshot、最後のFull
  Run)。
- 比較方式: byte-for-byteではなく、session_date単位でProvider Field
  (`Code`/`Date`/`O`/`H`/`L`/`C`/`Vo`/`Va`/`AdjFactor`/`AdjO`/`AdjH`/
  `AdjL`/`AdjC`/`AdjVo`/`ExRT`/`UL`/`LL`/`MktCap`)を1件でも異なれば
  Mismatchとする、Semantic Canonical Comparison。
- Failure Policy: 2024 Overlapで意味的差分が1件でもあれば即fail closedで
  停止し、既存Snapshotは置換しない。H0001 Locked Testは実行しない。

### Candidate取得時の実測境界(要求範囲からの縮小、推測ではなくProvider実測)

要求開始日は当初`2021-01-01`だったが、取引カレンダー疎通確認(`GET
/v2/markets/calendar`)でJ-Quants自身が以下を返した:

```json
{"message": "Your subscription covers the following dates: 2021-08-28 ~ . If you want more data, please check other plans:..."}
```

契約Planの実際のCoverage開始日は`2021-08-28`であることが確認できたため
(捏造・推測ではなくProvider自身が返したFact)、ユーザー確認の上で
`start_date=2021-08-28`へ縮小して再実行した。ただし`scripts/fetch_
jquants_local_snapshot.py`の取引カレンダー取得には`±45日`のBufferが
既定で入っており(`_CALENDAR_BUFFER_DAYS`)、これをそのまま適用すると
再度Coverage境界外(`2021-07-14`)を要求してしまうため、同Scriptを編集
せず(Production Code変更禁止)、`JQuantsAdapter`を直接呼ぶAd-hoc Scratch
実行でCalendar側のLower BufferのみをCoverage境界(`2021-08-28`)へClamp
した(Upper側は`+45日`のまま、Coverageが上方Open-endedのため問題なし)。

`2021-08-28`自体は非取引日(土曜)であり、J-Quantsから実際に返った
Candidate Coverageの最初のSessionは**`2021-08-30`**(月曜)だった。
これをCandidate Coverageの実際のFirst Sessionとして記録する(Requested
Start DateとActual First Sessionを区別、推測で埋めない)。取得結果:
`equity_bars_7203.json`(Candidate)= 820件、`2021-08-30`〜`2024-12-30`。

### 2024 Overlap Canonical Comparison(3方向、Session Date単位Provider
Field比較)

1. **Canonical(Immutable Raw Snapshot 2024部分)vs 既存local_snapshot_
   input/equity_bars_7203.json(Fetch前の事前整合性確認)**: 両者とも
   245 Session、日付集合完全一致、Provider Field Mismatch **0件**。
2. **Candidate(2024部分)vs Canonical(2024部分)**: 245 Session、日付
   集合完全一致、Provider Field Mismatch **0件**。
3. **Candidate(2024部分)vs 既存local_snapshot_input(Fetch前)**: 245
   Session、日付集合完全一致、Provider Field Mismatch **0件**。

3方向すべてMismatch 0件のため、Fail Closed条件(1件でも意味的差分が
あれば停止)には該当せず、Snapshot採用条件(完全一致)を満たした。

### Snapshot採用

`local_snapshot_input/equity_bars_7203.json`をCandidate(2021-08-30〜
2024-12-30、820件)へ置換する前に、置換前の版を`_candidate_stage3_14_
7203/equity_bars_7203.PRE_STAGE3_14_BACKUP.json`へ複製した(即Overwrite
はせず、検証完了後のみ置換、Reversibleな手順)。置換後ファイル: count=
820, first=2021-08-30, last=2024-12-30。Raw Immutable Snapshot(`01_data/
raw/jquants_local/`)自体は無変更(Read-onlyの比較対象としてのみ使用)。

### Historical PER Monthly Anchors Re-measurement(D0079と同一方法論の
再実行、Read-only Scratch・Repo未追加)

D0079と同じ組み合わせ(`lib.valuation.builder.build_latest_reported_fy_
per()` + `lib.fundamentals.view.fundamentals_as_of(availability_
semantics=MARKET_PUBLIC_AT)` + `lib.market_calendar.session_close_at()`
+ `lib.data_sources.convert.detect_corporate_action_events_from_equity_
bars()`)を、拡張後のPrice Coverage全体(2021-08-30〜2024-12-30)の
実データSession集合から機械的に選んだ月末最終取引Session(41か月分)へ
適用した。新規Metric定義・新規Provider・新規Parsingは追加していない。

```
ANCHORS_ATTEMPTED=41
VALID_OBSERVATIONS=32
UNAVAILABLE_OBSERVATIONS=9
```

UNAVAILABLE 9件はいずれも`2021-08-31`〜`2022-04-28`のAnchorで、理由は
全件「as_of時点で公表済みのFY実績・連結EPS Versionがまだ存在しない」
(`fundamentals_as_of()`が`None`を返した、Fail Closed・値の補完なし)。
ユーザーが事前に述べた「最初の利用可能なFY Actual EPSはFY2022/3
(published 2022-05-11)」という実測に一致する。

Corporate Action Guard: `detect_corporate_action_events_from_equity_
bars()`がCandidate全体で1件検出(`effective_date=2021-09-29`、
`raw_adj_factor=0.2`)。Event種別(Split/Reverse-Split等)は断定していない
(`CorporateActionType.ADJUSTMENT_EVENT`のまま、推測しない)。
VALID_OBSERVATIONSに対するGuard起因の除外は**0件**(全Anchorの
`fiscal_period_end`が2022-03-31以降であり、Guard Window`[fiscal_period_
end, price_date]`が2021-09-29を含まないため)。

Confidence(Valid 32点、D0079の12点から拡大):

```
HISTORICAL_MIN=6.9479
HISTORICAL_MEDIAN=10.1338
HISTORICAL_MAX=21.1289
CURRENT_PERCENTILE=6.2 (n=32、Current以下のHistorical Monthly Point割合)
```

Current Reference(D0077/D0078/D0079と同一as_of=2024-11-15 15:00 JST):
`PER=7.2853`(既存Valuation Derived Factと完全一致、Snapshot拡張後も
不変であることを確認)。

**Denominator Regime**: D0079時点は実質2種類(FY2023/3実績・FY2024/3
実績)のみだったが、今回はFY2022/3実績(2022-05-11公表)を追加した
**3種類**(`DISTINCT_DENOMINATOR_REGIMES=3`: 2022-03-31/2023-03-31/
2024-03-31)へ拡大した。「割安/割高」等の方向性判断は付与していない
(D0079の§22原則を継続遵守)。

### HISTORICAL_CONTEXT_STATUS再評価

D0079の`HISTORICAL_CONTEXT_PARTIAL`(単年Windowかつ実質2 Denominator
Regimeのみが理由)について、今回はWindowが約3.3年・Denominator Regimeが
3種類へ拡大した。ただし依然として「3つの離散的なDenominator切替」という
構造(Between-regime変化は month-to-monthではなく年1回)であることは
変わらないため、Statusを`SUPPORTED`へ機械的に格上げはしない
(`HISTORICAL_CONTEXT_STATUS`は引き続き`PARTIAL`のまま、拡大の事実のみ
記録する。D0079の§8 Sample Sufficiency原則を継続遵守)。

### 既存Regression確認

`-k "valuation or fundamental"`: 259/259 PASS(Production Code無変更の
ため予定通り無影響、Data File置換がTest Suiteに一切依存しないことを
確認)。Full Regressionは未実行(Data Fileのみの変更であり、D0086時点の
Full Regression結果からの追加変更要因が無いため今回はScope外とした)。

### Do Not(遵守確認)

`scripts/fetch_jquants_local_snapshot.py`・`lib/`配下のいずれも編集して
いない(Calendar Bufferの回避はAd-hoc Scratch呼び出しで対応、Production
Code変更禁止を遵守)。6758/8056/3626のFetch・2025-2026への延長・2021-08-28
以前のデータ補完(別手段含む)・新規Providerの導入はいずれも行っていない。
H0001 Locked Testの実行もしていない。

### Persistence / Commit対象

このDECISIONS.md追記のみをCommit対象とする。`local_snapshot_input/`
配下(Data File置換・Backup・Candidate一時ディレクトリ含む)は`.gitignore`
対象のためCommit対象外。Historical PER Re-measurement Scriptはリポジトリ
外のScratch Directoryで実行し、Repoへは追加していない(D0079と同じ
Read-only Scratch Script方針)。

## D0088 — Stage 3.14.1: Historical Valuation Context PIT Correction
(D0087 Historical Sample CutoffのAppend-only Correction、Measurement
Correction Only・Production Code変更なし・Raw/Local Snapshot変更なし)

### 目的とD0087の位置付け

D0087の**Data Acquisition(7203 Multi-Year Price Snapshot取得)・2024
Overlap Canonical Comparison・Snapshot採用**はいずれも有効なまま維持する
(Rewriteしない)。今回訂正するのは、D0087のHistorical PER Monthly
Anchors統計(`HISTORICAL_MIN/MEDIAN/MAX`・`CURRENT_PERCENTILE`)を構成する
**Sample側のPIT Cutoff**のみである。D0087のAnchor値そのもの(各`per`/
`price`/`eps`等)は一切改変していない。

### 問題の所在

D0087のCurrent Reference(`as_of=2024-11-15 15:00 JST`、`LATEST_REPORTED_
FY_PER≈7.2853`)に対し、Historical Monthly Anchors 32件のうち2件は
`anchor_as_of`がCurrent Referenceより**後**だった:

```
FUTURE_ANCHOR month=2024-11 anchor_as_of=2024-11-29T15:30:00+09:00 price_date=2024-11-29 PER=6.972454500737825873093949828
FUTURE_ANCHOR month=2024-12 anchor_as_of=2024-12-30T15:30:00+09:00 price_date=2024-12-30 PER=8.597037765753948734765262065
```

Actual Trading Calendar(実データ、hard-code無し)から確認した結果、
`2024-11`の月末最終取引Sessionは`2024-11-29`(Current Reference
`2024-11-15`より後)であり、`2024-11-15`はまだ11月の月中(月末未確定)
である。D0087はこの2 AnchorをCurrent Referenceとの前後関係を明示的に
Filterせずに統計へ含めており、Historical Distributionとして見た場合
Current Reference時点で未確定だったAnchorが混入していた
(**個別Anchorの計算自体はPIT安全——`published_at<=as_of`等の既存Guardは
正しく機能している——だが、Historical Context集計全体としてのCutoffが
Current Referenceを超えて未来へ伸びていた**)。

### PIT Rule(今回適用)

`anchor_as_of <= current_reference_as_of(2024-11-15 15:00 JST)`を満たす
Anchorのみを、Current Historical Context集計(min/median/max/percentile)
の対象とする。この方式変更以外、Percentileの定義自体(Current以下の
Historical Point割合)はD0079/D0087から変更していない。

### 実測結果(実データ、7203、`lib.valuation.builder.build_latest_
reported_fy_per()`等をD0087と同一組み合わせで再実行、Read-only Scratch)

```
D0087_ANCHORS_ATTEMPTED=41
D0087_VALID_OBSERVATIONS=32
FUTURE_ANCHORS_FOUND=2
PIT_SAFE_VALID_OBSERVATIONS=30
HISTORICAL_FIRST_ANCHOR=2022-05-31T15:00:00+09:00 (price_date=2022-05-31)
HISTORICAL_LAST_ANCHOR=2024-10-31T15:00:00+09:00 (price_date=2024-10-31)
```

`LAST_FULLY_COMPLETE_CANDIDATE_MONTH`(Current Referenceの月自体を除いた
最終月)を実データSession集合から確認した結果`2024-10`であり、事前予想
(「2024-11月末Anchorは月中Current Referenceでは未確定のはず」)と一致
した。

Current Observation(Comparison Target、Historical Sampleへ混ぜない):

```
CURRENT_PER=7.285347324698037929715253867 (as_of=2024-11-15T15:00:00+09:00)
```

Corrected Historical Statistics(PIT-safe 30点のみ、Decimal優先):

```
CORRECTED_HISTORICAL_MIN=6.947860304968027545499262174
CORRECTED_HISTORICAL_MEDIAN=10.23607659698874433562344686
CORRECTED_HISTORICAL_MAX=21.12887947846436730372764250
CORRECTED_CURRENT_PERCENTILE=3.333333333333333333333333333 (n=30)
CORRECTED_DISTANCE_FROM_MEDIAN=-2.950729272290706405908192993
```

(D0087のUncorrected値: `HISTORICAL_MIN=6.9479`・`HISTORICAL_MEDIAN=
10.1338`・`HISTORICAL_MAX=21.1289`・`CURRENT_PERCENTILE=6.2(n=32)`との
差分は、2 Future Anchor除外のみに起因する。`HISTORICAL_MIN`/`MAX`は
不変——2 Future AnchorはいずれもSample全体のMin/Maxではなかったため。
`MEDIAN`は10.1338→10.2361、`CURRENT_PERCENTILE`は6.2%→3.3%(n=32→30、
Current以下だったFuture Anchor 1件を除外したため)へ変化した。方向性
判断(割安/割高等)はD0079/D0087同様、一切付与していない。)

### Denominator Regimes(PIT-safe Sample内)

`DISTINCT_DENOMINATOR_REGIMES=3`(2022-03-31/2023-03-31/2024-03-31)、
D0087から不変であることを実データで確認した(除外した2 Future Anchorは
いずれもFY2024/3 Regimeに属し、同Regime内には他に8件のPIT-safe Anchor
が残るため、Regime自体は消滅しない)。

### HISTORICAL_CONTEXT_STATUS再評価

`HISTORICAL_CONTEXT_STATUS=PARTIAL`(D0087から不変)。今回のCorrection
(Sample Cutoffの是正)のみを理由に`SUPPORTED`へ機械的に格上げしない。
Windowが約2.4年(2022-05〜2024-10)・Denominator Regimeが3種類という
既存Limitationは今回のCorrection後も変わらないため、D0079の§8 Sample
Sufficiency原則を継続遵守する。

### Do Not(遵守確認)

Production Codeは一切変更していない(`lib.valuation.builder`等は無変更
のまま再利用のみ)。Raw Snapshot・`local_snapshot_input/equity_bars_
7203.json`(D0087で採用済みのMulti-Year版)はいずれも無変更(新規Fetch
なし)。Peer/Consensus/新規Historical Evidence実装のいずれにも着手して
いない。H0001 Locked Testは実行していない。

### Verification

`-k "valuation"`: 57/57 PASS(Production Code無変更のため予定通り無影響、
Measurement CorrectionがTest Suiteに一切依存しないことを確認)。Full
Regressionは未実行(Scope外、D0087以降のCode変更が無いため)。

### Persistence / Commit対象

このDECISIONS.md追記のみをCommit対象とする。Raw Data・Scratch Script
（リポジトリ外で実行、Repoへ未追加）はいずれもCommit対象外。

## D0089 — Stage 3.15: LATEST_REPORTED_FY_PER_HISTORICAL_CONTEXT v1
(Codex Narrow Audit `READY_WITH_GUARDS`判定後のProduction実装、D0088 PIT
Correctionを恒久的なProduction Codeとして再現可能にする)

D0087(7203 Multi-Year Price Snapshot)+ D0088(Historical Sample PIT
Correction、Scratch)で確認した「Historical PER Monthly Anchors分布」を、
Codex Narrow Audit(本Round直前実施、`FINAL_VERDICT=NEEDS_SAMPLE_ARTIFACT`
だったが、その後ユーザーが`READY_WITH_GUARDS`条件付きでProduction実装を
指示)の6 FindingsをGuardとして踏まえたProduction Codeへ格上げした。
Interpretationを一切含まないDerived Valuation FACTとして構築し、既存76
Evidence ResearchArtifactへ1件のみ追加する。

### Metric Identity(§3)

`LATEST_REPORTED_FY_PER_HISTORICAL_CONTEXT`を採用(Codex推奨B案)。
Historical/Current Observationのいずれも既存`LATEST_REPORTED_FY_PER`
(D0077)と同一Metric Semantics(選定Close Price ÷ 市場公表済み最新FY実績
EPS)を使う。Forward PER(`CURRENT_FY_COMPANY_FORECAST_PER`、D0084)とは
混ぜていない。

### Local Snapshot Coverage拡張(実装前提、§0関連)

Calendar-backed Completed-Month Helperの実装中、`local_snapshot_input/
trading_calendar.json`のCoverageが2023-11-17〜2025-02-14しかないことが
判明した(Section 23 Expected Sample・sample_start=2022-05-31には
2022-05以降のCalendar Coverageが必要)。D0087のCandidate取得時に既に
取得済みの広範囲Calendar(2021-08-28〜2025-02-14、`_candidate_stage3_14_
7203/trading_calendar.json`、新Fetch不要)について、D0087と同じ方式
(既存Coverage部分456 Session全件についてSession Date単位Provider Field
比較、Mismatch **0件**)で検証した上で採用した。旧版は`_candidate_
stage3_14_7203/trading_calendar.PRE_STAGE3_15_BACKUP.json`へ保持
(即Overwriteせず、検証後のみ置換)。本セクション冒頭でユーザーへ「Raw
Snapshot変更禁止(§28)はImmutable Raw Snapshot(`01_data/raw/jquants_
local/`)を指し、`local_snapshot_input/`working copyは対象外か」を確認し、
「同様の手順で拡張採用」の指示を得た上で実施した。Immutable Raw Snapshot
自体は無変更。

### Architecture(§1、必要最小限のProduction変更)

新規3ファイル・既存3ファイルへの最小追記のみ:

- `lib/market_calendar.py`: `TradingCalendar.completed_month_end_
  sessions(*, reference_as_of)`を追加(§5/§6)。「完了した暦月」の判定は
  `trading_dates`の最後のBarからではなく、`range_end`(Calendar自身の
  実Coverage)を根拠にする——各月のCalendar Month Endが`range_end`を
  超える場合は`TradingCalendarResolutionError`(既存Exception再利用)で
  fail closed(Truncated Coverageを偽Month-End Anchorとして扱わない)。
  `reference_as_of`と同一暦月は常に除外する。既存`is_trading_session`等の
  挙動は無変更、新しいCalendar概念・新Fieldは追加していない。
- `lib/registry/provenance.py`: `ProvenanceStore.parents_of(to_type,
  to_id)`を追加(§18、Codex PROVENANCE_GAP Finding対応)。`trace_to_
  origin()`は同一Targetへの複数親Linkを1件へ潰す既知の制約があるため
  (Docstring記載済み)、`all()`を単純Filterするだけの新規Methodを追加した
  (`trace_to_origin()`自体はBreaking Changeなし)。
- `lib/valuation/model.py`: `LatestReportedFyPerHistoricalContextRecord`・
  `DenominatorRegimeSummary`・`HistoricalContextStatus`(PARTIAL/
  SUPPORTED、v1のBuilderはPARTIALのみ生成)・`MINIMUM_MONTHLY_
  OBSERVATIONS=12`・Percentile/Median Method定数を追加。既存`Frequency`
  Enum(`lib.evidence.model`)を`anchor_frequency`へ再利用し、重複Enumは
  作っていない。
- `lib/valuation/evidence.py`: 既存`latest_reported_fy_per_to_evidence()`
  内のID/available_at計算を`latest_reported_fy_per_evidence_id()`/
  `latest_reported_fy_per_available_at()`として1箇所化(既存Evidence出力
  自体は無変更、既存Test全PASSで確認済み)。Historical Context Builderが
  Historical/Current Observationを一意に参照するIDとして再利用する
  (ID組み立てロジックの二重実装を回避)。
- `lib/valuation/historical_context_builder.py`(新規): Anchor生成
  (どの月を完了とみなすか)・Price/EPS取得はこの関数の責務としない
  (呼び出し側=Orchestration、既存`build_latest_reported_fy_per()`と同じ
  責務分担)。受け取った既に選定済みのHistorical/Current PER Record群を
  Defense-in-depthで再検証し、記述統計をDecimal専用・外部Statistics
  Library非依存で計算する。
- `lib/valuation/historical_context_evidence.py`(新規): Evidence変換
  (`EvidenceType.FACT`/`DataLayer.DERIVED`/`DataCapability.VALUATION`)+
  `verify_historical_context_provenance()`(Dangling/Missing/Duplicate
  Parent Guard)。

### PIT Defense-in-depth(§7)

A. Orchestration側: `TradingCalendar.completed_month_end_sessions()`が
構造的にCurrent Referenceと同一暦月以降のAnchorを生成しない(生成物
自体にFuture Anchorが含まれ得ない設計)。
B. Builder側: `build_latest_reported_fy_per_historical_context()`が
`historical_records`を独立に再検証し、`as_of > current_reference_as_of`
のRecordが1件でもあれば既存`LookAheadBiasError`(`lib.errors`、新規例外
追加なし)でSilent Excludeせず即座に失敗する。

Current PER Observation IDがHistorical Observation IDsへ混入した場合も
`ValueError`でfail closed(Contamination Guard、§7/§19)。Historical
Observation ID自体の重複も同様に拒否する(Duplicate Parent Guard)。

### 実データ受け入れ(§23、7203、Local Snapshotのみ・新Fetchなし)

`current_reference_as_of=2024-11-15T15:00:00+09:00`、既存D0077
`build_latest_reported_fy_per()`をそのまま再利用(値のHard-code無し、
実際にBuilderから取得):

```
attempted_anchor_count=39(2021-08〜2024-10、completed_month_end_sessions()の実出力)
excluded_future_anchor_count=0(Calendar Helperの設計上、Future Anchorは構造的に生成されない)
unavailable_denominator_count=9(2021-08〜2022-04、FY2022/3 EPS公表2022-05-11以前)
corporate_action_excluded_count=0
sample_count=30
```

Bookkeeping Invariant(`attempted_anchor_count == excluded_future_
anchor_count + unavailable_denominator_count + corporate_action_
excluded_count + sample_count`、39 == 0+9+0+30)はBuilder自身が検証し
PASS。

| Field | 実測値 |
|---|---|
| historical_sample_start_as_of | 2022-05-31T15:00:00+09:00 |
| historical_sample_end_as_of | 2024-10-31T15:00:00+09:00 |
| distinct_denominator_regime_count | 3 |
| historical_min | 6.947860304968027545499262174 |
| historical_median | 10.23607659698874433562344686 |
| historical_max | 21.12887947846436730372764250 |
| current_per | 7.285347324698037929715253867 |
| current_percentile | 3.333333333333333333333333333 |
| current_minus_historical_median | -2.950729272290706405908192993 |
| context_status | PARTIAL |
| available_at | 2024-11-14T15:30:00+09:00(current_reference_as_of以前) |

Denominator Regimes(実測): FY2022/3(EPS=205.23、n=12)・FY2023/3
(EPS=179.47、n=12)・FY2024/3(EPS=365.94、n=6)。D0088のScratch実測値と
完全一致(推測ではなく、両Round独立にBuilderから再計算した結果が一致)。

### Statistical Definitions(§10/§11)

Percentile: `percentile_method=EMPIRICAL_CDF_LE`・`percentile_scale=
PERCENT_0_100`。`count(historical_per<=current_per)*100/sample_count`
をDecimal専用で計算(float/numpy/pandas等の暗黙Method不使用、Tie は
`<=`によりInclusive)。Median: `median_method=ORDERED_MIDPOINT`
(奇数nは中央値そのもの、偶数nは中央2値のDecimal平均、n=30のため15番目・
16番目の平均)。いずれもMethod名をRecordへ型付きで保持する(Codex
STATISTICAL_DEFINITION_GAP Finding対応)。

### Evidence / ResearchArtifact統合(§21/§24)

Evidence 1件のみ(`EvidenceType.FACT`/`DataLayer.DERIVED`/
`DataCapability.VALUATION`/`EvidenceRelation.NEUTRAL`)。30件のHistorical
PER Observationを個別Evidenceとして追加していない。禁止語Scan(cheap/
expensive/undervalued/overvalued/attractive/bullish/bearish/upside/
downside/expected return/BUY/SELL/target price/割安/割高/買い/売り)は
**0件**。Bull/Base/Bearへの自動追加は行っていない。

既存76 Evidence ResearchArtifact(D0086時点、P&L 16・Cash Flow 12・
Balance Sheet 12・Guidance 12・Positioning 18・Valuation 2・Same-Period
YoY 4)を独立に実データから再構築し、`build_research_artifact()`経由で
76 Evidenceを再確認した(Positioning実測は20件Buildされるが、そのうち
2024-11-15分2件は`available_at=session_close_at(2024-11-15)=15:30`が
`as_of=15:00`より後のためPIT Filterで除外され18件Usable、D0086と完全
一致)。Historical Context Evidence 1件を追加して77 Evidenceで再構築し、
`data_confidence=LOW`・`evidence_confidence=MEDIUM`・`research_
confidence=LOW`・`conclusion=INCONCLUSIVE`がEvidence追加前後で不変
であることを明示的なAssertionで確認した(Evidence件数増加のみを理由に
自動昇格しない、既存原則の継続)。

### Provenance(§17-19)

Historical Context Evidenceへ31件のDirect Parent Link(30 Historical PER
+ 1 Current PER、いずれも`lib.valuation.evidence.latest_reported_fy_
per_evidence_id()`形式のID)を`ProvenanceStore`へ登録し、新設`parents_
of()`で31件全件を取得できることを確認した(`trace_to_origin()`は
複数親Targetを1件へ潰すため使用していない)。`verify_historical_context_
provenance()`がMissing/Unexpected/Duplicate Parentをいずれも検知する
ことをSynthetic Testで確認済み(下記Tests参照)、実データでも31件の
完全一致をPASSで確認した。Raw Price/EPSをContextへ62-parent Flat Link
していない(各Historical/Current PER自身のPrice/EPS Provenanceは
既存D0077 Testパターンで別途維持される)。

### Sample Sufficiency Policy(§13)

`MINIMUM_MONTHLY_OBSERVATIONS=12`はOperational Guardのみ(統計的に12件
が十分という主張ではない、Codex Sample Sufficiency Recommendation Cを
踏まえたOperational Minimum)。n=0/1〜11ではEvidence生成禁止
(Builderが`None`を返す)、n=12以上でEvidence生成可能——ただしSample数
だけでは`context_status`を`SUPPORTED`へ昇格しない(v1のBuilderは常に
`PARTIAL`のみを生成、`SUPPORTED`昇格基準は本Roundでは未定義のまま)。

### Valuation Interpretation(§25、分離維持)

Valuation Multiple Coverage(Metricそのものが計算できるか)= 引き続き
SUPPORTED_BY_DATA相当。Historical Valuation Context = PARTIAL。
Valuation Interpretation(割安/割高等の方向性判断)は本Roundでも一切
着手していない、別Concern として分離したまま(Historical Percentileの
追加によって自動的にSUPPORTEDへ格上げしていない)。

### Source Vintage(既存原則の継続)

J-Quants Financial SummaryのSource Vintage Completeness(訂正前値が
Historical Rowとして必ず保持されるか)は依然UNVERIFIED(D0075以来の
DataGap、本Roundでも新規検証はしていない)。

### Tests(§26)

新規34件(`test_valuation_historical_context.py`27件・`test_market_
calendar.py`5件追加・`test_provenance.py`2件追加)、全PASS。PIT
(Future Anchor拒否・Contamination拒否・Duplicate拒否・Current Reference
不一致拒否・Bookkeeping不整合拒否・Calendar Coverage不足Fail Closed・
Truncated Bar偽Month-End防止)、Statistics(n=0/11/12境界・Regime内EPS
不整合拒否・Even n Median Midpoint・Percentile Tie Inclusion・Percentile
Method/Scale保持)、Provenance(31 Parent確認・`parents_of()`が
`trace_to_origin()`と異なり複数親全件返却・Missing/Dangling/Duplicate
Parent拒否)、Evidence(Layer/Capability・禁止語0件)を各々カバーする。

### Verification(§27)

- `ruff check`/`ruff format --check`(対象10ファイル): 全PASS。
- `mypy`(Production 7ファイル: `lib/valuation/model.py`・`builder.py`・
  `evidence.py`・`historical_context_builder.py`・`historical_context_
  evidence.py`・`lib/market_calendar.py`・`lib/registry/provenance.py`):
  Success、0 issues。
- `pytest`(`13_tests/`Full Suite): 1205/1206 PASS。唯一の失敗は
  `test_protected_path_hook.py::test_hook_warns_on_protected_screening_
  tool_paths`で、D0074以来の既知Windows/Japanese Username Hook
  Environment Issue(今回のScopeと無関係、Production Logicは変更してい
  ない)。

### Do Not(§28遵守確認)

新Provider・新Fetch・Peer・Consensus・Forward Historical Context・
Same-Regime Context v2・Valuation Interpretation・Expected Return・
Decision Engine・Bull/Bear自動反映のいずれにも着手していない。H0001
Locked Testは実行していない。Immutable Raw Snapshot(`01_data/raw/
jquants_local/`)は無変更。

### Persistence / Commit対象

`lib/market_calendar.py`・`lib/registry/provenance.py`・`lib/valuation/
model.py`・`lib/valuation/evidence.py`・`lib/valuation/historical_
context_builder.py`(新規)・`lib/valuation/historical_context_evidence.py`
(新規)・`13_tests/test_valuation_historical_context.py`(新規)・
`13_tests/test_market_calendar.py`・`13_tests/test_provenance.py`・この
DECISIONS.md追記をCommit対象とする。`local_snapshot_input/`配下
(trading_calendar.json拡張・Backup・Candidate一時ディレクトリ含む)は
`.gitignore`対象のためCommit対象外。Real Data Acceptance Scratch
ScriptはいずれもRepoへ追加していない(D0079/D0087/D0088と同じ
Read-only Scratch Script方針)。

## D0090 — Stage 3.15.1: Historical Valuation Context Evidence Persistence
+ Lineage Integrity + PIT Hardening(D0089 End-to-End未完部分のClosure)

D0089(Stage 3.15)の計算ロジック・`LatestReportedFyPerHistoricalContext
Record`・Evidence Converterは維持したまま、実装完了後のReviewで指摘された
10件のEnd-to-End Gapを最小構成で修正した。Peer/Consensus/Valuation
Interpretationへは進んでいない。

### D0089記載の訂正(§30、Rewriteではなくappend-only correction)

D0089は「Codex Narrow Audit」の`FINAL_VERDICT=NEEDS_SAMPLE_ARTIFACT`を
正確に記録していた(誤記ではない)。`READY_WITH_GUARDS`はその後ユーザーが
Stage 3.15着手を指示したメッセージ内で明示した言葉であり、当該Auditの
結果ではない。今回のRound冒頭でユーザーへこの点を確認し、「事実通り正確に
記載する」方針が確定した。したがってD0089本文はRewriteせず、そのまま
正確な記録として維持する——本Roundで指摘された10件のGapは、別途「実装後の
Review」で見つかったものであり(このSession内で自動化されたCodex Audit
Toolを再実行した記録は無い)、それ自体を実行済みAuditの成果物として偽装
しない。

### Relation Documentation訂正(§31)

誤: 「`EvidenceRecord`が`FACT`/`DERIVED`/`VALUATION`/`NEUTRAL`を全て属性
として持つ」という誤解を招く記述がD0089の報告文にあった。

正: `EvidenceRecord`自体は`EvidenceType.FACT`・`DataLayer.DERIVED`・
`DataCapability.VALUATION`のみを持つ(`EvidenceRelation`Fieldは存在
しない、`lib.evidence.model`で既に構造的に分離されている)。`NEUTRAL`は
`build_research_artifact()`呼び出し時に`relations`Mapping(`{evidence_id:
EvidenceRelation.NEUTRAL}`)として渡すHypothesis/Evidence間の関係であり、
Evidence自体のFieldではない。Converter(`latest_reported_fy_per_
historical_context_to_evidence()`)へRelation Fieldは追加していない。

### Closed Findings(§2、10件)

1. **Parent Evidence Node Existence**: `lib/registry/evidence_registry.py`
   (新規、EvidenceRegistry)。
2. **Evidence Persistence / Fresh-Process解決**: 同上、実データ受け入れで
   Genuine Subprocess境界により実証。
3. **Context→31 PER Parents→Price/EPS Upstream Lineage**: 下記実測参照、
   31/31 Priceおよび31/31 EPSが解決。
4. **Historical Coverage DataGap**: `DataGapStatus.MISSING`を77-Evidence
   Artifactへ追加。
5. **Source Vintage DataGap Persistence**: 既存`UNVERIFIED`DataGapが
   77-Evidence Artifactへ継承されていることをFresh Processで確認。
6. **Calendar Internal Completeness Boundary**: `TradingCalendar.
   verified_complete_daily_coverage`(新規Field)+
   `trading_calendar_payload_to_calendar(..., verify_complete_daily_
   coverage=True)`(Opt-in、既存呼び出し元への影響なし)。
7. **Builder Same-Month PIT Guard**: `build_latest_reported_fy_per_
   historical_context()`に同一暦月Reject追加。
8. **PER Evidence ID Revision Collision**: `latest_reported_fy_per_
   evidence_id_v2()`/`latest_reported_fy_per_to_evidence_v2()`(新規、
   Collision-Safe Identity)、既存v1は無変更。
9. **D0089 Decision Documentation訂正**: 上記参照。
10. **EvidenceRelation Semantics訂正**: 上記参照。

### Architecture(§3、最小構成)

- `lib/registry/evidence_registry.py`(新規): `EvidenceRegistry`
  (Append-only JSONL、既存`ProvenanceStore`/`ResearchArtifactRegistry`と
  同じStorage Pattern)。`register()`/`get()`/`all()`/`require()`のみ、
  DB/Framework化はしていない。`EvidenceRecord`(Nested`SourceMetadata`・
  Optional`AiDerivedProvenance`含む)をLosslessにRound-Tripする。
  同一`evidence_id`の再登録はPayloadの同異を問わず無条件で
  `AppendOnlyViolationError`(既存2 Registryと同じ設計、Upsert Semantics
  を作らない)。
- `lib/registry/provenance.py`: `parents_of()`(D0089で追加済み、本Round
  変更なし)。
- `lib/valuation/evidence.py`: `latest_reported_fy_per_evidence_id_v2()`
  (entity_code + price_date + source_version_id)・
  `latest_reported_fy_per_to_evidence_v2()`(新規)。既存v1 Function
  (`latest_reported_fy_per_evidence_id()`/`latest_reported_fy_per_to_
  evidence()`)は出力を含め無変更——`02_company_research/7203_Toyota_
  Motor/research_artifacts.jsonl`に既にv1 ID(`EVID_LATEST_REPORTED_FY_
  PER_7203_2024-11-14`)が実際に永続化・参照されていることを確認した上で、
  Silentな意味変更を避けた(要件v1 §13)。共通のEvidence構築ロジックは
  `_build_latest_reported_fy_per_evidence()`へ1箇所化し、v1/v2はどの
  `evidence_id`を使うかだけが異なる(二重実装しない)。
- `lib/valuation/historical_context_builder.py`: Historical/Current
  Observation IDの導出をv1からv2へ切替(Historical Context自体はD0089
  当日導入されたばかりで、他に永続化済みの参照が無いことを確認済み、
  Breaking Changeにならない)。同一暦月Guardを追加(`(h.as_of.year, h.
  as_of.month) == (current_reference_as_of.year, current_reference_as_
  of.month)`のRecordを`LookAheadBiasError`でReject、timestampがReference
  より前でも同様)。
- `lib/valuation/historical_context_evidence.py`:
  `verify_historical_context_provenance()`に`evidence_registry`引数を
  追加(必須)。ID集合のSet Equalityだけでなく、各Parent IDが実際に
  Registryへ存在し、`EvidenceType.FACT`・`DataLayer.DERIVED`・
  `DataCapability.VALUATION`・`entity_code`一致・`available_at<=current_
  reference_as_of`を満たすことまで検証する。
- `lib/market_calendar.py`: `TradingCalendar.verified_complete_daily_
  coverage: bool = False`(新規Field)。`completed_month_end_sessions()`
  はこのFlagが`True`でなければ`TradingCalendarResolutionError`(既存
  Exception再利用)。
- `lib/data_sources/convert.py`:
  `trading_calendar_payload_to_calendar(..., verify_complete_daily_
  coverage: bool = False)`(新規Opt-in引数)。`True`の場合のみ、
  `range_start`〜`range_end`の全暦日(HolDivの値を問わず)がRaw Payload
  内に1件ずつ実在するかを検証し、欠落があれば`TradingCalendarResolution
  Error`。既定`False`は既存の多数の呼び出し元(営業日のみの合成Fixtureを
  使うBacktest Pipeline Test等)を壊さないための後方互換(実測で確認:
  既定`True`にすると既存5 Test Fileが規約通りFailすることを確認した上で
  Opt-inへ変更した)。

### Calendar Completeness Source Audit(§17、推測禁止)

変更前に実データで確認した(推測していない): `local_snapshot_input/
trading_calendar.json`(1267件、2021-08-28〜2025-02-14)は、この範囲の
**全暦日**(取引日・休場日・週末を問わず)を1件ずつ含んでいた(欠落0件、
`HolDiv`分布: `0`(非営業日)392件・`1`(営業日)848件・`3`(Holiday
Trading付き非営業日)27件、`2`(半休場日)は今回の実データ範囲に0件)。
これによりJ-Quants V2 `/v2/markets/calendar`が要求範囲の全暦日を返す
Provider Payload Semantics(Option A、Provider Payload自体からComplete
Session Setを検証できる)であることを確認済み事実として採用した。

### PER Evidence ID Collision実例(§12、実際に発見した具体的リスク)

v1 ID(`entity_code`+`price_date`のみ)は、同一`price_date`だが異なる
`source_version_id`(異なるFY Denominatorへの切替、EPS訂正等)を持つ
2つのDistinct Factを区別できない。`as_of`はQuery Context(Fact自体の
内容を決めない、同一`price_date`・`source_version_id`のRecordはどの
`as_of`から`build_latest_reported_fy_per()`を呼んでもDeterministicに
同一`multiple`を返す)であり、`corporate_action_basis_status`も現行
Schemaでは実質`CONFIRMED_NO_ACTION`唯一のためIdentity不要と判断した
(いずれもTestで確認、`entity_code`+`price_date`+`source_version_id`の
3要素のみをv2 Identityとして採用)。

### Real 7203 Evidence Persistence + Fresh Process Round Trip(§24-29、41、
Fork実行 + 追加検証)

Isolated Runtime Directory(Repo外、`02_company_research/7203_Toyota_
Motor/`は無変更)で実施。Process A(構築・永続化)とProcess B(Genuine
Subprocess、真にProcess境界を跨いだ再読込)は別々の`python.exe`
呼び出し。

**Historical Context数値回帰**: attempted_anchor_count=39・unavailable_
denominator_count=9・corporate_action_excluded_count=0・sample_count=30・
historical_sample_start_as_of=2022-05-31T15:00:00+09:00・end_as_of=
2024-10-31T15:00:00+09:00・Regime(FY2022/3 eps=205.23 n=12、FY2023/3
eps=179.47 n=12、FY2024/3 eps=365.94 n=6)・historical_min=
6.947860304968027545499262174・historical_median=10.2360765969887443356
2344686・historical_max=21.12887947846436730372764250・current_per=
7.285347324698037929715253867・current_percentile=3.33333333333333333
3333333333・current_minus_historical_median=-2.950729272290706405908
192993・context_status=PARTIAL——D0089実測値とゼロ差分で完全一致
(Identity/Persistence/PIT Hardeningを変更してもNumeric Valuation
Outputは変わらないことを確認)。

同一暦月Guardの実動作: `2024-11-01`(Current Reference `2024-11-15`と
同一暦月)のHistorical Anchorを実際に混入させたところ`LookAheadBiasError`
が発生することを確認した(実30件のSampleへは混入させていない)。

**76→77 + DataGap**: P&L 16・Cash Flow 12・Balance Sheet 12・Guidance
12・Positioning 20構築(2件がavailable_at=15:30 > as_of=15:00でPIT
Filter除外、18 Usable)・Valuation 2(v1 ID、`LATEST_REPORTED_FY_PER≈
7.2853473`・`CURRENT_FY_COMPANY_FORECAST_PER≈9.9192618`)・Same-Period
YoY 4 = 76(D0086/D0089と完全一致)。Historical Context Evidence追加で
77。新規`DataGap(topic="Historical Valuation Context Coverage", status=
MISSING)`(Historical Contextは存在するが約2.4年のみで、より長い
Historyが不足していることを明示、Negative Evidenceへは変換していない)と
既存`DataGap(topic="...Source Vintage Completeness...", status=
UNVERIFIED)`(重複追加せず、既存分がそのまま継承されていることを確認)の
両方が77-Evidence Artifactの`data_gaps`に存在する。`data_confidence=
LOW`・`evidence_confidence=MEDIUM`・`research_confidence=LOW`・
`conclusion=INCONCLUSIVE`はEvidence追加前後で不変。

**Persistence**: `artifact_included_evidence_count=77`。`lineage_only_
evidence_count=31`(30 Historical + 1 Current、いずれもv2 Identity——
既存77件のうちの2件(v1 IDのLATEST_REPORTED_FY_PER/CURRENT_FY_COMPANY_
FORECAST_PER)とはID体系が異なるため重複しない、設計通り)。`total_
unique_evidence_registry_nodes=108`(77+31、実測。当初の見積り「概ね
107」は誤りだった前提(v1/v2 IDの一部重複)によるもので、実際には
重複が存在しないため108が正しい実測値。107をHard-codeして成功扱いに
していない)。

**Fresh Process(Process B、真のSubprocess境界)検証結果(§26、全8項目
確認)**:
1. Artifactが解決し、`included_evidence_ids`が77件。
2. 77件全てが`EvidenceRegistry.get()`で解決(失敗0件)。
3. Historical Context Evidenceは77件に含まれ、解決可能。
4. `parents_of()`が31 Linkを返し、31件全ての`from_id`が解決。
5. `verify_historical_context_provenance()`本体をFresh Process内で
   Read-only Snapshotから同一Recordを再導出した上で実行し、PASS
   (構造的な手動再検証に加え、Production関数自体の実行で二重確認)。
6. Historical Coverage MISSING・Source Vintage UNVERIFIED、両DataGapが
   `data_gaps`にTopic一致で存在。
7. `data_confidence`/`evidence_confidence`/`research_confidence`/
   `conclusion`がPersisted JSONLからの再読込でLOW/MEDIUM/LOW/
   INCONCLUSIVEのまま一致。
8. **`RESEARCH_ARTIFACT_RELATION_PERSISTENCE_GAP`(正直な報告、回避せず)**:
   `ResearchArtifact`Dataclass自体には`relations`Fieldが存在せず(実装
   確認済み、`hasattr(artifact, "relations")`は`False`)、
   `evidence_packet_id`もID参照文字列のみでPacket内容自体は永続化されない
   ため、Relation Mapping(誰が`NEUTRAL`/`SUPPORTS`等か)はFresh Process
   からの再構築では直接得られない。代替検証として、Historical Context
   Evidence IDがBull/Base/Bear Caseいずれの`supporting_evidence_ids`にも
   含まれないこと(NEUTRAL Evidenceが方向性Caseの根拠として引用されない、
   D0086のValuation Evidenceと同じPattern)を確認し、かつ同一Relations
   規則(Valuation Capability由来のParent-Lineage EvidenceはNEUTRAL)で
   Fresh Process内でArtifactを再構築すると`included_evidence_ids`/
   Confidence/Conclusionが完全に一致することを確認した。`ResearchArtifact`
   Schemaの拡張(`relations`Fieldの追加)は本Roundでは行っていない
   (既存Coreスキーマへの不要な拡張を避け、Gapとして正直に報告する方を
   選択、要件v1 §42)。

**Upstream(Price/EPS)Lineage Addressability(§10-11、29、当初Fork報告は
代表4件のSampleのみだったため、Repo外の永続化済みRegistryを本Session側で
再読込し全31件を追加検証、Production Code変更なし)**: 31件全ての`value_
date`(Structured Field)からLocal Snapshotの該当日Price Barへ再照会し
31/31成功。31件全ての`source.source_id`末尾から`source_version_id`を
復元し、実際のLocal Snapshot Fundamentals(`parse_financial_summary_
payload()`)から得た460件の実`FundamentalMetric.metric_id`集合との
一致を確認し31/31成功(検証Script自身の初回実装ミス——`source.source_id`
にv2マーカーが付くという誤った仮定——を修正した上での結果、Production
Code自体に問題は無かった)。`UPSTREAM_RAW_ADDRESSABILITY_GAP`には該当
しない。

### Tests(§36-40)

新規: `13_tests/test_evidence_registry.py`(16件、Register/Get/All/
Fresh Instance Reload/Datetime Timezone/Enum/Date/Tuple/SourceMetadata
Round-Trip・Duplicate ID Reject・Malformed JSON Fail Closed)。既存
`13_tests/test_valuation_historical_context.py`拡張(Same-Month PIT
Guard・ID Collision(同一price_date異なるsource_version_id→ID相違、
同一Fact→Deterministic同一ID、Current/Historical非衝突)・Parent
Existence Hardening(Missing Registry Node/Wrong Entity/Wrong
Capability/Wrong Layer/Wrong Type/Future available_at、各々Reject)、
既存`13_tests/test_market_calendar.py`(`verified_complete_daily_
coverage=False`Reject)・`13_tests/test_data_sources.py`(Verify Opt-in
Default/Internal Gap Fail Closed)へ追加。

### Verification(§43)

- `ruff check`/`ruff format --check`(対象10ファイル): 全PASS。
- `mypy`(Production 9ファイル: `lib/market_calendar.py`・`lib/registry/
  evidence_registry.py`・`lib/registry/provenance.py`・`lib/data_
  sources/convert.py`・`lib/valuation/model.py`・`builder.py`・
  `evidence.py`・`historical_context_builder.py`・`historical_context_
  evidence.py`): Success、0 issues。
- `pytest`(`13_tests/`Full Suite): 1237/1238 PASS。唯一の失敗は
  `test_protected_path_hook.py::test_hook_warns_on_protected_screening_
  tool_paths`で、D0074以来の既知Windows/Japanese Username Hook
  Environment Issue(今回のScopeと無関係)。

### Existing Valuation Regression(§33)

D0077 Actual PER(≈7.2853473)・D0084 Current FY Forecast PER
(≈9.9192618)・D0086 Same-period YoY・D0089 Historical Statisticsの
いずれも本Round実測でD0089時点から不変であることを確認した。

### Do Not(§44遵守確認)

Peer・Consensus・Valuation Interpretation・Expected Return・Decision
Engine・Forward Historical Context・Same-Regime Context v2・新Provider・
新Fetchのいずれにも着手していない。H0001 Locked Testは実行していない。
Immutable Raw Snapshotは無変更、既存`02_company_research/7203_Toyota_
Motor/`Runtime Directoryも無変更。

### Persistence / Commit対象

`lib/registry/evidence_registry.py`(新規)・`lib/registry/provenance.py`
(D0089から無変更、Import一覧確認のみ)・`lib/data_sources/convert.py`・
`lib/market_calendar.py`・`lib/valuation/evidence.py`・`lib/valuation/
historical_context_builder.py`・`lib/valuation/historical_context_
evidence.py`・`13_tests/test_evidence_registry.py`(新規)・`13_tests/
test_valuation_historical_context.py`・`13_tests/test_market_calendar.py`
・`13_tests/test_data_sources.py`・このDECISIONS.md追記をCommit対象と
する。Acceptance用EvidenceRegistry/ProvenanceStore/ResearchArtifact
Registry JSONL(Isolated Runtime Directory、Repo外)・Scratch Script・
Local Snapshot・`02_company_research/7203_Toyota_Motor/`はいずれも
Commit対象外。

## D0091 — Stage 3.15.2: Exact Relation Persistence + Full Upstream
Provenance Closure(D0090残存4件のClosure、Stage 3.15 End-to-End完了)

D0090の有効な成果(Historical Sample n=30・Regime 12/12/6・統計値・
EvidenceRegistry・Calendar Completeness Hardening・Same-Month PIT
Guard・DataGap群・Confidence/Conclusion)は全て維持したまま、実装後
Reviewで残っていた4件を最小変更で閉じた。**本Roundはmain自身が同期実行
した(fork/Agent Tool不使用)。**

### 監査来歴についての訂正(§25-27、事実通り正確に記載)

このSession内で「Codex Residual Audit」という名の自動化Auditツールを
実行した記録は無い(D0089時点で確認したのと同じ制約)。したがって今回の
指示文が挙げた4件のFindingsは「実行済みAuditの成果物」としてではなく、
実装完了後のReviewで指摘された事項として記録する。

先行Auditの正確な`FINAL_VERDICT`(D0089見出しの`READY_WITH_GUARDS`と
D0089本文中の`NEEDS_SAMPLE_ARTIFACT`が相互に矛盾している点)についても、
Repository内に原本またはImmutable Referenceが存在しないため、
**`UNRESOLVABLE_FROM_REPO`**として記録する(どちらか一方をRepository
Verified Factとして断定しない)。

D0090の`STATUS=SUCCESS`/`FINAL_STAGE_3_15_STATUS=Production化完了`は、
`RESEARCH_ARTIFACT_RELATION_PERSISTENCE_GAP`を認識した状態での表現として
Overstatedだったため、**`D0090_SUCCESS_STATUS=SUCCESS_OVERSTATED`**、
「Stage 3.15はD0091まで未完了だった」として記録する。D0089/D0090自体は
Rewriteしない。

### Closed Findings(4件)

1. **Exact EvidenceRelation Persistence**: `EvidencePacket.relation_
   assignments`(新規Field)+ `lib/registry/evidence_packet_registry.py`
   (新規)。
2. **New Production ArtifactのCurrent PER v2統一**: 新規77-Evidence
   Artifactでは`latest_reported_fy_per_to_evidence_v2()`を使用。
3. **PER → Price / EPS persisted Provenance edges**: 31+31件を実際に
   `ProvenanceStore`へ永続化(以前は再照会による解決可能性の確認のみで、
   Edge自体は永続化されていなかった)。
4. **D0089/D0090 Audit Verdict Provenance訂正**: 上記参照。

### Architecture(§2-9、Relation Persistence)

- `lib/evidence/packet.py`: `EvidenceRelationAssignment`(`evidence_id`+
  `relation`の最小Immutable Pair、Codex Option C——Relationを
  `EvidenceRecord`の属性にもせず、`ResearchArtifact`への直接埋め込みも
  せず、`EvidencePacket`とEvidenceの関係として保持)。`EvidencePacket.
  relation_assignments: tuple[EvidenceRelationAssignment, ...]`(既定
  空Tuple、Legacy Packet後方互換)。
- **Critical Fix(実装中に発見・訂正)**: 当初実装は`conflicting_
  evidence_ids`で上書きされたEvidenceについてAssignmentを一切作らない
  設計にしてしまい、Callerが`relations`へ明示指定したExact Relation
  (例: `SUPPORTS`)を消失させていた。修正後は、Conflict Overrideは
  最終的な**Bucket**だけを`contradictory_evidence`へ強制し、Assignment
  自体はCallerが指定したExact Relationをそのまま保持する
  (`relations`にもConflictingにも一切現れないEvidenceのみ、真にAssignment
  を持たない)。
- `EvidencePacket.__post_init__` Consistency Guard: `relation_
  assignments`が空でない場合のみ実行(Legacy Packet後方互換)。(1)
  `evidence_id`重複無し、(2)`included_evidence_ids`に存在、(3)
  `contradictory_evidence`に存在するEvidenceはBucket一致検証を免除
  (Conflict Overrideにより通常の`_RELATION_TO_FIELD`対応Bucketとは
  異なる場所へ配置されるため)、(4)非`contradictory_evidence`の場合は
  Relationに対応するBucketへの実在を検証、(5)Assignmentが無い
  `included_evidence_id`は`unknowns`以外のBucket(`contradictory_
  evidence`を除く)に存在しないことを検証。
- `build_evidence_packet()`: `relation_assignments`をBucket決定と同時に
  Deterministicに導出(既存Bucket振り分けLogicと1箇所で同期、不整合が
  構造的に起こり得ない)。
- `lib/registry/evidence_packet_registry.py`(新規): `EvidencePacket
  Registry`(Append-only JSONL、既存3 Registryと同じPattern)。
  `record()`/`get()`/`all()`/`require()`のみ。`relation_assignments`
  含め全FieldをLosslessにRound-Trip(Enum復元・Tuple復元・Datetime
  Timezone保持)。

### Current PER v2 Policy(§13-17)

既存v1 API(`latest_reported_fy_per_evidence_id()`/`latest_reported_fy_
per_to_evidence()`)は無変更(Production Code変更なし、既存Persisted
Artifact`research_artifacts.jsonl`の参照を壊さない)。新規に構築する
77-Evidence Artifactでは、Current Actual PER Evidenceに
`latest_reported_fy_per_to_evidence_v2()`を使用し、Historical Context
BuilderがInternal生成する`current_per_observation_id`(既にv2形式)と
同一の`evidence_id`(`EVID_LATEST_REPORTED_FY_PER_V2_7203_2024-11-14_
ENV_7203_20240424575411_eps`)を共有することを実測で確認した(§15の
「Current PER included Evidence == Context current parent」要件)。
新規EvidenceRegistryにはv1形式のCurrent PER Evidenceを一切登録して
いない(実測で確認、`V1_CURRENT_PRESENT_IN_NEW_REGISTRY=False`)。

### PER → Price/EPS Provenance Edges(§18-24)

既存D0077 Natural-Key Pattern(`test_valuation_evidence_traces_to_
both_price_and_eps_parents`)をそのまま再利用。新規Production Code
追加は不要だった(Orchestration側で`ProvenanceStore.add_link()`を
呼ぶだけで足りた)。

```
from_type="price_bar", from_id=f"{entity_code}:{price_date.isoformat()}",
to_type="valuation_evidence", to_id=<v2 PER evidence_id>

from_type="fundamental_source_version", from_id=source_version_id,
to_type="valuation_evidence", to_id=<v2 PER evidence_id>
```

31件のv2 PER(30 Historical + 1 Current)全件について実際にEdgeを
`ProvenanceStore`へ永続化した(以前のD0090は再照会による解決可能性の
確認のみで、Edge自体を永続化していなかった)。

### Real 7203 Acceptance(main自身が同期実行、fork不使用)

Isolated Runtime Directory(Repo外、`02_company_research/7203_Toyota_
Motor/`は無変更)。Process A(構築・永続化)とProcess B(別`python.exe`
呼び出し、Genuine Subprocess境界)はBash Toolから直接起動した。

**実測構成(既存Production Converterをそのまま使用、新規実装なし)**:
P&L 16(`source_version_to_evidence_market_public_at()`、sales/
operating_profit/net_profit/ordinary_profit/eps)・Cash Flow 12・
Balance Sheet 12(いずれも`financial_quality_metric_to_evidence_
market_public_at()`)・Guidance 12(`guidance_metric_to_evidence_
market_public_at()`)・Positioning 20構築(2024-11-15分2件が
`available_at=15:30 > as_of=15:00`でPIT Filter除外、18 Usable)・
Valuation 2(Current FY Company Forecast PER≈9.919261822376009227220
299885、v1無変更 + Current Actual PER≈7.285347324698037929715253867、
v2使用)・Same-Period YoY 4・Historical Context 1 = **77 Included
Evidence**(D0086/D0090と完全一致)。

**EvidenceRegistry**: `ARTIFACT_INCLUDED_EVIDENCE_COUNT=77`・
`LINEAGE_ONLY_HISTORICAL_PER_COUNT=30`(v2 Identity、77側とID重複
無し)・`TOTAL_UNIQUE_EVIDENCE_REGISTRY_NODES=107`(77+30、実測。107を
Hard-codeせず実際のUnique Evidence IDsから算出した結果が107と一致
した)。

**Provenance**: `CONTEXT_TO_PER_EDGES=31`・`PER_TO_PRICE_EDGES=31`・
`PER_TO_EPS_EDGES=31`(全てPersisted、実測)。

**Historical数値回帰(ゼロ差分)**: sample_count=30、Regime 12/12/6、
historical_min=6.947860304968027545499262174、historical_median=
10.23607659698874433562344686、historical_max=21.128879478464367303
72764250、current_percentile=3.333333333333333333333333333、
current_minus_historical_median=-2.950729272290706405908192993。
D0077 Actual PER・D0084 Forecast PER・D0086 YoY・D0090 EvidenceRegistry
Semantics・Calendar/PIT Hardeningのいずれも不変であることを実測で確認。

### Fresh Process Acceptance(Process B、全項目PASS)

1. Artifact解決、`included_evidence_ids`=77件。
2. 77/77がEvidenceRegistry経由で解決(失敗0件)。
3. Historical Context Evidenceは77件に含まれ、解決可能。
4. `parents_of()`が31 Linkを返し、31件全ての`from_id`が解決。
5. 手動構造再検証(FACT/DERIVED/VALUATION/entity/PIT、31件全て適合)
   に加え、**Production関数`verify_historical_context_provenance()`
   本体をFresh Process内で、Read-only Snapshotから再導出した同一
   Recordに対して実行しPASS**(D0090の「再照会成功だけでPASS扱い」を
   避け、実際のProduction Verificationロジックを通した)。
6. Historical Coverage MISSING・Source Vintage UNVERIFIED、両DataGapが
   `data_gaps`にTopic一致で存在。
7. `data_confidence=LOW`・`evidence_confidence=MEDIUM`・`research_
   confidence=LOW`・`conclusion=INCONCLUSIVE`がPersisted JSONLから
   一致。
8. **Exact Relation Recovery**: `ResearchArtifact.evidence_packet_id`
   → `EvidencePacketRegistry`→`relation_assignments`という経路で、
   Historical Context Evidenceの正確なRelationを直接復元し
   `EvidenceRelation.NEUTRAL`であることを確認した(Bull/Base/Bear
   Absenceからの推論ではなく、`EvidencePacketRegistry`からの直接
   取得)。D0090の`RESEARCH_ARTIFACT_RELATION_PERSISTENCE_GAP`はこれで
   解消。
9. `PER_TO_PRICE_EDGES`/`PER_TO_EPS_EDGES`ともに31件全てが実際に
   `ProvenanceStore`から取得でき(Persisted Edgeそのものの確認)、かつ
   各Edgeの`from_id`(Price: `entity:date`、EPS: `source_version_id`)を
   Local Snapshotへ再照会し31/31・31/31で実在を確認した(Persisted
   Edge + Raw Addressabilityの両方を確認、`UPSTREAM_RAW_ADDRESSABILITY_
   GAP`には該当しない)。
10. Historical数値回帰、全項目ゼロ差分で再確認。

**Explicit UNKNOWN/Omittedの区別(§12/§33)**: 実データの77-Evidence
Artifactでは全EvidenceがNEUTRAL(このRoundはMeasurement Onlyであり
Hypothesisに対するSUPPORTS/CONTRADICTS等の判定を一切行っていないため、
自然にNEUTRAL以外の状態が発生しない)。Explicit UNKNOWN/Omittedの区別
そのものはSynthetic Test(下記)で個別に検証済みであり、実データ
Acceptanceでの発生有無とは独立して機能を確認している。

### Tests(§33-36)

新規: `13_tests/test_evidence_relation_assignment.py`(11件、NEUTRAL/
UNKNOWN/Omitted区別・SUPPORTS/CONTRADICTS/ALTERNATIVE_EXPLANATION
Round-Trip・Conflict Override時のExact Relation保持・Consistency
Guard各種Reject)・`13_tests/test_evidence_packet_registry.py`(17件、
Register/Get/All/Fresh Instance Reload・Datetime/Enum/Tuple Round-
Trip・Legacy Packet後方互換・Duplicate Reject・Malformed JSON Fail
Closed・Required Regression A/B/C/D全件)。全てPASS。

### Verification(§39)

- `ruff check`/`ruff format --check`: 全PASS。
- `mypy`(`lib/evidence/packet.py`・`lib/registry/evidence_packet_
  registry.py`): Success、0 issues。
- `pytest`(`13_tests/`Full Suite): 1265/1266 PASS。唯一の失敗は既知の
  Windows/Japanese Username Hook Environment Issue(Scope外)。

### Do Not(§40遵守確認)

Peer・Consensus・Valuation Interpretation・Expected Return・Decision
Engine・Same-Regime Context v2・Forward Historical Context・新
Provider・新Fetchのいずれにも着手していない。H0001 Locked Testは実行
していない。Immutable Raw Snapshot・既存`02_company_research/7203_
Toyota_Motor/`Runtime Directoryはいずれも無変更。

### Persistence / Commit対象

`lib/evidence/packet.py`・`lib/registry/evidence_packet_registry.py`
(新規)・`13_tests/test_evidence_relation_assignment.py`(新規)・
`13_tests/test_evidence_packet_registry.py`(新規)・このDECISIONS.md
追記をCommit対象とする。Isolated Runtime DirectoryのRegistry JSONL・
Scratch Script・Local Snapshot・`02_company_research/7203_Toyota_
Motor/`はいずれもCommit対象外。

## D0092 — Stage 3.15.3: Repository-Verifiable Closure(D0091 Runtime
Acceptanceの4件Findingsをrepository自身で再現・独立検証可能な形へ固定、
Stage 3.15完了)

D0091でRuntime Acceptanceとして確認できたStage 3.15 Semanticsを、
Repository自身が再現・独立検証できるProduction Code + Committed Tests +
Reproducible Acceptance Harnessとして固定した。**本Roundもmain自身が
同期実行した(fork/Agent Tool不使用、D0091からの継続方針)。**新しい
Research Capabilityは追加していない。

### 監査来歴についての訂正(継続方針)

D0091と同じ理由により、今回の4 Findings(§2-25)も「実行済みCodex Final
Closure Audit」の成果物としては記録しない(このSession内で該当する自動
Audit Toolを実行した記録は無い)。実装後Reviewで指摘された事項として
正直に記録する。D0089/D0090はRewriteせず、そのまま維持する。

### Closed Findings(4件)

**A. Tracking State Ambiguity**: `relation_assignments == ()`が
「Legacy(Tracking概念自体が無い)」と「Tracked済み・全Evidence Omitted」
の両方を意味していた問題。`EvidencePacket.relation_assignments_tracked:
bool = False`(新規Field)で解消。

**B. Packet Schema Integrity**: Tracked Packetを直接構築した場合、
Ghost Bucket ID・同一IDの複数Bucket出現・Conflict Bucketと通常Bucketの
二重登録等の矛盾状態を防ぐ機構が無かった問題。Strong Final Bucket
Partition Contract(§8/§9)で解消。

**C. Persisted Upstream Edge Wiring**: D0091 Real AcceptanceではPER→
Price/PER→EPSのProvenance EdgeをOrchestration Scratchが直接手書き
していた問題。`lib/valuation/provenance.py`(新規、Production Helper)
で解消。

**D. Current PER v2 Structural Policy**: 将来Callerが誤ってv1 Current
PER EvidenceをNew ResearchArtifactへ混入させても検出できなかった問題。
`build_research_artifact()`自身のGuardで解消。

### Finding A: Relation Tracking Marker(§2-6)

`lib/evidence/packet.py`: `EvidencePacket.relation_assignments_tracked:
bool = False`(既定、後方互換)。

- `False`かつ`relation_assignments`が非空: fail closed(Tracking Marker
  不整合)。
- `False`かつ`relation_assignments`が空: 許容(Legacy Packet、既存
  Consistency Guardを一切実行しない)。
- `True`かつ`relation_assignments`が空: 許容(「Trackした結果、全
  EvidenceがOmittedだった」、Legacyとは意味的に区別される)。
- `True`かつ非空: Strong Final Bucket Partition Contract(下記)を全て
  検証。

`build_evidence_packet()`は常に`relation_assignments_tracked=True`を
設定する(新規構築されるPacketは全てExact Relationを追跡する)。
`EvidencePacketRegistry`は`relation_assignments_tracked`Fieldを永続化し、
旧JSON(Field自体が無い、D0091以前に永続化されたPacket)は`False`として
Restoreする(後方互換)。

### Finding B: Strong Final Bucket Partition Contract(§7-11)

`relation_assignments_tracked=True`のPacketについて、`EvidencePacket.
__post_init__`が以下を全てfail closedで検証する(`tracked=False`の
Legacy Packetでは実行しない、後方互換維持):

1. Bucket内Duplicate禁止。
2. 全Bucket ID ⊆ `included_evidence_ids`(Ghost Bucket ID Reject)。
3. 1 Evidence IDはExactly One Final Bucketにのみ存在(複数Bucket同時
   所属をReject)。
4. `union(全5 Bucket) == set(included_evidence_ids)`(未分類Evidence
   禁止)。
5. Relation/Final Bucket対応(`SUPPORTS→positive`等)——ただし
   `contradictory_evidence`所属のEvidenceはConflict Overrideにより
   この対応検証を免除する(`EvidenceRelation`のいかなる値からも
   `contradictory_evidence`へは到達しないため、直交する別概念として
   扱う、D0091 Critical Fixからの継続)。
6. Assignment無しかつ`contradictory_evidence`にも無いEvidenceは
   `unknowns`以外のBucketに存在しない。

`build_evidence_packet()`はBucket決定とAssignment決定を同一Logicから
Deterministicに導出するため、この関数経由で構築されたPacketは常に
Partition Contractを満たす(直接構築(Direct Dataclass Construction)を
迂回した誤用のみを検知する設計)。

### Finding C: Production Upstream Provenance Helper(§12-24)

`lib/valuation/provenance.py`(新規):

- `register_latest_reported_fy_per_upstream_provenance(*, record,
  evidence, provenance_store)`: 1件のv2 PER Evidenceについて、Price
  Parent(`from_type="price_bar"`、`from_id=f"{entity_code}:
  {price_date}"`)・EPS Parent(`from_type="fundamental_source_
  version"`、`from_id=source_version_id`)のEdgeを`ProvenanceStore`へ
  永続化する。書き込み前に`_validate_latest_reported_fy_per_evidence()`
  (FACT/DERIVED/VALUATION/Entity一致/v2 Identity一致/Available_at一致)
  をfail closedで検証。既存D0077 Natural-Key Pattern(`test_valuation_
  evidence_traces_to_both_price_and_eps_parents`)をそのまま再利用、
  新規Raw Registry・新規ID体系は追加していない。
- `register_historical_context_provenance_bundle(*, context_record,
  context_evidence, current_record, current_evidence, historical_
  records, historical_evidences, evidence_registry, provenance_
  store)`: 31件(Context→PER 30 Historical + 1 Current)のFull Wiringを
  1回で行う薄いBundle Helper。書き込み開始前に件数・ID対応・Entity
  一致・EvidenceRegistry実在を全て検証してからLinkを書き込む
  (Provenance StoreはAppend-only・Rollback不可のため、Partial Writeを
  最小化する設計)。書き込み後、既存`verify_historical_context_
  provenance()`を実行して最終確認する。

Duplicate Upstream登録は、`link_id`が`evidence.evidence_id`から
Deterministicに導出されるため、既存`ProvenanceStore.add_link()`の
`AppendOnlyViolationError`がそのまま伝播する(新しいException型は
追加していない)。

### Finding D: New Artifact v1 Current PER Guard(§20-24)

`lib/valuation/evidence.py`: `is_latest_reported_fy_per_evidence()`/
`is_latest_reported_fy_per_v2_evidence()`(新規Helper、`source.source_
type`・`evidence_id` Prefixで判定、Free-form Parsingではない)。

`lib/evidence/research_artifact.py::build_research_artifact()`:
`evidence_pool`にLATEST_REPORTED_FY_PER(Current Actual PER)のv1
Evidenceが含まれる場合、fail closedで`ValueError`(新規構築Guard)。

**既存v1 Artifactへの非影響を構造的に保証**: `ResearchArtifactRegistry`
によるReloadは`ResearchArtifact`Dataclassを直接復元するのみで
`build_research_artifact()`を一切経由しない——したがってこのGuardは
NEW CONSTRUCTIONのみに適用され、既に永続化済みのv1 Artifact
(`02_company_research/7203_Toyota_Motor/research_artifacts.jsonl`)の
Reloadには一切影響しない(構造的に無関係、Codeパスが完全に分離)。
既存v1 Converter API(`latest_reported_fy_per_to_evidence()`)自体は
削除していない。既存Test 1件(`test_research_artifact_accepts_
valuation_evidence_neutral_relation`)がv1経由で`build_research_
artifact()`を呼んでいたため、v2へ更新した(このGuard導入により
必然的に必要になった最小限の変更)。

### Reproducible Acceptance Harness(§26-35)

`scripts/verify_stage3_15_7203_closure.py`(新規、Repository Commit):
既存Local Snapshotが存在する環境であればNetwork Fetchなしに、D0090/
D0091のReal 7203 Acceptanceを再現できる正式なRead-only Harness。
Scratchからのlogic Copy-Pasteは行わず、既存Production API(Parser・
A-Path Fundamentals Converter・Valuation Builder・v2 Evidence
Converter・Historical Context Builder・`lib.valuation.provenance`・
`EvidenceRegistry`・`EvidencePacketRegistry`・`ProvenanceStore`・
`ResearchArtifactRegistry`・`build_research_artifact()`)を呼ぶ薄い
Orchestrationのみで構成した。`--mode build`(Process A相当)/`--mode
verify`(Process B相当)の2モード、`--snapshot-root`/`--output-dir`を
明示指定可能(既定は安全なTemp Directory、`02_company_research/`等の
危険なProduction Runtime Pathへは既定で書き込まない)。`as_of=2024-
11-15T15:00 JST`固定、H0001 Locked Testには一切触れない。Machine-
readable JSON SummaryをStdoutへ出力し、全項目PASS時のみExit Code 0。

**main自身によるReal 7203実行結果(§35、`--mode build`→`--mode
verify`を別々のPython Process呼び出しとして実行)**:

```json
{
  "status": "PASS",
  "artifact_evidence_count": 77,
  "lineage_only_count": 30,
  "unique_evidence_count": 107,
  "context_to_per_edges": 31,
  "per_to_price_edges": 31,
  "per_to_eps_edges": 31,
  "price_raw_resolved": 31,
  "eps_raw_resolved": 31,
  "context_relation": "NEUTRAL",
  "relation_assignments_tracked": true,
  "current_per_artifact_id": "EVID_LATEST_REPORTED_FY_PER_V2_7203_2024-11-14_ENV_7203_20240424575411_eps",
  "context_current_parent_id": "EVID_LATEST_REPORTED_FY_PER_V2_7203_2024-11-14_ENV_7203_20240424575411_eps",
  "v1_current_present": false,
  "historical_sample_count": 30,
  "numeric_regression": "ZERO_DIFF",
  "confidence": {"data": "LOW", "evidence": "MEDIUM", "research": "LOW"},
  "conclusion": "INCONCLUSIVE",
  "failures": []
}
```

`current_per_artifact_id == context_current_parent_id`(Current PER
Shared Node、実測で確認)。`unique_evidence_count=107`(77+30、実測、
Hard-code無し)。Historical数値回帰はD0089/D0090実測値とゼロ差分
(`historical_min/median/max`・`current_percentile`・`current_minus_
historical_median`いずれも完全一致)。

### 標準Test Suiteとの分離(§34)

`scripts/verify_stage3_15_7203_closure.py`は`13_tests/`配下に存在せず、
既存標準Test Suite(`pytest 13_tests/`)から一切参照されない——したがって
「標準Test SuiteがUser Local Snapshotへ依存しない」という要件は構造的に
既に満たされている(新規に追加すべきSynthetic Fixture Testは無いと
判断した、Harnessを構成する個々のProduction関数自体は既存Test群で
別途Coverage済み)。

### Tests(§11、§17-18)

新規: `13_tests/test_valuation_provenance.py`(9件、31/31/31 Committed
Deterministic Integration Test・Historical Count Mismatch・Wrong PER
Evidence ID・Wrong Entity・Wrong Capability・Duplicate Historical
Evidence・Fake Parent Evidence・Duplicate Upstream Registration・v1
Evidence Reject、各々Fail Closed確認)。既存`13_tests/test_evidence_
relation_assignment.py`拡張(Ghost Bucket ID・Multi-Bucket・Bucket内
Duplicate・未分類Evidence・Relation/Bucket不整合・Tracking Marker
不整合、各々Reject。Conflict+SUPPORTS/NEUTRAL/Omitted、各々Final
Bucket=Contradictory OnlyでPass)。既存`13_tests/test_evidence_packet_
registry.py`・`13_tests/test_valuation_latest_reported_fy_per.py`
(v1/v2 Guard追加分)へも追加。全てPASS。

### Post-Commit Control Flow再検証(Early-Return Semantics)

D0092 Commit後、`EvidencePacket.__post_init__()`のEarly-Return条件が
`relation_assignments`(Tupleの中身)ではなく`relation_assignments_
tracked`(Marker)で判定されているかを実ファイルで直接再確認する依頼を
受けた。確認の結果、実装(`if not self.relation_assignments_tracked:
... return`)は既に要求通り正しく、`relation_assignments_tracked=True`
かつ`relation_assignments=()`(Tracked All-Omitted)のPacketは正しく
Early Returnを迂回し、Strong Final Bucket Partition Contractを必ず
通過することを実行時にも確認した(疑われたBugは実在しなかった)。

念のため、`13_tests/test_evidence_relation_assignment.py`へ以下5件の
明示的なA-E Regression Testを追加した(既存Testでも同じCode Pathは
Cover済みだったが、Early-Return Semanticsそのものを直接固定する目的):

- A: `tracked=True`・`assignments=()`・`unknowns=(E1,)` → PASS
- B: `tracked=True`・`assignments=()`・`positive=(E1,)`のみ → REJECT
- C: `tracked=True`・`assignments=()`・全Bucket空 → REJECT
- D: `tracked=True`・`assignments=()`・同一IDが`unknowns`と`positive`両方
  → REJECT
- E: `tracked=False`・`assignments=()`・Legacy `positive=(E1,)` → PASS

全5件PASS(§34参照、既存26件と合わせて`test_evidence_relation_
assignment.py`は31件)。

### Verification(§38)

- `ruff check`/`ruff format --check`(対象10ファイル): 全PASS。
- `mypy`(Production 6ファイル: `lib/evidence/packet.py`・`lib/
  registry/evidence_packet_registry.py`・`lib/evidence/research_
  artifact.py`・`lib/valuation/evidence.py`・`lib/valuation/
  provenance.py`・`scripts/verify_stage3_15_7203_closure.py`):
  Success、0 issues。
- `pytest`(`13_tests/`Full Suite): 1291/1292 PASS。唯一の失敗は
  D0074以来の既知Windows/Japanese Username Hook Environment Issue
  (今回のScopeと無関係)。

### Historical Numeric / PIT Regression(§36-37)

sample_count=30・Regime 12/12/6・historical_min/median/max・current_
percentile・current_minus_historical_medianの全てがD0089/D0090実測値と
ゼロ差分。Same-Month PIT Guard・Calendar Completeness Hardening・
Available_at Semantics・Future Anchor Exclusion・DataGap Semanticsも
全て不変であることを確認した。

### Do Not(§40遵守確認)

Peer・Consensus・Valuation Interpretation・Expected Return・Decision
Engine・Same-Regime Context v2・Forward Historical Context・新
Provider・新Fetchのいずれにも着手していない。H0001 Locked Testは実行
していない。Immutable Raw Snapshot・既存`02_company_research/7203_
Toyota_Motor/`はいずれも無変更。

### Persistence / Commit対象

`lib/evidence/packet.py`・`lib/registry/evidence_packet_registry.py`・
`lib/evidence/research_artifact.py`・`lib/valuation/evidence.py`・
`lib/valuation/provenance.py`(新規)・`scripts/verify_stage3_15_7203_
closure.py`(新規)・`13_tests/test_evidence_relation_assignment.py`・
`13_tests/test_evidence_packet_registry.py`・`13_tests/test_valuation_
latest_reported_fy_per.py`・`13_tests/test_valuation_provenance.py`
(新規)・このDECISIONS.md追記をCommit対象とする。Raw Data・Isolated
Runtime DirectoryのRegistry JSONL・Acceptance Temp Output・`02_
company_research/7203_Toyota_Motor/`はいずれもCommit対象外。

## D0093 — Stage 3.15.4: Final Acceptance Harness Assertion Closure
(D0092 Harnessの唯一の残存Gap——実測はしていたがPASS/FAIL判定に使って
いなかった5項目——をVerify-Side Assertionとして閉じる、Stage 3.15
Repository-Verifiable Acceptance Contract完成)

D0092で構築した`scripts/verify_stage3_15_7203_closure.py`は、
`lineage_only_count`・`unique_evidence_count`・Current PER Shared
Node・Current PER Exact Value・Regime Observation Countsの5項目を
Machine-readable Summaryへ実測値として出力していたが、いずれも
`check()`(PASS/FAIL判定)には使っていなかった——将来これらの値が
崩れても`status="PASS"`のままになり得るというGapを、実装後Review
(D0089以降と同じ理由により、本Sessionで実行した特定のAudit Toolの
成果物としてではなく、指摘事項として記録する)で特定した。**Production
Semantics(`lib/evidence/*`・`lib/valuation/*`・`lib/registry/*`・
Historical Context Model/Builder・PIT Logic・Calendar Logic・Evidence
ID・Artifact Schema・Provenance Semantics)は一切変更していない**——
対象は`scripts/verify_stage3_15_7203_closure.py`の`_verify()`関数のみ。

### 追加したVerify-Side Assertion(5件)

いずれも「Summaryへ既に書き出された値の自己比較」ではなく、Fresh
Processで`EvidenceRegistry`/`ProvenanceStore`からReloadした値、または
Read-only Local SnapshotからRederiveした`LatestReportedFyPerHistorical
ContextRecord`の実測値を、Stage 3.15 Acceptance Contract上のExpected
Test Value(Production Business Logicへは埋め込まない、Harness専用の
Module-level定数)と比較する:

1. `lineage_only_historical_per_count`: `lineage_only_historical_per
   == 30`(実測Count、`_EXPECTED_LINEAGE_ONLY_HISTORICAL_PER_COUNT`)。
2. `total_unique_evidence_nodes`: `EvidenceRegistry.all()`から求めた
   実測Unique Node数 `== 107`(`_EXPECTED_TOTAL_UNIQUE_EVIDENCE_NODES`)。
3. `current_per_shared_node`: Artifact内のCurrent PER Evidence ID
   (`current_per_artifact_id`、Fresh Reload由来)と、Rederiveした
   `rederived_context.current_per_observation_id`が厳密に同一Evidence
   IDであることを`==`で検証(Summary表示のみだった状態から、実際の
   Fail Closed判定へ格上げ)。
4. `current_per_exact_regression`: `rederived_context.current_per ==
   Decimal("7.285347324698037929715253867")`(`_EXPECTED_CURRENT_PER`、
   Decimal同士のExact Comparison、floatへの変換は一切行わない)。
5. `regime_observation_counts_12_12_6`: `rederived_context.
   denominator_regimes`(Production Model、`DenominatorRegimeSummary.
   fiscal_period_end`/`.observation_count`)から直接算出したDictが
   `{date(2022,3,31):12, date(2023,3,31):12, date(2024,3,31):6}`
   (`_EXPECTED_REGIME_OBSERVATION_COUNTS`)と一致することを検証
   (文字列のFree-form Parseはしていない、型付きFieldから直接算出)。

`rederived_context`が`None`の場合(Historical Contextの再導出自体が
失敗した場合)は、上記3-5すべてを無条件でFail Closedにする(`else`分岐、
Silent Skipしない)。

### Machine-readable Summary拡張

既存Fieldは削除せず、`current_per`(Decimalの文字列表現)・
`regime_counts`(ISO日付文字列→件数のDict)・`current_per_shared_node`
(bool)を追加した。`status`は全`check()`結果(既存+今回追加5件)の
論理積に依存する——1件でも失敗すれば`status="FAIL"`・Exit Code非0。

### Negative Assertion Sanity(§12、実データ改変なしのCode Review確認)

各Assertionは固定Expected値との厳密な`==`比較であるため、以下は
構造的に保証される(実データを意図的に壊すNegative Testは実施して
いない、Section 10の指示通りHarness Code自体のInspectionと実際の
Build/Verify実行でAcceptanceとした):

- `unique_evidence_count`が108等107以外の値であれば
  `total_unique_evidence_nodes` Check が必ずFailする。
- `current_per_artifact_id`と`rederived_context.current_per_
  observation_id`が1文字でも異なれば`current_per_shared_node`が
  必ずFailする。
- `current_per`がDecimalとして1桁でも異なれば(1 ulp相当)
  `current_per_exact_regression`が必ずFailする。
- Regime件数が12/12/6以外(例: 12/11/7)であれば、Dict Equality
  比較により`regime_observation_counts_12_12_6`が必ずFailする。

### Real 7203 Harness Acceptance(main自身が同期実行、fork/subagent
不使用、Process A→別Python Process起動のProcess B)

```json
{
  "status": "PASS",
  "artifact_evidence_count": 77,
  "lineage_only_count": 30,
  "unique_evidence_count": 107,
  "context_to_per_edges": 31,
  "per_to_price_edges": 31,
  "per_to_eps_edges": 31,
  "price_raw_resolved": 31,
  "eps_raw_resolved": 31,
  "context_relation": "NEUTRAL",
  "relation_assignments_tracked": true,
  "current_per_artifact_id": "EVID_LATEST_REPORTED_FY_PER_V2_7203_2024-11-14_ENV_7203_20240424575411_eps",
  "context_current_parent_id": "EVID_LATEST_REPORTED_FY_PER_V2_7203_2024-11-14_ENV_7203_20240424575411_eps",
  "current_per_shared_node": true,
  "v1_current_present": false,
  "historical_sample_count": 30,
  "current_per": "7.285347324698037929715253867",
  "regime_counts": {"2022-03-31": 12, "2023-03-31": 12, "2024-03-31": 6},
  "numeric_regression": "ZERO_DIFF",
  "confidence": {"data": "LOW", "evidence": "MEDIUM", "research": "LOW"},
  "conclusion": "INCONCLUSIVE",
  "failures": []
}
```

Exit Code=0を実測で確認した。5件の新規Assertion全てが実際にPASSした
上でのGreen(以前のようにSummary値の存在だけでPASSしているのではない
ことを確認済み)。

### Tests

Harness Assertion Logic自体は`_verify()`内にInlineされたCheck Collector
であり、既存Test構造から独立してTargeted Unit Test化するにはHarness
全体のRefactorが必要になる(要件v1 §10で明示的に「このためだけに大規模
Refactorしない」と指定されたため、実施していない)。Section 10の代替
条件(「Production Harness Code Inspection + Real Build/Verify
Execution」)に従い、Code ReviewとReal 7203 Real Executionの両方で
Acceptanceを行った(上記Negative Assertion Sanity参照)。既存
`13_tests/`側の変更は無い(Production Semantics無変更のため、既存Test
群への影響も無い)。

### Verification

- `ruff check`/`ruff format --check`(`scripts/verify_stage3_15_7203_
  closure.py`): 全PASS。
- `mypy`(同ファイル): Success、0 issues。
- `pytest`(`13_tests/`Full Suite): 1296/1297 PASS。唯一の失敗は
  D0074以来の既知Windows/Japanese Username Hook Environment Issue
  (今回のScopeと無関係)。

### Do Not(遵守確認)

`lib/evidence/*`・`lib/valuation/*`・`lib/registry/*`・Historical
Context Model/Builder・PIT Logic・Calendar Logic・Evidence ID・
Artifact Schema・Provenance Semanticsはいずれも無変更(D0092
Production実装のFreezeを維持)。Peer・Consensus・Valuation
Interpretationへは着手していない。H0001 Locked Testは実行していない。
D0089/D0090/D0091/D0092はRewriteしていない。

### Persistence / Commit対象

`scripts/verify_stage3_15_7203_closure.py`・このDECISIONS.md追記のみを
Commit対象とする。Isolated Runtime DirectoryのRegistry JSONL・
Acceptance Temp Output・`02_company_research/7203_Toyota_Motor/`は
いずれもCommit対象外。

## D0094 — Stage 3.16: Research Bottleneck Remeasurement
(実装なし、Measurement/Prioritization専用ラウンド。Stage 3.15は
Frozen——変更していない。H0001は実行していない)

### 目的とMode

Real 7203 Research Artifact(as_of=2024-11-15 15:00 JST)は
Data Confidence=LOW / Evidence Confidence=MEDIUM / Research
Confidence=LOW / Conclusion=INCONCLUSIVEのまま。「次にPeer/Consensusへ
進む」ことを前提とせず、現在のDominant Research Bottleneckが実際に
何であるかを、既存Repository状態(Production Code・既存Local
Snapshot・既存Catalog Registration)の実測のみから診断した。**新機能は
一切実装していない**(Peer Comparison・Consensus・Disclosure Semantic
Extraction・Valuation Enhancement・新Provider・新Fetchのいずれも未実装)。

### Baseline(Real Harness、main自身がFresh Process Build→別Process
Verifyを同期実行、Network無し、Stage 3.15 Harnessは無変更のまま使用)

```json
{
  "status": "PASS",
  "artifact_evidence_count": 77,
  "lineage_only_count": 30,
  "unique_evidence_count": 107,
  "confidence": {"data": "LOW", "evidence": "MEDIUM", "research": "LOW"},
  "conclusion": "INCONCLUSIVE",
  "failures": []
}
```

Baseline Expected(77/30/107、LOW/MEDIUM/LOW、INCONCLUSIVE)と完全一致。
Regressionなし。

### Evidence Inventory(77件、実測)

Capability別: FUNDAMENTAL 56 / POSITIONING 18 / VALUATION 3。
Evidence Type別: 全77件がFACT(CLAIM/INTERPRETATION/OPINION/IDEAは0件)。
Layer別: NORMALIZED 52 / DERIVED 25。
Source Authority Class別: COMPANY_PRIMARY 52 / PRIMARY_OFFICIAL 25。
Originating Source: 全77件がJQUANTS_SOURCE_DATA(単一Provider)。
Relation(Packet実測): 全77件がNEUTRAL(`unknowns`バケット、
`relation_assignments_tracked=True`)——SUPPORTS/CONTRADICTS/
ALTERNATIVE_EXPLANATIONは1件も無い(Hypothesis自体をこのRoundでは
持たないAcceptance用Packetのため、これは既知の設計、regressionではない)。
Available_at範囲: 2024-02-06 13:25〜2024-11-14 15:30 JST。

FUNDAMENTAL 56件の内訳(Content文字列から実測、推測なし): P&L 16 /
CashFlow 12 / BalanceSheet 12 / Guidance 12 / Same-Period YoY Change 4。

### Evidence Independence Analysis(実測ベース)

FUNDAMENTAL 56件は、実際には**わずか4件の開示Envelope**
(ENV_7203_20241101509817・ENV_7203_20240130521611・
ENV_7203_20240724553908・ENV_7203_20240424575411、それぞれ2Q/3Q/1Q/FY
開示)から導出された行項目の集合であることを、`fundamentals_as_of()`の
実際の選択結果とEnvelope IDを突き合わせて確認した(14+14+14+10=52件、
Same-Period YoY 4件を除く)。**56件のEvidenceは56件の独立した確認ではなく、
実質4回の開示Event(独立情報源としてはC区分「同一開示からの反復測定」に
分類する)**。Same-Period YoY 4件はこの4件のうち2件の開示(当期・前期
同期間)を比較演算しただけであり、新しい情報源ではない(B区分「既存情報の
変換ビュー」)。

POSITIONING 18件(Turnover Value + Volume Moving Average、直近10営業日
Window)は、FUNDAMENTAL群とは異なる独立Source Family(市場Price Data、
D区分「市場由来のEvidence」)だが、18件自体は同一Price Seriesの
Rolling Window変換であり、隣接日同士は強く自己相関している(実質的な
独立情報量は18件よりはるかに少ない)。

VALUATION 3件(Current Actual PER・Current FY Company Forecast PER・
Historical Context)は、いずれもPrice(D区分)× 既にFUNDAMENTAL側で
数えたEPS(A/C区分)の組み合わせによるDerived Fact(B区分「既存情報の
変換ビュー」)であり、新しいSource Familyを追加しない。Historical
Contextは30件のLineage-only Historical PER(Registry内、Artifact
非包含)を持つが、これらも全て同じPrice Family × Fundamental Family
の再結合であり、独立した新情報源(E区分「外部比較情報」)ではない。

**結論**: 77件のEvidenceは、真に独立した情報源としては
「Company Disclosure(4開示Event)」と「Market Price(1 Series)」の
**2つの情報源Family**にほぼ集約される。E区分(外部比較情報、Peer/
Consensus等)は0件、F区分(不在)がPeer/Consensus/Disclosure Semantics
の3方向で該当する。

### DataGap Inventory(Artifactに実際に persisted された2件、実測)

1. topic="Historical Valuation Context Coverage (7203, ...)"、
   status=MISSING。制限対象: Historical Valuation Context次元。
   分類: MATERIAL(Historical Context自体はStrongに機能しているが、
   約2.4年という短いWindowはValuation次元の信頼性を制限する)。
2. topic="J-Quants Financial Summary Source Vintage Completeness"、
   status=UNVERIFIED。制限対象: Data Confidence(全FUNDAMENTAL Evidence
   の完全性の前提)。分類: BLOCKING(Data Confidence=LOWの直接的な
   原因の一つ、下記参照)。

Artifactに存在しないDataGap(Peer/Consensus/Disclosure Semantics
そのものについてのDataGapレコードは無い——これらはそもそも
Evidence Pool自体に一切含まれておらず、「取得したが不確実」ではなく
「取得を試みてすらいない」次元であるため、DataGapとしての表現対象
外だったと解釈する。Artifactに存在しないDataGapを新設してはいない、
実測結果のみ記録)。

### Confidence Bottleneck Decomposition

**DATA_CONFIDENCE=LOW**: 強み: FUNDAMENTAL 52件はCOMPANY_PRIMARY・
FACT・NORMALIZEDで、出典・時刻ともにPIT安全に追跡可能。弱み: Source
Vintage DataGap(UNVERIFIED)——「訂正前値が必ずHistorical Rowとして
残るか」を確認できていないため、このLabのRevision Historyが本当に
完全か(訂正が発生した場合に見落とさないか)を保証できない。実際に
現在ローカルにある4銘柄(7203/3626/6758/8056)のFinancial Summary
20行ずつを実測したが、いずれも訂正Row(重複Period Key)が1件も無く、
既存Local Dataからこの疑問を経験的に検証することも出来なかった。
これはData Diversityの不足ではなく、**Infrastructure Reliability
(検証未了)**が原因。

**EVIDENCE_CONFIDENCE=MEDIUM**: 強み: 77件全てがFACT(推測混入なし)、
Layer/Authority Classの分離が一貫している。弱み: 上記Independence
Analysisの通り、実質2 Source Family(Company Disclosure・Market
Price)にほぼ集約され、E区分(外部比較Evidence)が皆無。件数の多さ
(77件)がそのまま情報の多様性を意味しない、という本Round自身の
Independence Analysisの結論がそのままMEDIUM(HIGHではない)の理由。

**RESEARCH_CONFIDENCE=LOW**: 強み: 定量的なCompany Operating
Performance/Cash Flow/Guidance/Current & Historical Valuationは
Strong〜Adequateに揃っている。弱み: Cross-Sectional Peer Context・
Market Expectations/Consensus・Disclosure Risk/Catalyst Semanticsの
3次元が完全に不在(Missing)であり、「この銘柄が割安か」「市場が
何を織り込んでいるか」「なぜ業績が変化したか」という質問に一切
答えられない構造。これはData Quality/PIT Reliabilityの問題ではなく、
**Missing Comparative Context + Missing Semantic Context**が原因。

### Research Dimension分類(12次元、実測ベース)

1. Company Operating Performance: ADEQUATE(P&L 16件、4開示Event分の
   実績。同一開示の反復ではなく期間展開のため一定の独立性あり)。
2. Balance Sheet / Financial Resilience: ADEQUATE(12件、同上)。
3. Cash Flow: ADEQUATE(12件、同上)。
4. Company Guidance: ADEQUATE(12件、会社予想Labelあり)。
5. Current Valuation: STRONG(Current Actual PER・Current FY Forecast
   PERの両方、v2 Evidence、Provenance完備)。
6. Historical Valuation Context: ADEQUATE(n=30、Provenance完備だが
   約2.4年のみ、DataGap MISSING明示済み)。
7. Market Positioning: WEAK(18件あるが単一Source Familyの高自己相関
   Windowのみ、Volatility等の他Positioning指標は未構築)。
8. Disclosure Risk / Catalyst Semantics: MISSING(Evidence Pool内に
   0件、Local Snapshotにも該当Text Data自体が存在しない)。
9. Cross-Sectional Peer Context: MISSING(Evidence Pool内に0件、
   後述Peer Readiness Diagnosis参照)。
10. Market Expectations / Consensus: MISSING(Evidence Pool内に0件、
    後述Consensus Diagnosis参照)。
11. Source Vintage / PIT Reliability: UNVERIFIED(DataGap明示済み、
    上記参照)。
12. Historical Coverage Depth: WEAK(約2.4年、後述Historical Coverage
    Diagnosis参照——既存Local Dataでは拡張不可であることを実測確認)。

### Peer Readiness Diagnosis

`lib/universe.py`にPIT安全なUniverse解決機構(`ListingRecord.sector`
含む)は既に存在するが、**特定Entityに対する「Peer Universe」を
定義するHelper自体は現状Repository内に存在しない**。さらに実測の
結果、Local Snapshot(`01_data/raw/local_snapshot_input/`)には7203の
ほかに3626(TIS)・6758(Sony Group)・8056(BIPROGY)の価格・財務データが
既に存在するが、`equities_master.json`のS33(業種)コードを実際に
確認したところ、7203のS33=3700(輸送用機器)に対し、3626/8056は
S33=5250(情報・通信)、6758はS33=3650(電気機器)であり、**いずれも
Toyotaと同一業種のPeerではない**(異業種の他銘柄データが偶然
存在するだけで、意味のあるPeer Comparisonには使えない)。真の
同業種Peer(例: 本田技研・日産自動車・デンソー等)のデータはLocal
Snapshotに一切存在しない。

`PEER_READINESS = NOT_READY`。必要なGuard: (1) 同業種Peer Entity
(S33=3700)のPrice/Fundamental Dataを既存`LocalSnapshotAdapter`
経由で新規取得すること(新Fetch、本Roundでは未実施・未実装)、
(2) PIT安全なPeer Universe定義(as_of時点の業種所属、現在の業種
所属を過去へ遡らせない)、(3) 比較基準日の揃え(全PeerのHistorical
PERを同一as_ofで構築)、(4) Metric比較可能性(IFRS/JGAAP差異・
決算期のズレ)、(5) Entity Identity解決(D0036 Ticker Code方針の
遵守)。

### Consensus Diagnosis

`lib/consensus/`(Phase4E-4)は、PIT-safe/Vintage-aware/Provenance
保持の観点でModel・View・Normalize層まで完成しているが、
`lib/consensus/catalog.py`に登録された2候補(quick_consensus_japan・
ifis_japan_consensus)はいずれも`ImplementationStatus.NOT_IMPLEMENTED`
であることを実測確認した。過去のdata-source-researcher調査
(2026-08-19)では、候補Provider(LSEG/Bloomberg/FactSet/QUICK/IFIS
Japan等)へのNetwork Egressがこのセッション環境で一貫してBlockされて
おり(`EGRESS_BLOCKED`)、多くはSearch-snippet由来のUNVERIFIED情報に
留まっている。

`CONSENSUS_DATA_AVAILABILITY = ABSENT`。Conceptual Value(市場の
Forward Expectationとの比較)は高いが、実装Readinessは現状で最も低い
候補の一つ(新規Enterprise Provider契約が前提になる可能性が高く、
個人利用ローカル実行前提のこのLabのCLAUDE.md方針とも緊張関係がある)。

### Disclosure Semantic Extraction Diagnosis

`financial_summary_7203.json`(J-Quants Financial Summary)の実フィールド
一覧を実測したところ、Sales/OP/NP/EPS/TA/Eq/CFO/CFI/CFF等の完全に
数値・構造化されたFieldのみで構成されており、Risk/Catalyst/経営者
コメント等の自由文Field自体が存在しない。`lib/disclosures/providers/
tdnet_normalize.py`(Phase4B-3)はTDnet開示のEvent Metadata(DiscNo/
Code/DocType/時刻等)を扱うが、全文Text本体は対象外であり、かつ
Local Snapshotには対応するTDnet Payload File自体が存在しない
(`01_data/raw/local_snapshot_input/`にTDnet関連Fileは1件も無い)。

`DISCLOSURE_SEMANTIC_READINESS = NOT_READY`。「Parser/Semantic Layerが
無いだけ」ではなく、**Data自体(全文Text)がLocal Snapshotに不在**
という、より根本的な不在(F区分)である。

### Historical Coverage Diagnosis

実測: 現在のHistorical Context(n=30)の元になった`completed_month_end_
sessions`の候補は39件(2021-08-31〜2024-10-31)、うち9件が
unavailable_denominator(FY実績EPSのRevision Historyが存在しない)で
除外されている。実際にRevision Historyを実測したところ、7203のFY実績
EPSの最古Versionのavailable_atは2022-05-11であり(FY2022/3決算)、
それより前の候補月(2021-08〜2022-04)には対応するFY実績EPSが
Local Snapshotに一切存在しない。これはD0087で確認済みの「本Labの
J-Quants Subscriptionが2021-08-28以降のみをCoverする」という制約と
整合しており、**既存Local Dataの範囲内ではHistorical Coverageをこれ
以上拡張できない**(新規Fetch・Subscription拡張が無い限り、Candidate
Dも実装不可)。

より深いHistoryが仮に得られたとしても、改善するのはValuation
Context次元(6)のみであり、Peer(9)・Consensus(10)・Disclosure
Semantics(8)がMISSINGのままである限りResearch Confidence=LOWは
変わらない可能性が高い(下記Counterfactual参照)。

### Source Vintage Diagnosis

上記Independence Analysisの過程で、Local Snapshotにある4銘柄全ての
Financial Summary(各20行)を実測したが、いずれも同一Period Key
(CurFYEn, CurPerType)の重複行(訂正の実例)が1件も存在しなかった
(`ChgByASRev`/`ChgNoASRev`/`RetroRst`も全行でfalse/空欄)。つまり
**現在のLocal Snapshotには、この疑問を検証できる実際の訂正Caseが
1件も含まれていない**——Source Vintage DataGapは、既存Local Dataの
再検査だけでは解決できないことを確認した(新規Fetchまたは公式仕様の
文書的確認のいずれかが必要)。

Source Vintage解決の価値: 主にData Confidenceのみを改善する
(Infrastructure Reliabilityの確認であり、新しい情報を追加しない)。
Evidence Confidence・Research Confidenceへの直接効果は限定的
(Diversityの追加ではないため)。

### Counterfactual Capability Analysis

- Perfect Historical Coverage: Valuation Context次元は改善するが、
  Peer/Consensus/Disclosure Semanticsは依然として不在のまま。
  Research Confidenceは依然LOWの可能性が高い。
- Perfect Peer Comparison: Cross-Sectional次元は解消するが、
  Qualitative Risk/Catalystは依然不在、Consensusも不在のまま。
- Perfect Consensus: Market Expectation次元は解消するが、Peer
  Contextは依然不在、Source Vintageの不確実性も残る。
- Perfect Source Vintage Verification: Data Confidenceの
  Infrastructure的な信頼性は上がるが、新しい情報次元は一切追加
  されない(Research Confidenceへの直接効果は薄い)。
- Perfect Disclosure Semantic Extraction: Qualitative Contextは
  追加されるが、Peer/Consensusは依然不在のまま。

**単一の次善策では、Research Confidenceを単独でLOWから引き上げる
ことはできない**(3つのMISSING次元が並立しているため)。

### Candidate Dominance Table

| Candidate | Current Gap Addressed | Info Novelty | Independence | PIT Readiness | Data Availability | Confidence Axis | Remaining Bottleneck After | Priority Tier |
|---|---|---|---|---|---|---|---|---|
| A. Peer Comparison | Dim 9 (Cross-Sectional) | HIGH | HIGH | READY_WITH_GUARDS | MISSING(既存Provider経由で取得可能) | Research | Consensus・Disclosure Semantics | TIER_1 |
| B. Consensus | Dim 10 (Market Expectations) | HIGH | HIGH | NOT_READY | MISSING_PROVIDER(既存調査でBlocked確認済み) | Research | Peer・Disclosure Semantics | DEFER |
| C. Disclosure Semantic Extraction | Dim 8 (Risk/Catalyst) | HIGH | HIGH | NOT_READY | MISSING_PROVIDER(全文Text自体が不在) | Research/Evidence | Peer・Consensus | TIER_2 |
| D. Historical Coverage Extension | Dim 12 | LOW | LOW(既存2 Familyの再結合) | NOT_READY | 実測によりCONFIRMED_UNAVAILABLE(Subscription境界) | Data(限定的) | Dim 8/9/10全て | DEFER |
| E. Source Vintage Verification | Dim 11 | LOW(新情報無し) | N/A(Infrastructure) | READY_WITH_GUARDS(Spec確認 or 訂正実例待ち) | PARTIAL(既存Dataでは実例なし) | Data | Dim 8/9/10全て | TIER_2 |
| F. Positioning Enhancement | Dim 7 | LOW | LOW(既存Price Familyの再結合) | READY | AVAILABLE_NOW | Evidence(限定的) | ほぼ全て | TIER_3 |
| G. Valuation Enhancement | Dim 5/6 | LOW | LOW(既存Price+EPS Familyの再結合) | READY | AVAILABLE_NOW | Evidence(限定的) | ほぼ全て | TIER_3 |

### Dominant / Secondary / Tertiary Bottleneck

`DOMINANT_RESEARCH_BOTTLENECK = Missing Cross-Sectional Peer Context`
(Dimension 9)。理由: Independence Analysisにより、現在のEvidenceは
実質2 Source Family(Company Disclosure・Market Price)にほぼ集約され、
「割高/割安か」という最も基礎的な問いに答える手段(同業種比較)が
構造として皆無であること、かつ他のMISSING次元(Consensus・Disclosure
Semantics)と異なり、**既存の接続済みProvider(J-Quants)だけで解決
できる**(新規Provider契約が不要)という点で、実現可能性込みで
最も優先度が高いと判断した。

`SECONDARY_BOTTLENECK = Missing Disclosure Risk/Catalyst Semantics`
(Dimension 8)。定量的な変化の「なぜ」を説明する手段が皆無。

`TERTIARY_BOTTLENECK = Missing Market Expectations/Consensus`
(Dimension 10)。概念的価値は高いが、個人利用ローカル実行という
本Labの前提(CLAUDE.md)とEnterprise専用Providerという制約が強く
衝突するため、実現可能性の観点で最も後回しとした。

### BEST_RESEARCH_VALUE / BEST_IMPLEMENTABLE_NEXT_STEP

`BEST_RESEARCH_VALUE = Consensus`(Market Expectationとの比較は、
静的なPeer比較よりも「市場が既に織り込んでいるか」という投資判断に
直結する問いへ最も直接的に答えうる、という概念的価値の高さによる)。

`BEST_IMPLEMENTABLE_NEXT_STEP = Peer Comparison`(既存の接続済み
Provider・既存のEntity非依存Production Pipeline[Historical Context
Builder等は既にentity_code Parametrizedである]をそのまま流用でき、
新規Provider契約・新規Adapter実装が不要なため)。

両者は一致しない——BEST_RESEARCH_VALUEとBEST_IMPLEMENTABLE_NEXT_STEP
の乖離を明示する。

### RECOMMENDED_NEXT_CAPABILITY / RUNNER_UP

`RECOMMENDED_NEXT_CAPABILITY = Peer Comparison`。DOMINANT_BOTTLENECK
(Dim 9)を直接解消し、既存Provider・既存Pipelineの範囲内で実現可能
(新規Provider契約不要)という点でCandidate中最も現実的にRepository
Capabilityと整合する。**本Roundでは実装しない**(Measurement Only)。

`RUNNER_UP_CAPABILITY = Disclosure Semantic Extraction`。Novelty/
Independenceは同等にHIGHだが、Local Snapshotに全文Text Data自体が
一切存在せず(NOT_READY、新規Provider/新規Fetchが前提)、Peer
Comparisonより実装依存関係が大きいため次点とした。

### Opportunity / Reliability / Action分離の遵守

本Round全体を通じて、BUY/SELL/HOLD/Target Price/Position Sizeへの
言及は一切行っていない。Relationの自動格上げも行っていない
(Packet実測はNEUTRAL/unknowns 77件のまま)。既存ResearchArtifact
Conclusion(INCONCLUSIVE)は変更していない。新規ResearchArtifactは
Persistしていない(Baseline再構築はStage 3.15既存Harnessの
Temp Output内のみで完結、Repositoryへの新規Persistなし)。

### Repository変更・Stage 3.15 Freeze遵守

Production Code変更なし(`lib/evidence/*`・`lib/valuation/*`・
`lib/registry/*`・Historical Context Model/Builder・PIT Logic・
Calendar Logic・Evidence ID・Artifact Schema・Provenance Semantics
いずれも無変更)。Concrete Reproducible Defectは発見していない
(Stage 3.15 Freeze解除は不要)。H0001 Locked Testは実行していない。
D0089/D0090/D0091/D0092/D0093はRewriteしていない。

### Persistence / Commit対象

このDECISIONS.md追記のみをCommit対象とする。他のTracked Fileの
変更は無い。

## D0095 — Stage 3.17: PIT-Safe Peer Comparison Foundation

D0094で特定したDominant Research Bottleneck(Missing Cross-Sectional
Peer Context)を解消するためのPeer Comparison **Architecture/Production
Foundation**を構築した。恣意的なPeer選定・投資判断・Consensus・
Disclosure Semanticsへは進んでいない。Stage 3.15はFrozenのまま変更して
いない(Concrete Reproducible Defectは発見していない)。H0001は実行して
いない。

### PEER_COMPARISON Capability Rationale

`lib.sources.catalog.DataCapability.PEER_COMPARISON`を新設した。単一
企業の`VALUATION`(Price + Fundamental Denominatorという2入力はあるが、
あくまで単一EntityについてのDerived Fact)と、複数企業を横断する
Cross-Sectional Peer Comparisonは、研究上異なる情報次元を表すため、
別分類とした。**Entity Identity自体はこのCapability Enumでは表現しない**
——`lib.peer.model`のTyped Field(`PeerAggregateContext.target_entity_
code`/`included_peer_entity_codes`等)が保持する。既定の`DEFAULT_
ALLOWED_CAPABILITIES`(`lib/evidence/research_artifact.py`、Stage 3.15
Frozen)には含めていない——呼び出し側が既存Escape Hatch(`build_research_
artifact()`の`allowed_capabilities`引数)を明示的に拡張して渡す設計とし、
Stage 3.15 Production Fileそのものは無変更のまま統合できることを実測
確認した。

### Typed Peer Universe / Candidate vs Accepted Peer

`lib.peer.model.PeerUniverseSnapshot`(target_entity_code・as_of・
classification_system・classification_code・candidate_peer_entity_
codes相当・selection_method・selection_version・resolution・pit_note
を保持)。**Candidate(`PeerCandidate`、First Eligibility Layer=公式
Classification一致のみ)とAccepted Peer(`AcceptedPeer`、全Comparability
Guard通過後)を型として明確に分離**し、崩落させない。Guardに落ちた
Candidateは`ExcludedPeerCandidate`として理由付きで可視のまま残す
(Silent Drop禁止)。

### PIT Membership Semantics(最重要)

`lib.peer.universe.resolve_peer_candidate_universe()`は、実際に
Local Snapshot(`equities_master.json`)を実測して確認済みのField名
(`Code`/`S33`/`CoNameEn`/`Date`)を既定値として使う(既存`lib.data_
sources.convert.equities_master_payload_to_listing_records()`の
`Sector33Code`/`CompanyName`という未検証Field名Assumptionとは異なる
——ただし当該既存関数自体はStage 3.15 Scope外につき変更していない)。

Classification Snapshot自身の基準日(`Date`)とResearch as_ofが一致
しない場合、`lib.universe.UniverseResolution.RESOLVED`にはしない
(`RESOLVED`は完全一致時のみ)。基準日がas_ofの前後いずれであっても
`PARTIAL`とし、理由を`pit_note`へ明示する——**今日の分類を過去へ無条件
に遡らせない**(要件通り)。空データ・Target未検出・Classification
Code不明の場合は`DATA_UNAVAILABLE`。Entity Identity Ambiguous(複数
Provider Codeが同一Internal Codeへ正規化される等)な行はCandidateから
除外し、件数を`pit_note`へ明記する。

### Comparability Guards

`lib.peer.model.PeerExclusionReason`(9種): `SELF_PEER`・
`SECTOR_MISMATCH`・`CLASSIFICATION_UNAVAILABLE_PIT_SAFE`・
`FISCAL_PERIOD_INCOMPARABLE`・`ACCOUNTING_STANDARD_MISMATCH`・
`METRIC_UNAVAILABLE`・`STALE_FINANCIAL_DATA`・`PRICE_UNAVAILABLE_
AT_AS_OF`・`ENTITY_IDENTITY_AMBIGUOUS`。

Entity単位Guard(`lib.peer.comparability.evaluate_peer_entity_
eligibility()`): Self-Peerは構造的に混入不可(3層で二重三重に
Guard: `PeerUniverseSnapshot.__post_init__`・本関数・
`PeerComparisonRecord.__post_init__`)。**同一Sector Codeでも
`universe_resolution != RESOLVED`ならAcceptedにしない**(fail closed、
PIT未確認のClassificationでは経済的比較可能性を主張しない)。

Metric単位Guard(`lib.peer.comparability.evaluate_peer_metric_
comparability()`): Metric欠損(`METRIC_UNAVAILABLE`)、Fiscal Period End
の月不一致(`FISCAL_PERIOD_INCOMPARABLE`)、Accounting Standard確定
不一致のみ(`ACCOUNTING_STANDARD_MISMATCH`、片側Unknownは推測して
Mismatch扱いしない)、`STALE_FISCAL_CYCLE_THRESHOLD=1`超過の遅れ
(`STALE_FINANCIAL_DATA`、Operational Guardであり統計的主張ではない)。

### Compact v1 Metric Contract

`lib.peer.model.PeerMetricType`はv1では2種類のみ実装(`LATEST_
REPORTED_FY_PER`・`CURRENT_FY_COMPANY_FORECAST_PER`)。Sales/Operating
Profit/Net Income/EPS YoY(要件が許可する候補6種のうち残り4種)は、
Builder自体は既存(`lib.fundamentals.same_period_yoy_builder`)だが、
本Comparison Layerへの結線・Fixtureはこのラウンドでは行っていない
(架空のReadinessを主張しない、将来拡張の余地としてEnumには追加して
いない)。新しいValuation計算Logicは一切作らず、既存Production Builder
(`build_latest_reported_fy_per()`/`build_current_fy_company_forecast_
per()`)の出力をAdapterで変換するのみ。

### Same-As-Of Rule / Missing Semantics

`PeerMetricObservation.__post_init__`が、`AVAILABLE`の場合は
`value_available_at <= as_of`を強制Fail Closed(未来公表Metricは
Reject)。Missing系(`MISSING`/`UNAVAILABLE`/`UNVERIFIED`)は`value`
必ずNone(0への暗黙変換禁止)。`PeerComparisonRecord`/`build_peer_
aggregate_context()`双方でTarget/PeerのComparison as_of一致を再検証
する(Defense-in-depth)。

### Aggregate Statistical Contract

`MINIMUM_PEER_SAMPLE_COUNT = 3`(Operational Minimum、Historical
Context の`MINIMUM_MONTHLY_OBSERVATIONS`とは独立管理)。Comparable
Peer数がこれ未満なら`build_peer_aggregate_context()`は`None`を返す
(Fail Closed、`SUPPORTED`格上げ等は無い)。min/median/max/Percentileは
`lib.valuation.model`のHistorical Valuation Contextと**同一の統計定義**
(Empirical CDF Percentile・Ordered Midpoint Median、定数を再利用)を
そのまま踏襲し、独自定義を作っていない。

### Evidence Integration(D0094の教訓を維持)

D0094が示した「77 Evidence ≠ 77 independent confirmations」という
教訓を踏まえ、Peer比較結果を1件ずつEvidence化せず、常に**1件の集約
Peer Context Evidence**として表現する(`lib.peer.evidence.peer_
valuation_context_to_evidence()`)。`DataCapability.PEER_COMPARISON`・
`DataLayer.DERIVED`・`EvidenceType.FACT`。Content は実測値のみ
(target_value・peer_count・included/excluded peers・min/median/max・
target_percentile)で構成し、"cheap"/"expensive"/"undervalued"/
"overvalued"/"attractive"/BUY/SELL/rerating等のInterpretive語は一切
含まない(Test`test_evidence_content_has_no_interpretive_words`で
機械的に確認)。**Default Relation = NEUTRAL**(低PER→SUPPORTS等の
自動Mapping禁止、Good Company != Good Stock)。

### Context Evidence Identity(Collision-Safe)

`lib.peer.evidence.peer_valuation_context_evidence_id()`は
target_entity_code・metric・comparison as_of・selection_version・
実際にIncludeされたPeer SetのSHA-256 Fingerprint(先頭16桁、`",".join
(sorted(codes))`の計算式を明示、Peer名の雑なConcatは避ける)からID
を導出する。同一target/as_ofでもPeer Setが1件でも異なれば別Identity
になることをTest(`test_evidence_id_changes_when_peer_set_changes`)
で確認済み。

### Provenance DAG

`lib.peer.provenance.register_peer_context_provenance_bundle()`が
Context → Target Observation Evidence + 全Included Peer Observation
Evidenceを配線する(全Parent実在検証を書き込み前に完了、Fake Parent
禁止)。**Excluded Peerは構造的にSupporting Parentになり得ない**
(`PeerAggregateContext.included_peer_observation_evidence_ids`に
含まれないため、Test`test_excluded_peer_not_a_provenance_parent`で
確認)。第2階層(Observation Evidence → Price/EPS Raw Lineage)は、
`LATEST_REPORTED_FY_PER`のみ既存`lib.valuation.provenance.register_
latest_reported_fy_per_upstream_provenance()`をそのまま再利用して
配線する——`CURRENT_FY_COMPANY_FORECAST_PER`向けの同等Upstream
Helperは現状Repositoryに存在せず、新設はScope外のため、その場合は
第1階層のみ配線し架空のProvenanceを主張しない(明示的な既知の限界)。

Fresh-Process Reload(別`EvidenceRegistry`/`ProvenanceStore`インスタンス
を同一File Pathへ向けて再生成)後もContext Evidence解決・Target/Peer
Observation解決・Context→Observation Provenance解決・Observation→
Price/EPS Provenance解決の全てが機能することを実測確認済み
(`test_provenance_bundle_and_fresh_process_reload`)。

### ResearchArtifact Integration

`build_research_artifact()`へPeer Context Evidenceを含めるには、
`allowed_capabilities`引数を呼び出し側で明示的に`DEFAULT_ALLOWED_
CAPABILITIES | {DataCapability.PEER_COMPARISON}`へ拡張する必要がある
ことをTestで確認(Stage 3.15既存Guardは無変更のまま機能する)。Peer
Evidence追加のみでは、明示的に渡したData/Evidence/Research Confidence
・Conclusionを一切自動変更しないことを固定Test
(`test_peer_context_evidence_included_confidence_unchanged`)で確認
済み。

### Real 7203 Peer Data Acquisition Diagnosis

既存J-Quants取得経路を実装Code直接確認した:

- `lib.data_sources.jquants.JQuantsAdapter.fetch_equity_bars()`/
  `.fetch_financial_statements()`はいずれも`codes: Sequence[str]`を
  受け取る汎用Interfaceであり、`lib.data_sources.local_snapshot.
  LocalSnapshotAdapter`と完全に同じShape。
- `scripts/fetch_jquants_local_snapshot.py`の`--codes`引数は
  `nargs="+"`(任意銘柄リスト、既定は現在の4銘柄だが構造上固定されて
  いない)。

→ **新規Provider・新規Endpoint Architecture・新規Fetch抽象化は不要**
(既存経路がArbitrary Entity Codeを既に汎用的にサポートしている)。

一方、`lib/data_sources/jquants.py`自身のModule Docstringと
DECISIONS.md全体(D0012以降、20件以上の`EGRESS_BLOCKED`記録)が明示
する通り、**このClaude Codeセッション自体はNetwork Policyにより外部
API(J-Quants含む)へ一切疎通できない環境である**ことを確認した。した
がって仮に「実行してよい」という許可があったとしても、このSession自身
がLive Fetchを直接実行することは構造的にできない(過去のRoundで実際に
取得されたSnapshotは、いずれもこのSession外——利用者自身の環境——で
実行された結果を読み込んだものと考えられる)。

`PEER_DATA_ACQUISITION_STATUS = PEER_DATA_FETCH_APPROVAL_REQUIRED`
とし、Live Fetchは実行していない(Raw Overwriteなし、新規Provider
実装なし)。

### Real 7203 Peer Universe(Diagnosis、実装外)

D0094が既に実測確認した通り、Local Snapshotに存在する7203以外の3銘柄
(3626=TIS/5250・6758=Sony/3650・8056=BIPROGY/5250)はいずれも7203の
S33=3700(輸送用機器)と異なるSectorであり、**Toyotaの有効なSame-Sector
Peerは現在のLocal Snapshotに1件も存在しない**。したがってCandidate
Universe自体を構築するデータが無く、`resolve_peer_candidate_universe()`
の実行結果は`DATA_UNAVAILABLE`(Peer Data不在)に留まる。既存3銘柄を
Toyota Peerとして代用していない(要件通り、Eligibilityを弱めていない)。

### Real 7203 Peer Context Status

`REAL_7203_PEER_CONTEXT_STATUS = BLOCKED_BY_PEER_DATA`(Peer Data
Acquisition Approval待ち、上記参照)。`PEER_FOUNDATION_STATUS =
COMPLETE`とは明確に分離して記録する——Fixture Testのみで実Toyota Peer
Context完成を主張しない。

### Deterministic Tests

7 Test File・67 Testで以下を機械的に固定: Candidate≠Accepted、Self-Peer
Reject、Sector Mismatch Exclude、Classification PIT Fail Closed、
Metric Missing != Zero、Future-Published Metric Reject、Fiscal/
Accounting Guard、Stale Data Guard、Deterministic Ordering、
Minimum Sample=3 Boundary(2 peers→None、3 peers→Aggregate)、
Aggregate統計値の厳密一致、Evidence ID決定性・Peer Set変化での
Identity変化、Interpretive語不在、Provenance全階層+Fresh Reload、
ResearchArtifact統合+Confidence不変。Real 7203 Runtimeには依存しない
(全てSynthetic Fixture)。

### Quality Gates

- `ruff check`(`lib/peer/*`・`lib/sources/catalog.py`・
  `13_tests/test_peer_*.py`): All Pass。
- `ruff format --check`: All Pass。
- `mypy`(`lib/peer/*`・`lib/sources/catalog.py`、Project既定
  `python_version=3.11`): Success, no issues(8 files)。
- `mypy`(`13_tests/test_peer_*.py`、Project既定`python_version=3.11`):
  `import pytest`単体でも再現する既知の環境問題
  (`numpy/__init__.pyi:737: Type statement is only supported in
  Python 3.12 and greater`、pytestのStub Chainが`numpy`を引き込む
  ことに起因、D0095とは無関係)によりBlockされる。Diagnostic目的の
  み`--python-version 3.12`でNumPy Stub問題を迂回した結果、7 File
  全てSuccess(no issues)を確認済み(D0095固有のType Errorが隠れて
  いないことを実測で確認)。Project既定Configは変更していない
  (Numpy/mypy Environment自体はD0095のScope外、修正していない)。
- Full `pytest Japanese_Equity_Lab/13_tests/`: **1363 passed, 1 failed,
  0 skipped**。唯一の失敗は`test_protected_path_hook.py::test_hook_
  warns_on_protected_screening_tool_paths`——D0074以来の既知Windows/
  Japanese Username Hook環境問題であり、今回のScope・変更と無関係
  (Pre-existing、Regressionではない)。

### Repository変更・Stage 3.15 Freeze遵守

`lib/evidence/*`・`lib/valuation/*`・`lib/registry/*`・Historical
Context Model/Builder・PIT Logic・Calendar Logic・Evidence ID・
Artifact Schema・Provenance Semantics・Stage 3.15 Acceptance Harnessは
いずれも無変更(Concrete Reproducible Defect未発見のためFreeze解除
不要)。H0001 Locked Testは実行していない。Consensus・Disclosure
Semantic Extraction・Expected Return・Decision Engine・Portfolio
Engineへは着手していない。BUY/SELL/HOLD/Target Price/Position Size
への言及は一切ない。

### Persistence / Commit対象

`lib/sources/catalog.py`・`lib/peer/`(新規6ファイル)・
`13_tests/test_peer_*.py`(新規7ファイル)・このDECISIONS.md追記を
Commit対象とする。`02_company_research/7203_Toyota_Motor/`はいずれも
Commit対象外(既存の無関係なUntracked Directory)。

## D0096 — Stage 3.17.1: Peer Foundation PIT/Eligibility/Provenance Audit Closure

D0095 Peer Comparison FoundationについてのCodex Independent Adversarial
Review、**FINAL_VERDICT = NEEDS_FIX**を受け、指摘された6件のFindingsの
みをTargeted Corrective Implementationとして閉じた。新機能追加は行って
いない(Architectureを広げず、D0095が意図した契約をProduction上でも
実際に強制できる状態へ閉じることのみが目的)。Stage 3.15は無変更。
H0001は実行していない。

### Finding 1(BLOCKING)— AcceptedPeer Eligibility Bypass

**欠陥**: `build_peer_comparison_record()`が生の`peer_entity_code: str`
を直接受け付けており、`PeerCandidate` → `evaluate_peer_entity_
eligibility()` → `AcceptedPeer` → Comparisonという契約をProduction API
自体が構造的に強制していなかった。

**修正**: `build_peer_comparison_record()`のSignatureを
`peer_entity_code: str` → `accepted_peer: AcceptedPeer`(必須)へ変更し、
以下をfail closedで検証する: `accepted_peer.entity_code ==
peer_observation.entity_code`・`accepted_peer.as_of == comparison_
as_of`・`target_observation.entity_code == target_entity_code`・
`target_observation.as_of == comparison_as_of`・`peer_observation.as_of
== comparison_as_of`。Test Fixture内で`AcceptedPeer`を直接構築すること
自体は許容するが(要件通り)、通常のProduction Comparison PathはAccepted
Peerなしには一切進めない(Regression A-D、`13_tests/test_peer_builder.
py`)。

### Finding 2(BLOCKING)— Incomplete Classification Snapshot → RESOLVED

**欠陥**: `resolve_peer_candidate_universe()`が、Date欠損行を`snapshot_
dates`集合から静かに除外していたため、Target行のみDate=as_ofでPeer
候補行がDate=Noneの場合でも`RESOLVED`と誤判定できた(Codex Reproduction
`mixed_date_resolution RESOLVED ['7267']`)。また、Entity Identity
Ambiguous行をDropした後もResolutionへ反映されなかった。

**修正**: 正規化に成功した行ごとにDate有無を`missing_date_entity_codes`
として追跡し、Ambiguous行も`ambiguous_entity_codes`として追跡する。
いずれかが非空であれば、Date一致でも`resolution`を`RESOLVED`にせず
`PARTIAL`へDowngradeする。加えて`PeerUniverseSnapshot.__post_init__`
自身にも「`incomplete_entity_codes`/`ambiguous_entity_codes`が非空
なのに`resolution=RESOLVED`」を拒否するDataclass-Level Invariantを
追加し、Builder関数のBugだけに依存しないDefense-in-depthとした
(Regression E、F、`13_tests/test_peer_universe.py`)。

### Structured Universe Incompleteness Tracking(要件v1 §5)

`PeerUniverseSnapshot`へ`incomplete_entity_codes: tuple[str, ...]`・
`ambiguous_entity_codes: tuple[str, ...]`(いずれも昇順・重複無し)を
追加した。RESOLVEDでない理由を、Human-readableな`pit_note`だけでなく
Repositoryから機械的に追跡可能にする(大規模Schema Redesignはせず、
最小限のTyped Field追加のみ)。

### Finding 3(HIGH)— Missing Comparability Metadata Fail-Open

**欠陥**: 両ObservationがAVAILABLEでも`fiscal_period_end`/
`accounting_standard`が片側(または両側)欠損の場合、`evaluate_peer_
metric_comparability()`のIf分岐が素通りし、Comparability Reasonsが
空になり得た(Fail-Open)。

**修正**: `PeerExclusionReason`へ`FISCAL_PERIOD_METADATA_UNAVAILABLE`・
`ACCOUNTING_STANDARD_UNVERIFIED`を新設した(既存`FISCAL_PERIOD_
INCOMPARABLE`/`ACCOUNTING_STANDARD_MISMATCH`とは意味を混ぜない、
Missing != Mismatch)。Metadataが片側でも欠損していれば、必ずいずれかの
Reasonが付与され、Comparableとみなされない(Aggregate Sampleへ入らない、
Regression G、H、`13_tests/test_peer_comparability.py`)。Fiscal Month
完全一致Policy自体は変更していない(Codex Nonblocking Note通り、v1
明示Policyのまま)。

### Finding 4(HIGH)— Full Timestamp Evidence Identity

**欠陥**: `peer_valuation_context_evidence_id()`が`record.as_of.date()`
(日付のみ)をIdentityへ使っており、同日異時刻のContextが衝突しえた。

**修正**: `_canonical_as_of_token()`を新設し、`as_of.astimezone(UTC)`で
Timezone-Aware Full Timestampへ正規化してからIdentityへ組み込む
(`%Y%m%dT%H%M%S.%fZ`、コロン等ID中で扱いにくい文字を避ける)。同一
Instantを指す異なるTimezone Offset表記のas_ofは同一Identityになり
(Canonical化)、異なるIntraday Instantは異なるIdentityになる
(Regression I、J、`13_tests/test_peer_evidence_provenance.py`)。

**Evidence ID Immutability注記**: D0095 CommitのPeer Context Evidence
はFixtureのみで、Real 7203 Persisted Production Artifactは未完成の
ため、既存Persisted Evidence IDへの影響は無い。ただしEvidence ID
Semantic自体の変更であることをここに明示する。過去のD0095 Commitは
Rewriteしていない。Stage 3.15既存Evidence ID(Historical Context等)
には一切触れていない。

### Finding 5(HIGH)— Observation Parent Semantic Identity

**欠陥**: `PeerMetricObservation`の`source_evidence_id`が指すParent
Evidenceについて、`related_codes`(Entity)・`FACT`/`DERIVED`/
`VALUATION`程度しか確認しておらず、`LATEST_REPORTED_FY_PER`
Observationへ`CURRENT_FY_COMPANY_FORECAST_PER`Evidence等、意味的に
誤ったParentを結び得た。

**修正**: `lib.peer.evidence.verify_observation_parent_identity()`を
新設し、Entity・Metric Family・FACT/DERIVED/VALUATION・PITを1箇所で
検証する(`lib.peer.builder`のAdapter・`lib.peer.provenance.register_
peer_context_provenance_bundle()`・`lib.peer.evidence.verify_peer_
context_provenance()`の3箇所が同じLogicをCopy-Pasteしないよう集約、
要件v1 §11)。Metric Family判定は既存Canonical Helper/定数を再利用する
(`LATEST_REPORTED_FY_PER`は`is_latest_reported_fy_per_v2_evidence()`、
`CURRENT_FY_COMPANY_FORECAST_PER`は`SOURCE_ID_CURRENT_FY_COMPANY_
FORECAST_PER`定数、いずれも既存`lib.valuation.evidence`/`lib.
valuation.model`のExport、新設なし)。Adapter(`latest_reported_fy_per_
record_to_peer_observation()`)はさらに`latest_reported_fy_per_
evidence_id_v2()`によるCanonical ID完全一致・`value_date`一致も検証
する(Regression K、`13_tests/test_peer_builder.py`)。

### Finding 6(MEDIUM)— Validate Before Write

**欠陥**: `register_peer_context_provenance_bundle()`が、Context →
Observation第1階層Linkを書き込んだ「後」に`latest_reported_fy_per_
records_by_entity`(Optional Upstream Mapping)の整合性(余分なEntity・
`record.entity_code`とMapping Keyの不一致)を検証しており、後段
Validation失敗時にPartial Provenance Bundleが残り得た。

**修正**: 予見可能な全Validation(Context Evidence Identity・Registry
実在・target/included peer Parent実在・Duplicate Parent・Parent
Semantic Identity(Finding 5)・Optional Upstream Mapping Entity集合・
Mapping Keyと`record.entity_code`の一致)を、最初の`provenance_store.
add_link()`より前の単一Phaseへ集約した。ProvenanceStore自体への
Transaction機構は新設せず(Scope外)、既存Upstream Helper内部の予期
不能I/O Failureまでの完全Rollbackも導入しない——このHelper自身が
事前に判定可能な事項のみを前倒しした(Regression L、M、`13_tests/
test_peer_evidence_provenance.py`)。

### Upstream Provenance Scope(維持)

D0095の正直な制限をそのまま維持する: `LATEST_REPORTED_FY_PER`は
既存`register_latest_reported_fy_per_upstream_provenance()`を再利用
して2nd-tier Upstream Wiring可能。`CURRENT_FY_COMPANY_FORECAST_PER`
向けの同等Helperは現状Repositoryに存在せず、D0096でも新設していない
(架空のFull Upstream Provenanceは主張しない)。

### Fresh Reload Strengthening

D0096でLATEST_REPORTED_FY_PER Provenanceを直接触ったため、既存Target
中心のFresh Reload Testに加え、**Included全Peerについても2nd-tier
Upstream Links(price_bar・fundamental_source_version)がFresh Reload後
に解決できること**を新規Regression化した(Regression N、`13_tests/
test_peer_evidence_provenance.py::test_regression_n_all_included_
peer_upstream_lineage_reloadable`)。Forecast PERには2nd-tierを要求
していない。

### Adversarial Reproduction結果

Codex Reproductionと同等のケースを全て再現・修正確認した:

| Reproduction | 修正前 | 修正後 |
|---|---|---|
| `mixed_date_resolution` | RESOLVED(誤り) | PARTIAL(fail closed) |
| `eligibility_bypass_difference` | 生peer_entity_codeでComparison可能 | TypeError(AcceptedPeer必須) |
| `missing_metadata_reasons` | Reasons=()(Fail-Open) | FISCAL_PERIOD_METADATA_UNAVAILABLE/ACCOUNTING_STANDARD_UNVERIFIED |
| `intraday_ids_equal` | 同日なら同一ID | 時刻まで含め区別 |
| `wrong_metric_parent` | 受理される | ValueError(fail closed) |
| `partial_write_on_invalid_optional_upstream` | 第1階層Write後に失敗 | 全Write前に失敗、Link 0件 |

### D0095 Documentation Clarification(非破壊的訂正、履歴書き換えなし)

Codex Nonblocking Noteの通り、D0095 DECISIONS記述には「Real 7203
Candidate 0件時のResolver結果=DATA_UNAVAILABLE」という記述があったが、
これはTarget自身のClassification Code自体が解決できない場合の挙動
であり、**Target Classificationが解決できているがCandidateが0件(該当
Peerが存在しない)というケースとは区別する**必要がある——後者は
Production Semantics上、`RESOLVED`(Complete)または`PARTIAL`
(Snapshot Completeness未証明)になりうり、`DATA_UNAVAILABLE`固定では
ない。D0096実装後の実際のProduction Semantics: Target Classification
自体が解決不能→`DATA_UNAVAILABLE`、Target解決済みだがCandidate=0件→
`RESOLVED`(Snapshot Completeness証明済みの場合)または`PARTIAL`
(未証明の場合)。D0095自体は書き換えていない(Append-onlyのままこの
訂正を記録する)。

### Real 7203 Status(維持、変更なし)

`REAL_7203_PEER_CONTEXT_STATUS = BLOCKED_BY_PEER_DATA`。
`PEER_DATA_ACQUISITION_STATUS = PEER_DATA_FETCH_APPROVAL_REQUIRED`。
本Roundでも実Network Fetchは一切実行していない。D0094が確認した
「Local Snapshotに7203のValid Same-Sector Peerが0件」という事実、
D0095が確認した「このSession自体はNetwork Egressが構造的にBlocked
されている」という事実は、いずれも変わっていない。

### ResearchArtifact / Confidence(維持、変更なし)

`DATA_CONFIDENCE=LOW`・`EVIDENCE_CONFIDENCE=MEDIUM`・`RESEARCH_
CONFIDENCE=LOW`・`CONCLUSION=INCONCLUSIVE`。D0096はCorrectness
Hardeningであり、新しいReal Cross-Sectional Evidenceを追加していない
ため、Confidenceを変更する理由も無い。

### Evidence Semantics(維持、変更なし)

`EvidenceType.FACT`・`DataLayer.DERIVED`・`DataCapability.PEER_
COMPARISON`・Default Relation=`NEUTRAL`。"cheap"/"expensive"/
"undervalued"/"overvalued"/"attractive"/BUY/SELL/HOLD/rerating等の
Interpretive語は一切含めていない(既存Test`test_evidence_content_
has_no_interpretive_words`が引き続きPASS)。

### Quality Gates

- `ruff check`(`lib/peer/*`・`13_tests/test_peer_*.py`): All Pass。
- `ruff format --check`: All Pass。
- `mypy`(`lib/peer/*`・`lib/sources/catalog.py`、Project既定
  `python_version=3.11`): Success, no issues(8 files)。
- `mypy`(`13_tests/test_peer_*.py`): D0095と同じ既知環境問題
  (`numpy/__init__.pyi`、`import pytest`単体で再現、D0096とは無関係)
  によりProject既定Configではblockされる。Diagnostic目的のみ
  `--python-version 3.12`で迂回した結果、7 File全てSuccess(no
  issues)を確認済み(D0096固有のType Errorが隠れていないことを実測で
  確認、途中1件のUnused type: ignoreを発見・削除した)。
- Targeted Peer Tests(`13_tests/test_peer_*.py`): **83 passed**
  (D0095の67件 + D0096新規Regression 16件)。
- Full `pytest Japanese_Equity_Lab/13_tests/`: **1379 passed, 1
  failed, 0 skipped**。唯一の失敗は`test_protected_path_hook.py::
  test_hook_warns_on_protected_screening_tool_paths`——D0074以来の
  既知Windows/Japanese Username Hook環境問題であり、今回のScope・
  変更と無関係(Pre-existing、Regressionではない)。

### Repository変更・Stage 3.15 Freeze遵守

`lib/evidence/*`・`lib/valuation/*`・`lib/registry/*`・Stage 3.15
Acceptance Harness・PIT Logic・Calendar Logicはいずれも無変更。
`lib/sources/catalog.py`も本Roundでは変更不要だった(既存`DataCapability.
PEER_COMPARISON`のみで6 Findings全てを閉じられた)。H0001 Locked Test
は実行していない。Consensus・Disclosure Semantic Extraction・
Expected Return・Decision Engine・Portfolio Engine・Real Peer Network
Fetchへは着手していない。D0089-D0095はRewriteしていない。

### Persistence / Commit対象

`lib/peer/*`(既存6ファイルへの修正のみ、新規ファイル無し)・
`13_tests/test_peer_*.py`(既存5ファイルへの修正のみ)・このDECISIONS.md
追記をCommit対象とする。`lib/sources/catalog.py`は本Roundでは変更して
いない(Commit対象外)。`02_company_research/7203_Toyota_Motor/`は
いずれもCommit対象外(既存の無関係なUntracked Directory)。

## D0097 — Stage 3.17.2: Peer Provenance Canonical Identity Final Closure

D0096 Codex Re-Audit、**FINAL_VERDICT = NEEDS_TINY_FIX**を受け、残存
していたFinding 5(HIGH)・Finding 6(MEDIUM)の2経路のみをMinimal
Corrective Fixとして閉じた。新機能追加・Architecture変更は行っていない。
Finding 1〜4(D0096でCLOSED済み)は再設計・修正していない。Stage 3.15は
無変更。H0001は実行していない。Real Peer Network Fetchも実行していない。

### Finding 5(HIGH残存)— Forecast Record Identity

**欠陥**: D0096時点の`current_fy_company_forecast_per_record_to_peer_
observation()`は`related_codes`一致・`value_date`一致・`verify_
observation_parent_identity()`(Entity・Metric Family・FACT/DERIVED/
VALUATION・PIT)のみを検証しており、**同一Entity・同一Price Date・同一
Metric Family**だが**異なる`source_version_id`(=異なるDisclosure、
異なるFEPS)**を持つ別RecordのEvidenceが誤って受理され得た(D0096 Codex
Re-Audit Reproduction `forecast_wrong_record_accepted`)。

**修正**: 独自のEvidence Identity Algorithmを新設せず、`evidence`自身が
申告する`source_authority_class`/`originating_source`/`delivery_
provider`(originating_source/delivery_providerがNoneの場合はfail
closed)を使って、既存Production Builder`current_fy_company_forecast_
per_to_evidence()`(Stage 3.15、D0084、Frozen)を`record`から**実際に
呼び出し**、その結果(Canonical Expected Evidence)と`evidence`の
`evidence_id`・`source.source_id`・`source.available_at`を比較する。
`source.source_id`には`record.source_version_id`が含まれる(既存
Production Builderの既存Format、ここでは再現していない)ため、
`source_version_id`が異なるRecordのEvidenceは`source.source_id`不一致
により必ずfail closedする(`evidence_id`自体は`entity_code`+`price_
date`のみで`source_version_id`を含まないため、単独では区別できない
——`source.source_id`のCheckが本質的にFinding 5を閉じる)。

### Finding 6(MEDIUM残存)— Upstream Prewrite Canonical Validation

**欠陥**: D0096時点の`register_peer_context_provenance_bundle()`
Phase 1は、`latest_reported_fy_per_records_by_entity`について
「Mapping Keyが有効なIncluded Entityか」「`record.entity_code`が
Mapping Keyと一致するか」のみを検証しており、「その`record`が実際に
**登録済みのObservation Evidenceと同一Source Version(Disclosure)を
指しているか**」までは検証していなかった。そのため、同一EntityでもFor
`source_version_id`が異なるRecord(=別Disclosure)が渡された場合、
既存Upstream Helper(`register_latest_reported_fy_per_upstream_
provenance()`)内部のCheckがPhase 2(=Context→Observation第1階層Write
の**後**)で走るまで検出できず、Partial Provenance Bundleが残り得た
(D0096 Codex Re-Audit Reproduction `upstream_mismatch_raised`、
`links_after_upstream_mismatch = 4`)。

**修正**: 既存Canonical ID Helper(`latest_reported_fy_per_evidence_
id_v2()`)と`latest_reported_fy_per_available_at()`(いずれもStage
3.15、D0090/D0089、Frozen、そのまま再利用)を使い、Phase 1(Write前)で
各Optional Upstream Recordについて: (1)`record`から導出される期待
Evidence IDが、登録済みObservation Evidence IDと完全一致すること、
(2)`record`から導出される期待`available_at`が、登録済みObservation
Evidenceの`available_at`と一致すること、をMapping Key/Entity一致
Checkに続けて検証する。いずれかが不一致ならばContext→Observation第1
階層Linkを1件も書き込む前に`ValueError`でfail closedする。新しい
Identity Algorithmは作らず、既存Helperをそのまま呼び出しているのみ。

### No Partial Write(実測確認)

Regression Test(`test_regression_d0097_upstream_source_version_
mismatch_raises_before_any_write`)で、意図的にSource Version不一致の
Recordを渡した際、`provenance_store.parents_of(...)`がCall前後とも
0件(空)のままであることを実測確認した——Context→Observation第1階層
Linkが部分的にも一切書き込まれていない。

### Validation / Write Phase構造(維持)

D0096で導入したPhase 1(全予見可能Validation)/ Phase 2(Write)という
明示的な構造をそのまま維持し、ProvenanceStore自体へのTransaction/
Rollback機構は新設していない(Scope外のまま)。今回追加したのは
「予見可能だがD0096時点では未実施だったCheckをPhase 1へ追加する」
ことのみ。

### Adversarial Reproduction結果

| Reproduction | 修正前 | 修正後 |
|---|---|---|
| `forecast_wrong_record_accepted` | True(誤受理) | ValueError(fail closed) |
| `upstream_mismatch_raised` + `links_after_upstream_mismatch` | ValueErrorはPhase 2で発生、Link 4件残存 | ValueErrorはPhase 1(Write前)で発生、Link 0件 |

### Existing Contracts(Regression確認、維持)

Full Peer Test Suite・Full Repository Test Suiteの両方で以下が引き続き
PASSすることを確認した: AcceptedPeer必須・PIT Universe Completeness・
Missing Fiscal/Accounting Metadata Fail Closed・UTC Full Timestamp
Context Evidence ID・Peer Ordering Invariance・Peer Set Sensitivity・
Default Relation=NEUTRAL・LATEST_REPORTED_FY_PER第2階層Provenance。
`CURRENT_FY_COMPANY_FORECAST_PER`の第2階層(Observation→Price/EPS Raw
Lineage)は本Roundでも新設していない(D0095/D0096からの既知の限界を
維持、架空のFull Upstream Provenanceは主張しない)。

### Fresh Reload(Regression確認)

既存`test_provenance_bundle_and_fresh_process_reload`・`test_
regression_n_all_included_peer_upstream_lineage_reloadable`が引き続き
PASSし、Context・Target Observation・全Peer Observation・第1階層
Link・LATEST_REPORTED_FY_PER第2階層LinkがFresh Registry/Store
Instance経由で問題なく解決できることを確認した。

### Real 7203 Status / Research Semantics(維持、変更なし)

`REAL_7203_PEER_CONTEXT_STATUS = BLOCKED_BY_PEER_DATA`。
`PEER_DATA_ACQUISITION_STATUS = PEER_DATA_FETCH_APPROVAL_REQUIRED`。
`DATA_CONFIDENCE=LOW`・`EVIDENCE_CONFIDENCE=MEDIUM`・`RESEARCH_
CONFIDENCE=LOW`・`CONCLUSION=INCONCLUSIVE`。Real Peer Dataは追加して
いない。

### Quality Gates

- `ruff check`(`lib/peer/*`・`13_tests/test_peer_*.py`): All Pass。
- `ruff format --check`: All Pass。
- `mypy`(`lib/peer/*`・`lib/sources/catalog.py`、Project既定
  `python_version=3.11`): Success, no issues(8 files)。実装過程で
  `originating_source`/`delivery_provider`が`str | None`型であることに
  起因する2件のmypy Errorを発見し、明示的なNone Checkとfail closedを
  追加して解消した(具体的なD0097 Implementation Necessityに基づく
  修正、Opportunisticではない)。
- `mypy`(`13_tests/test_peer_*.py`): D0095/D0096と同じ既知環境問題
  (`numpy/__init__.pyi`、`import pytest`単体で再現、D0097とは無関係、
  未修正のPre-existing Pre-D0097 Fileで再現確認済み)によりProject
  既定Configではblockされる。Diagnostic目的のみ`--python-version 3.12`
  で迂回した結果、7 File全てSuccess(no issues)を確認済み。
- Targeted Peer Tests(`13_tests/test_peer_*.py`): **87 passed**
  (D0096の83件 + D0097新規Regression 4件: Forecast Exact Match
  Positive Test 1件 + Forecast Wrong Record Reject 2件 + Upstream
  Source Version Mismatch Prewrite Reject 1件)。
- Full `pytest Japanese_Equity_Lab/13_tests/`: **1383 passed, 1
  failed, 0 skipped**。唯一の失敗は`test_protected_path_hook.py::
  test_hook_warns_on_protected_screening_tool_paths`——D0074以来の
  既知Windows/Japanese Username Hook環境問題であり、今回のScope・
  変更と無関係(Pre-existing、Regressionではない)。

### Repository変更・Stage 3.15 Freeze遵守

`lib/peer/universe.py`・`lib/peer/comparability.py`・`lib/peer/
model.py`・`lib/peer/evidence.py`・`lib/sources/catalog.py`はいずれも
本Roundでは変更していない(Finding 5/6の修正に必要ではなかった)。
`lib/evidence/*`・`lib/valuation/*`・`lib/registry/*`・Stage 3.15
Acceptance Harnessもいずれも無変更。H0001 Locked Testは実行していない。
Consensus・Disclosure Semantic Extraction・Expected Return・Decision
Engine・Portfolio Engine・Real Peer Network Fetch・新規Providerへは
着手していない。D0089-D0096はRewriteしていない。

### Persistence / Commit対象

`lib/peer/builder.py`・`lib/peer/provenance.py`(既存Fileへの修正の
み)・`13_tests/test_peer_builder.py`・`13_tests/test_peer_evidence_
provenance.py`(既存Fileへの修正のみ)・このDECISIONS.md追記を
Commit対象とする。`lib/peer/universe.py`・`lib/peer/comparability.py`・
`lib/peer/model.py`・`lib/peer/evidence.py`・`lib/sources/catalog.py`
はCommit対象外(本Roundでは変更していない)。`02_company_research/
7203_Toyota_Motor/`はいずれもCommit対象外(既存の無関係なUntracked
Directory)。

## D0098 — Claude Code Post-Edit Hookの安全化(Fast Gate / Explicit Acceptance分離)

Research Production(`lib/`)・Stage 3.17系Researchへは着手していない。
PC Crash(の可能性)を契機に、Claude Code `.claude/hooks/` の実行構造を
見直したInfrastructure Decisionである。Stage 3.15/3.17 Freezeは無変更。
H0001は実行していない。

### Root Cause 1 — Python解決の誤り(D0097以前から継続)

`.venv/bin/python`(POSIX Venv Layout)固定でWindows実体(`.venv/Scripts/
python.exe`)を検出できず、存在しない`python3`へFallbackしていた結果、
Windows App Execution Aliasが解決するToolingを一切持たないGlobal
Pythonが選ばれ、"No module named ruff/mypy/pytest"が発生していた。
`.venv/Scripts/python.exe` → `.venv/bin/python` → `.venv/bin/python3`の
順でRepo-Root-Relativeに解決し、Global Pythonへは一切Fallbackしない
方針を維持した(この方針自体はD0098以前から実装済みで、変更していない)。

### Root Cause 2 — Post-Edit Hookの計算量的な危険性(新規特定)

`.claude/hooks/post_edit_quality_gate.sh`が、`PostToolUse`(Edit/Write/
MultiEditのたび)に以下を**毎回**実行する構造になっていた:

```
Edit/Write/MultiEdit
→ ruff check .(Repository全体)
→ ruff format --check .(Repository全体)
→ mypy core app.py scripts Japanese_Equity_Lab/lib
→ pytest tests/ Japanese_Equity_Lab/13_tests/ -q(Full Suite)
  → pytest内のHook Integration Test群(test_post_edit_quality_gate_hook.py)が
    Hook Script自体をsubprocessで再起動
    → その再起動されたHook Scriptの中で再度full ruff/mypy/pytestが走る
  → 別のTestがさらに`python -m venv`でNested Venvをゼロから作成
```

1回のFile編集につき、Repository全体のLint/Type Check/Full Test Suiteに
加えて、Full Test Suite自身の中でHook(=同じFull Gate)がsubprocessとして
再度起動されるという多重・入れ子(Nested/Recursive)構造になっており、
CPU・RAM・Process数を編集1回あたり本来必要な水準を大きく超えて消費して
いた。これがPC Crash / 極端なCPU-RAM-I/O消費の最有力原因と判断する。
品質基準そのものに欠陥があったわけではなく、**高頻度Trigger(毎編集)に
対して不適切な実行コスト・実行構造**が根本原因である。

### New Policy — Execution Cadenceの分離(品質基準は削除しない)

品質を削除するのではなく、**実行Timing(Cadence)を分離する**:

- **Layer A(Post-Edit Fast Gate)** — 毎Edit/Write/MultiEdit後、
  `.claude/hooks/post_edit_quality_gate.sh`が自動実行。
  - Repository-local `.venv` Python解決(Root Cause 1の方針を維持)。
  - `ruff`の利用可否のみ確認(mypy/pytestはこのLayerでは不要なため
    確認しない)。
  - Hook Stdin(Claude CodeのTool Input JSON)から`tool_input.file_path`
    をUnicode-safeに取得し(`protected_path_warning.sh`と同じStdin→
    Temp File→Python argv方式)、**その1ファイルのみ**に対して
    `ruff check`・`ruff format --check`を実行。
  - 対象が`.py`以外、または存在しないFileの場合はPython Quality Tool
    を一切起動せずexit 0。
  - mypy・pytestは**完全に削除**。Hook Script自身のsubprocess再起動・
    Nested Venv作成も一切行わない(Recursion Structureを構造的に排除)。
- **Layer B(Targeted Acceptance)** — Task完了時に人間/Main Claudeが
  明示的に実行。関連する`mypy`(該当パス)・関連する`pytest`(該当
  テストファイル/ディレクトリ)を対象範囲を絞って実行する。
  実行例(このRoundでの実施内容そのもの):
  `.venv/Scripts/python.exe -m pytest Japanese_Equity_Lab/13_tests/
  test_post_edit_quality_gate_hook.py Japanese_Equity_Lab/13_tests/
  test_protected_path_hook.py -m "not integration" -q`
- **Layer C(Full Acceptance)** — Stage Freeze/重要な受理判断時のみ、
  人間/Main Claudeが明示的に実行。従来のFull `ruff`/Full `mypy`/Full
  `pytest tests/ Japanese_Equity_Lab/13_tests/`を実行する。
  新しいCI Framework・専用Scriptは新設しない(既存の手動Command
  Contractをこの記録自体で残す)。

`PostToolUse` Hook(`.claude/settings.json`)からLayer B/Cを呼び出す経路
は存在しない。

### Reentrancy Safety

Layer A Hook Script自身がpytest・mypyを一切呼ばない設計にしたことで、
「Hook→pytest→Hook Integration Test→Hook Subprocess→pytest」という
再帰構造は**構造的に発生しなくなった**(Guardによる隠蔽ではなく、
呼び出し経路そのものを削除した)。既存のHeavy Integration Test
(Nested Venv作成でToolingの欠落をfail closed確認するTest)は削除せず
`@pytest.mark.integration`として残したが、Post-Edit Hook自体がもう
pytestを呼ばないため、通常のEdit経路からは自然に除外される
(Markingの有無に安全性を依存させていない)。

### Changed File Detection

複雑な新Architectureは作らず、既存の`protected_path_warning.sh`と同じ
Unicode-safe方式(Stdin→mktempのTemp File→Repository-local PythonがargvでFile
Pathを受け取り`rb`でOpenして`.decode("utf-8")`)を流用し、Claude Code
がHookへ渡す`tool_input.file_path`から対象1ファイルを取得する。
`cygpath`が利用可能な場合はPOSIX形式へ正規化(Windowsスタイル/Git Bash
双方に対応)。`.py`以外・存在しないFileは早期exit 0とし、無用な
Process起動を避ける。

### Mypy / Pytest Policy変更

mypyはPostToolUseごとに実行しない(理由: Repository全体へのDependency
Traversalコストと、Edit頻度に対する実行コストの不釣り合い)。pytestは
PostToolUseから完全に外す(理由: 上記Root Cause 2そのもの)。いずれも
品質基準としては維持し、Layer B/Cで明示実行する。

### Hook Integration Tests(要件A〜J)

`test_post_edit_quality_gate_hook.py`を全面改訂し、Layer A Fast Gateが
以下を満たすことを直接確認するTestを追加した: (A)Repository-local
Python解決、(B)Global Python非Fallback、(C)Toolingが無い場合のfail
closed(`@pytest.mark.integration`、Nested Venv作成を伴うため通常実行
から除外)、(D)Valid Python Fileでの成功、(E)Ruff失敗の非ゼロ伝播、
(F)non-Python Editでの完全skip、(G)pytestを起動しないこと(静的+動的
確認)、(H)mypyを起動しないこと(静的+動的確認)、(I)Nested Venvを
作成しないこと(静的確認)、(J)日本語/Unicode Repository Path互換性。

既存の`test_hook_scripts_do_not_hardcode_username_specific_paths`が、
`protected_path_warning.sh`内の一般化されたPlaceholder例
(`C:\Users\<日本語ユーザー名>\...`)に対して過剰反応してFAILしている
ことをFocused Test実行で発見した。これは`protected_path_warning.sh`の
実際のMachine固有ハードコードではなく(角括弧のPlaceholderであり実際の
ユーザー名ではない)、Test側のAssertionが広すぎたことによるFalse
Positiveと判断し、判定基準を実際の`Path.home()`文字列の埋め込み有無に
変更した(`protected_path_warning.sh`自体は無変更)。

### Quality Gates(このRoundで実施、Full Pytestは実行していない)

- `bash -n`(両Hook Script): Syntax OK。
- `.claude/settings.json`: JSON構文OK(無変更)。
- Fast Gate Direct Invocation(手動、有効なPython File 1件・
  non-Python File 1件): いずれも想定どおり(前者はruff check/format
  実行、後者は即exit 0)。
- Focused Pytest(`test_post_edit_quality_gate_hook.py`・
  `test_protected_path_hook.py`、`-m "not integration"`): **19 passed,
  1 deselected**。Full Suiteは実行していない(D0098の目的そのものが
  Post-Edit Hookからのfull pytest自動実行を排除する作業のため)。
- `ruff check` / `ruff format --check`(D0098で変更した唯一のPython
  File`test_post_edit_quality_gate_hook.py`のみ): All Pass。
- Repository全体のFull `ruff`/Full `mypy`/Full `pytest`は本Roundでは
  実行していない(Layer Cとして今後明示的なAcceptance Timingで実行)。

### Persistence / Commit対象・Scope

`.claude/hooks/post_edit_quality_gate.sh`(全面改訂、Layer A化)・
`Japanese_Equity_Lab/13_tests/test_post_edit_quality_gate_hook.py`
(全面改訂)・このDECISIONS.md追記をCommit対象とする。
`.claude/hooks/protected_path_warning.sh`・`.claude/settings.json`・
`Japanese_Equity_Lab/13_tests/test_protected_path_hook.py`は本Round
以前の既存修正(D0098着手前から作業中だったUncommitted変更)であり、
機能的な変更は加えていないが、D0098のCommit Scopeに含める。
`core/`・`app.py`・`tests/`・`lib/peer/*`等のResearch Production/
既存Screening Toolはいずれも無変更。Stage 3.17はFROZENのまま。H0001は
実行していない。`02_company_research/7203_Toyota_Motor/`はCommit対象外
(既存の無関係なUntracked Directory)。`.agents/`・`.codex/`・
`AGENTS.md`(Codex CLI向けの並行設定一式と推測されるUntracked
Directory/File)もD0098に必要とは証明できないためCommit対象外とし、
削除もしていない(`.codex/hooks.json`が参照するHook Scriptは
`.claude/hooks/`配下の今回変更したFileと同一Pathであるため、Codex CLI
使用時もLayer A化の恩恵を受けるが、`.codex/hooks/`配下の重複Copy自体は
本Roundでは未確認・未修正のまま残っている)。

### Residual / 既知の未実施事項

- `.codex/hooks/post_edit_quality_gate.sh`は`.claude/hooks/`配下の
  旧(Full Gate)版と同一内容のCopyであり、D0098のLayer A化を反映して
  いない。ただし`.codex/hooks.json`自体は`.claude/hooks/`配下を直接
  参照しているため、実際に使われるのは今回改訂したFileである
  (`.codex/hooks/`配下は使われていない孤立Copyの可能性が高いが、
  未確認のため断定しない)。
- `pytest.mark.integration`は`pyproject.toml`へ未登録(Unknown Mark
  Warningが出るのみで実行はBlockされない)。Marker登録は今回のScope
  (Expected Scope: 5 File)には含めておらず、必要であれば別Roundで
  `[tool.pytest.ini_options]`を追加する。
- Layer C(Full Acceptance)専用Scriptは新設していない。このDECISIONS
  記録に残したManual Command Contractを当面の実行手順とする。

## D0098.1 — Post-Edit Fast GateへのRepository Boundary Guard追加

D0098のLayer A(Fast Gate)を実運用したところ(D0099/D0100 Round)、
Claude Scratchpad配下(`%LOCALAPPDATA%\...\scratchpad\*.py`相当、
Repository外)のInvestigation Scriptを`Write`/`Edit`しただけで
Post-Edit Hookが失敗する事象が発生した。本Roundはこの根本原因を
特定・修正した。

### Root Cause

Post-Edit Fast Gateは`tool_input.file_path`が`.py`で終わり実在すれば
即座に`ruff check`/`ruff format --check`を実行しており、**そのFile
自体がこのRepository配下にあるかどうかを一切検証していなかった**。
Claude Scratchpad File(Repository外の一時Inspection Script)を編集
しただけでも、このRepositoryの`pyproject.toml`(`line-length=130`等)を
使ってruffが実行され、Repository外Fileのformat差分・行長超過だけで
Fast Gateが非ゼロ終了していた(`SCRATCHPAD_FALSE_POSITIVE`、実測:
`d0100_inspect.py`でのE501、`d0100_inspect.py`/`d0100_inspect2.py`
双方でのUnformatted File判定)。品質基準・Recursion構造いずれにも
問題は無く、**Fast Gateの対象範囲(Scope)がRepository境界を考慮して
いなかったこと**が唯一の原因である。

### Fix — Repository Boundary Guard

`.claude/hooks/post_edit_quality_gate.sh`のFile Path解決Python
Snippet(既存のStdin→Temp File→argv方式、変更なし)へ、`repo_root`
(既存`git rev-parse --show-toplevel`の出力、Bash側で新たに変数化した
のみで解決方式自体は無変更)を追加引数として渡し、`pathlib.Path.
resolve()` + `relative_to()`によるMembership Checkを追加した。

- **素朴な文字列Prefix比較ではない**: `relative_to()`はPath Parts単位
  で比較するため、Repository Root(例: `.../shoui-`)に対する
  Near-Prefix Path(例: `.../shoui-other/x.py`)を誤って内側と判定
  しない(Test`test_boundary_guard_rejects_near_prefix_sibling_
  directory`で実測確認)。
- **Windows Path前提**: `repo_root`(`git rev-parse --show-toplevel`)
  も`file_path`(Claude Code Tool Inputの生値)もいずれもWindows
  Drive-Letter形式(`C:/...`または`C:\...`)であり、この2つを直接
  `pathlib`(Windows Python)へ渡して比較する。cygpath由来のGit Bash
  POSIX形式Path(`/c/...`)はこのMembership Check自体には使わない
  (Windows Pythonの`pathlib`は`/c/...`をMSYS規約通りには解釈できず、
  Boundary Guardを誤動作させるため——実装中に実測で確認した)。
  既存のcygpath正規化(`.py`拡張子判定・`-f`存在確認・ruff起動時の
  引数)はこのGuardより後段のままで無変更。
- **判定不能時と同じFail Open経路**: Membership Check失敗
  (Repository外・`resolve()`失敗)は、既存の「file_pathが取得できない
  場合」と同じ`file_path`空文字列扱いに合流させ、新しいExit Code分岐
  を増やしていない(既存Fail Open方針の一貫性を維持)。

### Policy

`POST_EDIT_GATE_SCOPE = REPOSITORY_PYTHON_FILES_ONLY`。Repository外・
Scratchpad・一時File等の`.py`はPost-Edit Fast Gateの対象外であり、
品質チェック無しでskipされる(Blockしない、既存のnon-Python Fileや
存在しないFileと同じ扱い)。これはRepository自身のPython品質基準を
緩めたものではなく、**「何をこのGateの対象とみなすか」というScopeの
訂正**である。

### Tests

`Japanese_Equity_Lab/13_tests/test_post_edit_quality_gate_hook.py`を
更新した。D0098時点の要件A/D/E/G・H(動的)/Jは、Boundary Guard導入後も
実際にFast Gateがruff経路を実行することを検証し続ける必要があるため、
pytestの`tmp_path`(常にRepository外——通常OS Temp配下)ではなく、
新設したHelper`_repo_local_python_file()`(`Japanese_Equity_Lab/
13_tests/`配下に一意な名前でFileを作成し、Test終了後に必ず削除する
Context Manager)を使うよう更新した。

D0098.1固有のRegression Testを5件追加した: (A)Scratchpad相当のPathは
skip、(B)任意のRepository外Pathも同様にskip、(C)Repository配下の
`.py`はBoundary Guard導入後も引き続き実行される(過剰Block防止の
確認、要件Dと相補)、(D)Repository RootとFilesystem上兄弟関係にある
Near-Prefix Directoryを実Machine上に動的作成し(`Path.home()`等の
Hardcodeなし)、誤って内側と判定しないことを確認、(E)Repository外の
日本語/Unicode Pathも安全にskipされる。

### Quality Gates(このRoundで実施)

- `bash -n .claude/hooks/post_edit_quality_gate.sh`: Syntax OK。
- 手動Direct Invocation: Repository配下の`.py`(Windows Style Path)→
  ruff実行・成功。Repository外のScratchpad相当Path→skip。Repository
  RootとNear-Prefix関係にある兄弟Directory→skip(誤判定なし)。
- `ruff check` / `ruff format --check`(D0098.1で変更した唯一のPython
  File`test_post_edit_quality_gate_hook.py`のみ): All Pass。
- Focused Pytest(`test_post_edit_quality_gate_hook.py`・
  `test_protected_path_hook.py`、`-m "not integration"`): **24
  passed, 1 deselected**(D0098時点の19件 + D0098.1新規5件)。Full
  Suiteは実行していない。

### Persistence / Commit対象・Scope

`.claude/hooks/post_edit_quality_gate.sh`(Boundary Guard追加のみ、
既存のPython解決・ruff実行Logicは無変更)・
`Japanese_Equity_Lab/13_tests/test_post_edit_quality_gate_hook.py`
(Helper追加・既存TestのRepository配下化・新規5 Test追加)・この
DECISIONS.md追記をCommit対象とする。`protected_path_warning.sh`・
`.claude/settings.json`は本Roundでは無変更。`core/`・`app.py`・
`tests/`・`lib/peer/*`・`lib/evidence/*`・`lib/valuation/*`・
`lib/registry/*`等のResearch Production/既存Screening Toolはいずれも
無変更。Stage 3.17はFROZENのまま。H0001は実行していない。D0099/D0100
のInvestigation Outputは本Roundでは変更していない。

## D0101 — Stage 3.18.2: EDINET Narrative Normalization v1(Production実装)

D0099(Readiness Audit)・D0100(Type-1 Feasibility Probe)・D0100.2
(Human-Approved Toyota S100UP32取得・実データ検証)で確立した知見を、
初めてProduction Codeへ落とし込んだ。SemanticClaim抽出・LLM呼び出し・
EvidenceRecord生成はいずれも本Roundの意図的なScope外(D0101 §19)。

### 実装Module

`Japanese_Equity_Lab/lib/disclosures/normalization.py`(新設)。
`lib/disclosures/providers/edinet.py`(Raw Fetch)とは意図的に分離した
Provider非依存Module(Acquisition/Normalizationの責務分離、D0101 §2)。

### Core型

`NormalizedTextBlock`(taxonomy_element_name/occurrence_index/
normalized_text/char_start/char_end)・`NormalizedDisclosureMember`
(member_path/content_type/normalized_text/text_blocks)・
`NormalizedDisclosureDocument`(document_id/raw_canonical_content_hash/
normalizer_version/members)。いずれも`dataclass(kw_only=True,
frozen=True)`、既存`lib.disclosures.model`と同じ規約。SemanticClaim
相当のFieldは一切追加していない。

`MemberContentType`(HEADER/BODY/AUDIT/XBRL_INSTANCE/SCHEMA/LINKBASE/
MANIFEST/OTHER)はMember Path/拡張子からDeterministicに分類する
(D0101 §4)。Narrative正規化の対象は`HEADER`/`BODY`/`AUDIT`のみで、
`XBRL_INSTANCE`/`SCHEMA`/`LINKBASE`/`MANIFEST`は`members`に一切含めない
(誤ってProse Blockとして出力しない、Test P)。

### Normalization Rule(D0100/D0100.2で確立した規則をそのままCode化)

`_normalize_joined_text()`という**単一の関数**を、Member全体Text・
個々のTextBlock Textいずれにも同一に適用する(D0100で実際に自己再現した
「2つの異なるStrip方式の混在によるExact Substring Match破壊」を、
共有Token列からの導出によって構造的に排除、`_walk()`参照)。HTML Entity
Decode(`html.unescape`)・空白畳み込み(`\s+`→半角Space 1個)を行うが、
NFKC正規化は既定で適用しない(全角見出し「１【提出理由】」等の構造的
意味を保持する)。

### Hidden Content

`style="display:none"`(大小文字非依存)・`ix:hidden`要素配下のTextを
Document Order走査(`_walk()`)の中でExclude する。CSS Engineの挙動は
模倣せず、D0100/D0100.2で実際に観測された2つのMechanismのみをv1で
Supportする(D0101 §6)。

### TextBlock抽出とNested Fact(実データ検証で発見・修正)

`ix:nonNumeric`要素から`name`属性必須でFactを抽出する。**実装中に
S100UP32(AuditDoc)の実データ検証で、`escape="true"`の
`jpcrp_cor:IndependentAuditorsReportConsolidatedTextBlock`が内側に別の
`ix:nonNumeric`(`AuditFirm1Consolidated`等、監査法人名Fact)をNestして
持つことを発見した。** Nested FactをTop-level Blockとして独立抽出すると、
Postorder木走査によりInner FactがOuter Factより先に`facts`Listへ記録され、
`search_from`の単調増加SearchでOuter Fact自身のOffset特定が失敗する
ことを実際に確認した(`DisclosureNormalizationError`で再現)。修正として、
既に他の`ix:nonNumeric`の内側にある`ix:nonNumeric`はTop-level TextBlock
として抽出しない(そのTextはOuter FactのNormalized Textにそのまま含まれ
続けるため情報は失われない)よう`_walk()`へ`inside_fact`状態を追加した。
Regression Test`test_nested_ix_nonnumeric_is_not_extracted_as_separate_
top_level_block`で固定した。

空/ほぼ空のFactは`_MIN_TEXT_BLOCK_LENGTH=1`(完全に空のみ除外)という
明示的Constantで制御する(実測: `BusinessRisksTextBlock`が正規化後63
文字と短いが実質的な開示だったため、閾値を最小限に留めた、D0101 §7)。

### occurrence_index / char offset / Exact Quote Invariant

`occurrence_index`はMember内でTaxonomy要素名ごとに0始まりで付与する。
`char_start`/`char_end`はDocument Order Search(`str.find(text,
search_from)`、`search_from`をMatch終了位置まで単調に進める)で決定論的に
構築し、見つからない場合は`DisclosureNormalizationError`でFail Closed
する(架空のOffsetを作らない、D0101 §8)。

Exact Quote Invariant(`member.normalized_text[char_start:char_end] ==
block.normalized_text`)は`NormalizedDisclosureMember.__post_init__`で
Schema制約として強制する——`normalize_edinet_type1_zip()`経由でなく
直接構築した場合も同じ検証が働く(Test K、D0101 §9)。

### Raw Identity / Normalizer Version分離

既存`lib.disclosures.providers.edinet_zip.compute_canonical_zip_
content_hash()`をそのまま再利用し、新しいHash Algorithmは作っていない。
`raw_canonical_content_hash`(Raw Identity)と`normalizer_version`
(`EDINET_TYPE1_NORMALIZER_V1`、正規化Logic自体のVersion)は独立した
Fieldであり、正規化LogicのBugfix(本Roundで発生したNested Fact修正等)は
Raw Identityを変えない(D0101 §11)。Test Nで既存Hash関数の出力と一致
すること、Test OでZIP Timestampのみ異なる場合でもRaw Hashが不変である
こと(D0046の実観測パターンをSynthetic Fixtureで再現)を確認した。

### Member順序

Member Path(POSIX区切りへ正規化)の辞書順というDeterministicなRuleを
採用した(D0101 §13)。EDINET自身のManifest順序Parseは行わない
(Overengineeringを避ける、実測では両者は一致する)。

### PIT / Evidence境界

このModuleは`market_public_at`/`provider_available_at`/Historical
Eligibilityを一切算出・推論しない(D0101 §18)。`SemanticClaimRecord`・
`semantic_claim_to_evidence()`・`EvidenceRelation`付与・LLM呼び出しは
いずれも実装していない(D0101 §19、D0101は`NormalizedDisclosureDocument`
の構築で終わる)。

### Toyota S100UP32 Real Acceptance(Gitignored Raw Fileを使用、Commit対象外)

`Japanese_Equity_Lab/01_data/raw/EDINET/edinet_document_S100UP32_type1_
2024_09_interim_half_year_report.bin`(D0100.2で取得、D0016によりGit
Ignore対象、本Roundでも未Commit)に対しLocal Acceptance Probeを実行した:

- NORMALIZED_MEMBER_COUNT = 14(.htm Member、HEADER+BODY+AUDIT)
- TEXTBLOCK_COUNT = 52(Nested Fact除外後の値。除外前Naive Count[全
  `ix:nonNumeric`単純合計]は95件——差分33件はNested Fact、うち一部は
  D0100.2が「Duplicate Taxonomy Name」として報告した株主一覧Fact
  [`AddressMajorShareholders`等]も含む。D0100.2時点のRegex-based
  探索的ScriptはNestingを認識できず、これらをTop-level Duplicateとして
  過大にCountしていたことが今回判明した——D0100.2の観測自体は誤りでは
  ないが、より正確な構造理解はD0101のDOM-aware実装によって得られた)。
- `jpcrp_cor:ManagementAnalysisOfFinancialPositionOperatingResultsAnd
  CashFlowsTextBlock`(MD&A): 存在確認 = True
- `jpcrp_cor:BusinessRisksTextBlock`(Risk): 存在確認 = True
- EXACT_QUOTE_INVARIANT = 52/52(全件Pass)
- raw_canonical_content_hash = D0100.2で独立に計算した値
  (`6f9219ec545aee...`)と一致(既存Hash関数への統合を実データで確認)
- DUPLICATE_TAXONOMY_NAME_COUNT(Top-level、Nested除外後) = 0(この
  実Documentでは、Nested Fact除外後にTop-levelで名前が重複する
  TextBlockは存在しなかった——occurrence_index機構自体はSynthetic
  Test Iで引き続き検証されている)

抽出したToyota本文Textはこの記録・Repositoryいずれにも一切含めていない
(件数・存在確認・Hash値のみ)。

### Quality Gates(このRoundで実施、Targeted Onlyの理由: D0098 Post-Edit
Gate Policyと同じ「実行TimingをTargetedへ分離する」方針を踏襲)

- `ruff check` / `ruff format --check`(`lib/disclosures/normalization.py`・
  `13_tests/test_disclosures_normalization.py`のみ): All Pass。
- `mypy`(`lib/disclosures/normalization.py`のみ): Success, no issues。
- `mypy`(`13_tests/test_disclosures_normalization.py`): D0095以来の
  既知環境問題(`numpy/__init__.pyi`のPython 3.12構文、`import pytest`
  単体で再現)によりBlockされる。D0101とは無関係のPre-existing
  Environment Limitationであり、日和見的な修正はしていない。
- Targeted Pytest(`13_tests/test_disclosures_normalization.py`):
  **19 passed**(要件A〜P全件 + Header/Audit分類確認 + 空document_id
  拒否確認 + 実データ検証で発見したNested Fact Regression 1件)。
- Full Repository Suite/H0001はいずれも実行していない。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/lib/disclosures/normalization.py`(新設)・
`Japanese_Equity_Lab/13_tests/test_disclosures_normalization.py`
(新設)・このDECISIONS.md追記をCommit対象とする。`lib/peer/*`・
`lib/valuation/*`・`lib/evidence/model.py`・`lib/disclosures/providers/
edinet.py`・`.claude/hooks/*`はいずれも無変更。BUY/SELL/Expected
Return/Decision関連Codeは一切追加していない。Stage 3.17はFROZENのまま。
H0001は実行していない。`01_data/raw/EDINET/edinet_document_S100UP32_
type1_2024_09_interim_half_year_report.bin`はD0016によりGit Ignore
対象のためCommit対象外のまま(D0100.2から変更なし)。

## D0101.1 — EDINET Source Span Fidelityの修正(Codex Adversarial Audit対応)

D0101のRead-only Codex Adversarial AuditがFINAL_VERDICT=NEEDS_FIXを
返し、HIGH Finding 2件(D0101-F01・D0101-F02)を特定した。本Roundは
この2件のみを修正する(新機能追加なし、`normalization.py`・
`test_disclosures_normalization.py`・本DECISIONS.md追記のみが対象)。

### D0101-F01 — Offsetが誤ったOccurrenceへ結びつき得た

**問題**: D0101(初版)は`member_text.find(block_text, search_from)`と
いうPost-hoc Substring Searchで`char_start`/`char_end`を決定していた。
これはText内容の一致は証明するが、**構造的同一性は証明しない**。例えば
`<p>同文</p><ix:nonNumeric name="X">同文</ix:nonNumeric>`のように、
通常の地の文(Ordinary Prose)にFactと同じ文言が先行する場合、Factが
誤ってProse側のOccurrenceへ結びつく可能性があった。

**修正**: Offsetを`str.find()`によるSearchではなく、**同じDOM走査
(`_walk`)が生成するRaw Token列からStructuralに導出**する方式へ変更
した。具体的には: (1) `_walk`が集めたToken列を`_token_raw_span()`で
Raw結合文字列へ変換しつつ、各TokenのRaw開始Indexを記録する、(2) Raw
文字列全体を`_normalize_with_offset_map()`で一度だけ正規化し、Member
全体のNormalized TextとRaw→Normalized Index Mappingを得る、(3) 各Fact
についてRaw Token範囲内の最初/最後の非空白文字のNormalized Indexを
Mappingから引き、それを`char_start`/`char_end`とする。`block.
normalized_text`は`member.normalized_text[char_start:char_end]`の
**Sliceそのもの**として定義され、Member Text中の別の場所を検索して
一致箇所を探す操作は完全に無くなった。

`OFFSET_IDENTITY = STRUCTURAL`。`POST_HOC_STR_FIND_FOR_IDENTITY =
ABSENT`(`str.find`/`str.index`はIdentity決定に一切使用しない)。

これにより、旧`_extract_member_text_and_blocks()`にあった「見つから
なければFail Closed」という`DisclosureNormalizationError`分岐も削除
した——Structural導出はDOM上に実在するFactに対して常に一意に定義でき、
Post-hoc Searchが失敗しうる状況自体が構造的に存在しなくなったため
(Exact Quote Invariantは`NormalizedDisclosureMember.__post_init__`の
Constructor-level Validationで引き続き独立に再検証される、変更なし)。

### D0101-F02 — XML Entityの二重Decode

**問題**: `xml.etree.ElementTree`は既にXML Entity(`&amp;`/`&lt;`/
`&#38;`等)をParse時に解決済みである。旧`_normalize_joined_text()`は
それに加えて`html.unescape()`を呼んでおり、既にDOM解決済みのText
(例: Source `&amp;amp;`→DOM Text`&amp;`)をさらに二重Decodeして
`&`へ書き換えていた。これはSource上可視のTextを無言で改変する
Data Corruptionであり、Semantic Extraction Layer(将来Phase)が誤った
Textを引用する原因になり得た。

**修正**: `html.unescape()`の呼び出しを完全に削除した(`import html`
自体も未使用になったため削除)。DOM Text(`elem.text`/`.tail`)は
Parser自身がEntity解決済みでAuthoritativeであり、正規化Layer
(`_normalize_with_offset_map()`)はWhitespace処理(空白Run畳み込み・
先頭/末尾除去)のみを行う。

`ENTITY_DECODING_POLICY = DOM_TEXT_IS_AUTHORITATIVE_NO_SECOND_DECODE`。
`DOUBLE_ENTITY_DECODE = ABSENT`。

### Exact Quote Invariantの定義明確化

「Exact Quote Invariant」は**Versionされた正規化済みDocument Textに
対する厳密一致**を意味し、Raw XML Bytesとのbyte-for-byte一致を意味
しないことをModule Docstringへ明記した。Raw ZIPは引き続き
Authoritative Source(不変)のままであり、`normalized_text`はそこから
Deterministicに導出されるDerived Representation(空白畳み込み・Hidden
Content除外・Entity解決[XML Parser自身による、1回のみ]を経る)である。
Verbatim Raw Source一致は主張していない。

### Nested Fact Policy(変更なし)

D0101で導入した「Nested`ix:nonNumeric`はTop-level TextBlockとして
独立抽出しない」というPolicyは、本Roundでは**変更していない**
(`SAFE_WITH_NONBLOCKING_LIMITATION`のまま、Hierarchy Model自体の設計は
将来Phaseへ据え置く)。なお、D0101.1のStructural Offset方式では、
D0101で実際に発生した「Nested Factが`search_from`の単調増加Searchを
破壊する」という特定の破壊Mechanism自体は解消されている(Structural
導出はNestした範囲でも独立に正しく計算できる)が、それでもNested Fact
を独立Blockとして抽出しないPolicyは意図的に維持した(Scope外の
Redesignを行わないため)。

### Regression Tests(新規13件、既存19件はそのままPass)

D0101-F01向け8件(A〜H、要件通り): (A)Prose→Fact同文言でFact側
(2番目)を指す、(B)Fact→Prose同文言でFact側(1番目)を指す、(C)前後
両方に同文言、中央(Fact自身)を指す、(D)隣接する同一内容2 Factが別々の
非重複Offsetを得る、(E)FactのTextが先行Proseの部分文字列である場合も
Fact自身の独立Occurrenceを指す、(F)Fact内部のFormatting Tagが
Structural Offsetを壊さない、(G)Fact境界をまたぐ空白畳み込みがFact
自身へ漏れ出さない、(H)Fact境界に隣接するHidden NodeがOffsetを汚染
しない。いずれも内容一致だけでなく、Offset値そのもの(Occurrence
位置)を直接検証する。

D0101-F02向け5件(A〜E、要件通り): `&amp;amp;`→`&amp;`、`&amp;lt;`→
`&lt;`、`&#38;amp;`→`&amp;`、通常の`&amp;`→`&`、Numeric Entity単体の
Exactly Once Decode。いずれもElementTreeが構築するDOM Semantics(Raw
Byte Literalとの比較ではない)に対して検証する。

### Quality Gates(このRoundで実施、Targeted Only)

- `ruff check` / `ruff format --check`(`lib/disclosures/normalization.py`・
  `13_tests/test_disclosures_normalization.py`のみ): All Pass。
- `mypy`(`lib/disclosures/normalization.py`のみ): Success, no issues。
- Targeted Pytest(`13_tests/test_disclosures_normalization.py`):
  **32 passed**(既存19件 + D0101.1新規13件)。
- Full Repository Suite/H0001/Repository-wide mypyはいずれも実行して
  いない。

### Toyota S100UP32 Re-Acceptance(Gitignored Raw File、Commit対象外)

修正後のModuleで、D0101と同じ`edinet_document_S100UP32_type1_2024_09_
interim_half_year_report.bin`に対しLocal Acceptance Probeを再実行した:

- NORMALIZED_MEMBER_COUNT = 14(D0101から不変)
- TEXTBLOCK_COUNT = 52(D0101から不変)
- MD&A(`ManagementAnalysisOfFinancialPositionOperatingResultsAndCash
  FlowsTextBlock`)・Risk(`BusinessRisksTextBlock`)いずれも存在確認
  = True(D0101から不変)
- EXACT_QUOTE_INVARIANT = 52/52(D0101から不変)
- raw_canonical_content_hash = D0101/D0100.2と完全に同一の値
  (`6f9219ec545aee...`)——正規化LogicのBugfixがRaw Identityに一切
  影響していないことを実データで確認した(D0101 §11の設計意図通り)
- **新規**: TEXTBLOCK_RANGE_OVERLAP_COUNT = 0。各Member内のTextBlockを
  `char_start`順にSortし、隣接するBlockについて`previous.char_end <=
  current.char_start`が成立することを確認した。抽出されたTop-level
  TextBlock間でCharacter Rangeの重複が存在しないことを独立に検証した
  ものである。

  **この項目はDOM上のFact境界と`char_start`/`char_end`が完全に一致する
  こと自体を独立に再検証したものではない**(2026-08-31訂正、D0101.1
  初出時の呼称`DOM_BOUNDARY_OFFSET_MISMATCH`はこの点を過大に主張して
  いたため撤回する)。DOM Fact境界からNormalized Offsetへの対応は、
  `_walk()`→`_token_raw_span()`→`_normalize_with_offset_map()`という
  実装経路と、各Blockについて`block.normalized_text == member.
  normalized_text[block.char_start:block.char_end]`が成立するExact
  Quote Invariant(`NormalizedDisclosureMember.__post_init__`)によって
  検証されている。したがって本Acceptance Probeが独立に確認した追加
  条件は「Top-level TextBlock range同士が重複していないこと」のみで
  あり、DOM境界一致そのものの独立検証ではない。

抽出したToyota本文Textはこの記録・Repositoryいずれにも一切含めていない。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/lib/disclosures/normalization.py`(F01/F02修正)・
`Japanese_Equity_Lab/13_tests/test_disclosures_normalization.py`
(Regression Test 13件追加)・このDECISIONS.md追記をCommit対象とする。
`lib/evidence/*`・`lib/peer/*`・`lib/valuation/*`・ResearchArtifact・
`.claude/hooks/*`はいずれも無変更。SemanticClaim/PIT/Evidence関連の
実装は本Roundでも一切行っていない(D0101の境界をそのまま維持)。Stage
3.17はFROZENのまま。H0001は実行していない。

## D0102 — Stage 3.18.3: Semantic Claim Extraction Design(設計のみ、実装なし)

D0101.1完了後、D0101.1直上のLayer(EDINET正規化済みDisclosure Textから
SemanticClaimへの変換)をDesign Onlyで検討した。Production Code変更・
Test変更・DECISIONS.md以外への変更はいずれも行っていない。

### 初回設計 → Codex Adversarial Audit → NEEDS_DESIGN_FIX

初回提案(3-Stage: Candidate生成[LLM]→Deterministic Provenance
Validation→Faithfulness Verification、EvidenceSpan=常にWhole
TextBlock)に対しAdversarial Auditを実施し、`FINAL_VERDICT =
NEEDS_DESIGN_FIX`と判定した。BLOCKING Finding 5件:

- **D0102-A01(CRITICAL)**: LLMがどのTextBlockから抽出したかを
  自己申告するReading(=Identity Authorityが曖昧)を許容していた——
  D0101-F01と同型のRisk(Search対象がOffsetからTextBlock Identity自体へ
  移動しただけ)。
- **D0102-A03(HIGH)**: 1呼び出し1TextBlockが必須Requirementとして
  明記されていなかった。
- **D0102-C01(HIGH)**: Faithfulness Verificationに
  PROPOSITION_IDENTITY(主張されている属性・Property自体が Evidence と
  同一か)のCheckが欠落していた(例: 「販売台数が減少した」→
  「競争力が低下した」を検出できなかった)。
- **D0102-C02(HIGH)**: CERTAINTYのCheckがProbability Hedge
  (可能性がある等)のみを対象とし、Commitment Stage Escalation
  (「検討している」→「実施する」)を見落としていた。
- **D0102-E01(HIGH)**: `claim_id`のHash InputがEvidenceの
  `source_normalizer_version`/`source_raw_canonical_content_hash`を
  含んでおらず、将来のNormalizer変更時にContent相違を伴うID衝突
  (異なるEvidence Textが同一claim_idを得る)が理論上可能だった。

### D0102.1 — 修正設計、`FINAL_VERDICT = READY_FOR_IMPLEMENTATION`

上記5件全てをCLOSEDとする修正Architectureを設計した(実装はまだ行って
いない、次Round以降のScope)。要点:

1. **Identity Authority(A01/A03 Close)**: Deterministic Orchestration
   が1呼び出しにつき正確に1 NormalizedTextBlockを選択し、その
   Identity(document_id/member_path/taxonomy_element_name/
   occurrence_index/char_start/char_end/source_raw_canonical_
   content_hash/source_normalizer_version)をLLM呼び出し**前**に
   確定する。LLMはClaim内容(claim_type/normalized_claim_text/
   direction)のみを出力し、Identity/Offset/Quote/Versionはいずれも
   出力しない・出力しても権威を持たない
   (`SOURCE_IDENTITY_AUTHORITY = CALLER_PINNED_NON_LLM`、
   `ONE_SOURCE_TEXTBLOCK_PER_EXTRACTION_CALL = REQUIRED_V1`)。
2. **Evidence Binding方向(A02 Close)**: `EVIDENCE_BINDING_DEPENDS_ON_
   SOURCE_NOT_CLAIM = TRUE`——Evidence BindingはClaim Textから独立に、
   常にKnown TextBlock→Candidateの順で行う(逆方向・Claim Textからの
   Evidence再探索は構造的に発生しない)。
3. **Evidence Span Cardinality修正(B02 Close)**: v1では
   `SemanticClaim`は`EvidenceSpan`を**Tupleではなく単数**で持つ
   (旧設計はMulti-Span対応を許容していたが、Cross-Block Composition
   はFaithfulness Verificationを不必要に複雑化するため、v1では単一
   TextBlockに完全に収まるClaimのみを扱い、Cross-Block Reasoningが
   必要なCandidateは`requires_cross_block_reasoning`としてQuarantine
   する)。`EvidenceSpan`はCaller-pinned TextBlockの全体そのもの
   (char_start/char_end/normalized_textはTextBlockから逐語Copyのみ、
   独自のOffset計算・Substring Re-resolutionは一切行わない)。
4. **Faithfulness Model拡張(C01/C02 Close)**: 6→8軸へ拡張
   (PROPOSITION_IDENTITY・SUBJECT/ATTRIBUTION・SCOPE・
   CAUSAL_STRENGTH・CERTAINTY_AND_COMMITMENT・TEMPORAL_SCOPE・
   QUANTITY・NEGATION)。PROPOSITION_IDENTITYはLLMによるProperty
   Label抽出(Advisory Inputのみ)+ Deterministicな承認済み同義語
   TableでのCheckという形にし、LLMの自由な同一性判断を最終権威と
   しない。CERTAINTY_AND_COMMITMENTはEpistemic Tier(可能性がある/
   見込み/断定)とCommitment Tier(検討中/予定/決定/実施)を独立2軸の
   機械的Marker Word Listでcheckし、いずれの軸もEvidence以上には
   強化させない。判定不能な場合は`REVIEW_REQUIRED`(Silent Acceptは
   しない)。
5. **claim_id修正(E01 Close)**: `semantic_identity_key`
   (document_id・source_raw_canonical_content_hash・
   source_normalizer_version・member_path・taxonomy_element_name・
   occurrence_index・char_start・char_end・claim_type・
   normalized_claim_text・schema_versionのHash、extraction_version
   除外)と`claim_id`(`semantic_identity_key`+extraction_versionの
   Hash)を分離した。Raw Content/Normalizer Version/Evidence座標/
   Claim Type/Semantic Proposition/Schema Versionいずれかが変われば
   `semantic_identity_key`(ひいてはclaim_id)も必ず変わる。異なる
   Extraction Run(Model Version違い)が同一Evidenceから同一Textを
   独立に再生成した場合は`semantic_identity_key`が一致することを
   Cross-Validation Signalとして利用可能(claim_id自体は
   Extraction Run単位で別々のまま、Append-Only)。

### Taxonomy(6種、OTHER_MATERIAL_DISCLOSUREはv1除外)

`PERFORMANCE_CHANGE`・`PERFORMANCE_DRIVER`・`BUSINESS_RISK`・
`MANAGEMENT_EXPLANATION`・`OUTLOOK`・`CAPITAL_ALLOCATION`。
`OUTLOOK`はv1に含める(TEMPORAL_SCOPE/CERTAINTY_AND_COMMITMENT両軸で
既に Gate されるため、Source自身が既にForward-lookingな内容のみ
安全に扱える)。`OTHER_MATERIAL_DISCLOSURE`はInclusion基準を持たない
Catch-allとなりSemantic Overreach Riskを高めるため、v1からは除外した
(Coverage Gapとして許容、Safety Gapにはしない)。
`BULLISH`/`BEARISH`/`POSITIVE_CATALYST`等Investment判断語は一切
含めない(direction Fieldも常にSourceの語彙をそのまま反映するのみで、
独立判断ではない)。

### PIT / Evidence境界(変更なし、明示のみ)

`EvidenceSpan.document_id`は既存`DisclosureDocument.
internal_document_id`(D0045)と同一Identity空間であることを明記した
(D0102自身はTimestampを持たない、PIT判定は既存DisclosureDocument/
SourceMetadataへのJoinに委譲)。`generated_at`等のExtraction
Timestampは`EXTRACTION_TIMESTAMP_IS_NOT_PIT_AVAILABILITY = TRUE`と
して、PIT判定に一切使用しないことを明示した。

### 既知の残存Risk(Blockingではない、Bounded/Monitored)

Faithfulness 8軸ChecklistはConservative Gateであり、Formal Proofでは
ない——列挙されていないOverreach Patternまで完全に防げるとは主張しない
(`REVIEW_REQUIRED`という逃げ道と、Automationを当面停止したままにする
ことで抑制する)。`generated_at`がPIT判定へ誤用されないことはSchema
Levelでは強制できず、命名Invariant+実装Guardrail(PIT判定Codeと
Extraction Timestampを同一Moduleに置かない等)による運用的対策に
留まる。

### Persistence / Commit対象・Scope

このDECISIONS.md追記(D0102・D0102.1、設計のみ)がCommit対象の全てで
ある。`lib/disclosures/*`・Test・`.claude/hooks/*`はいずれも無変更。
SemanticClaim/EvidenceSpan等のSchema自体はまだCode化していない
(次Round以降のScope、`lib/disclosures/semantic_claims.py`予定)。
LLM抽出Logic(Stage 1/Faithfulness Verification)は本Roundでは設計の
Mechanism論までであり、実装・Prompt作成はさらに別Roundとする。Stage
3.17はFROZENのまま。D0098.1はFROZENのまま。H0001は実行していない。
Automation未着手(`AUTOMATION_READINESS = NOT_READY`)。

## D0102.2 — Stage 3.18.4: Semantic Claim Provenance Schema実装(Deterministic層のみ)

D0102.1で確定したDeterministic Contractを、初めてProduction Codeへ
実装した。LLM Candidate生成・8軸Faithfulness Verification Algorithmは
いずれも本Roundの意図的なScope外(D0102.1の設計をそのままCode化する
Schema/Provenance Infrastructureのみ)。

### 実装Module

`Japanese_Equity_Lab/lib/disclosures/semantic_claims.py`(新設)。
`EvidenceSpan`(逐語Copyのみ、`from_text_block()`Factory経由を推奨、
Constructor自体もIndependentに`__post_init__`でInvariant検証)・
`SemanticClaim`(`evidence_span`は単数Field、Tuple/Listを渡すと
`isinstance`チェックによりRuntime Rejectされる——D0102.1 B02修正の
Cross-Block Composition不可能性をRuntimeでも保証)・
`SemanticClaimType`(6種、`OTHER_MATERIAL_DISCLOSURE`除外)・
`ClaimDirection`(INCREASE/DECREASE/UNSPECIFIED)・
`FaithfulnessOutcome`(ACCEPT/REJECT/REVIEW_REQUIRED)・
`RevalidationResult`(VALID/NEEDS_REVALIDATION)。

### Identity/Hash実装

新しいHash Algorithmは作らず、既存`lib.reproducibility.
hash_json_safe()`(JSON `sort_keys=True`によるKey名Alphabetical
Order、SHA-256)をそのまま再利用した。`compute_semantic_identity_key()`
(`extraction_version`を含まない)と`compute_claim_id()`
(`semantic_identity_key`+`extraction_version`)を分離実装し、
`build_semantic_claim()`Helperで両方を自動導出する。

### REVIEW_REQUIRED Contract設計判断

D0102.1 §8の指示に従い、`faithfulness_review_required`(bool)のみで
なく`faithfulness_outcome`(`FaithfulnessOutcome`)も併せて保持する
設計を採用した(理由: Booleanのみでは`REVIEW_REQUIRED`の理由を後から
拡張しにくく、また`SemanticClaim.__post_init__`で両者の整合性を
相互検証することで「Outcome=ACCEPTなのにreview_required=True」等の
矛盾State混入をConstructor Levelで構造的に排除できるため)。加えて
`faithfulness_outcome=REJECT`のCandidateは`SemanticClaim`自体を構築
できないようにした(REJECTされたCandidateはD0102.1のArchitecture図
通り「discarded, logged」であり、そもそも`SemanticClaim`Instanceには
ならないという設計をそのままCode化した)。

### Revalidation実装

`revalidate_evidence_span()`は`str.find`/`str.index`等のSearchを一切
使わず、`document_id`/`member_path`/`taxonomy_element_name`/
`occurrence_index`によるLookupのみでMember/TextBlockを特定する。
Version(`source_raw_canonical_content_hash`/`source_normalizer_
version`)不一致は`NEEDS_REVALIDATION`を返すのみ(Silent Remapも
Silent Trustもしない)。Version一致にもかかわらずContent/Offset自体が
食い違う場合(Tampering/Corruption疑い)は`SemanticClaimSchemaError`で
Fail Closedする(Versionが同じならD0101.1の決定論的挙動により同一
Contentになるはずのため、これはVersion Migrationとは異なる、より
深刻な不整合として扱う)。`generated_at`はこの関数内で一切参照しない。

### Tests(35要件、40 Test関数、`test_disclosures_semantic_claims.py`新設)

D0101.1の実Object(`normalize_edinet_type1_zip()`)に対してSchemaを
実際に動かすBlack Box方式を踏襲し、D0102.2独自のFake Objectは作って
いない。Identity Property(A-I相当、Same Input→Same Key・
Extraction Version変更→claim_idのみ変化・Raw Hash/Normalizer
Version/Offset/Claim Type/Claim Text/Schema Version変更→
semantic_identity_key変化・作成順序非依存)・Revalidation(Tampering
検知・Out-of-bounds検知・Version Mismatch検知・正常Revalidation)・
Taxonomy(6種Accept・禁止Type不可能)・Claim Text Validation(空・
空白のみ・制御文字Reject、Verbatim一致はAllow)・REVIEW_REQUIRED
Contract(矛盾State拒否)・Entity/Unicode保持・Hidden Content非再出現
をいずれも実データに近いSynthetic Fixtureで固定した。

実装過程で発見したTest自体の誤り1件: 「異なる2 TextBlock」Testで
異なるTaxonomy名を使っていたため、`occurrence_index`不一致という
誤ったAssertionになっていた(occurrence_indexはMember内で同一Taxonomy
名ごとに独立Countされる、D0101.1の既存仕様通り正しく動作していた)。
同一Taxonomy名を2回使うFixtureへ修正し、`occurrence_index`
Disambiguationを正しくExerciseするようにした。

### Quality Gates(このRoundで実施、Targeted Only)

- `ruff check` / `ruff format --check`
  (`lib/disclosures/semantic_claims.py`・
  `13_tests/test_disclosures_semantic_claims.py`のみ): All Pass。
- `mypy`(`lib/disclosures/semantic_claims.py`のみ): Success, no
  issues。実装中に`**dict[str, str | int]`形式のKeyword Unpackingが
  mypyでArgument Type Errorとなったため、EvidenceSpanの各Fieldを
  明示的なKeyword引数として渡す形に修正した(Dict Unpack自体を
  廃止、型安全性を優先)。
- `mypy`(`13_tests/test_disclosures_semantic_claims.py`): D0095以来の
  既知環境問題(`numpy/__init__.pyi`のPython 3.12構文)によりBlocked。
  D0102.2とは無関係のPre-existing Environment Limitation、日和見的な
  修正はしていない。
- Targeted Pytest(`13_tests/test_disclosures_semantic_claims.py`):
  **40 passed**。
- Regression確認(`13_tests/test_disclosures_normalization.py`、
  D0101.1既存Test): **32 passed**(無変化)。
- Full Repository Suite/H0001はいずれも実行していない。

### Toyota S100UP32 Structural Acceptance(Gitignored Raw File、
Commit対象外、Schema/Factoryのみ・LLM不使用)

- NORMALIZED_MEMBER_COUNT = 14(D0101.1/D0101.2から不変)
- TEXTBLOCK_COUNT = 52(不変)
- EVIDENCE_SPAN_FACTORY_SUCCESS_COUNT = 52/52(全TextBlockからEvidence
  Span Factoryが成功)
- EVIDENCE_SPAN_EXACT_SLICE_INVARIANT_COUNT = 52/52
- EVIDENCE_SPAN_REVALIDATION_SUCCESS_COUNT = 52/52(全件VALID)
- MDA_EVIDENCE_SPAN_FACTORY_SUCCESS = True
- RISK_EVIDENCE_SPAN_FACTORY_SUCCESS = True

抽出したToyota本文Textはこの記録・Repositoryいずれにも一切含めていない
(件数・Boolean結果のみ)。本RoundではTextBlockを`SemanticClaim`へ
変換していない(Semantic Extraction自体が未実装のため、52件の
TextBlock全てがSemanticClaimになる必要はない、D0102.2 §18)。

### 明示的な未実装確認

`LLM_EXTRACTION_IMPLEMENTED = NO`。`FAITHFULNESS_CHECKER_IMPLEMENTED
= NO`(PROPOSITION_IDENTITY/SUBJECT-ATTRIBUTION/SCOPE/CAUSAL_
STRENGTH/CERTAINTY_AND_COMMITMENT/TEMPORAL_SCOPE/QUANTITY/NEGATIONの
いずれも未実装)。`AUTOMATION_READINESS = NOT_READY`(変更なし)。

### Adversarial Self-Check(Commit前、D0102.2 §20)

`str.find()`/`str.index()`によるIdentity解決・Fuzzy Matching・Claim
Text駆動のEvidence Lookup・Random UUID・組み込み`hash()`・Model/LLM
依存・Multi-EvidenceSpan SemanticClaim・`generated_at`のPIT用途・
Inferred `supersedes_claim_id`・Silent Offset Rebindingのいずれも
**ABSENT**(Grep + Code Reviewで確認)。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/lib/disclosures/semantic_claims.py`(新設)・
`Japanese_Equity_Lab/13_tests/test_disclosures_semantic_claims.py`
(新設)・このDECISIONS.md追記をCommit対象とする。`lib/peer/*`・
`lib/valuation/*`・`lib/evidence/model.py`・ResearchArtifact・
`.claude/hooks/*`・Stage 3.17 Code・D0098.1 Codeはいずれも無変更。
Automation/Orchestration Codeは追加していない。H0001は実行していない。

## D0102.3 — Candidate Extraction Boundary設計(設計+Adversarial Auditのみ、実装なし)

D0102.2実装のAdversarial Audit(`FINAL_VERDICT = SAFE_TO_PROCEED`)で
持ち越されたResidual Finding**D0102.2-A01**(EvidenceSpanは直接構築
可能で、Source Revalidationが必須ではない)を、D0102.1直上の
Candidate Extraction Boundary設計で閉じる(または無害化する)ことを
目的としたRoundである。Production Code・Test・LLM呼び出しはいずれも
実装していない。

### D0102.2-A01のClosure(Integration Boundaryでの無害化)

`TRUSTED_EVIDENCE_REQUIRED_BEFORE_MODEL_CALL = TRUE`。以下の順序を
必須Contractとして確定した: (1) Orchestrationが正確に1
`NormalizedTextBlock`を選択、(2) `EvidenceSpan.from_text_block()`で
Trusted EvidenceSpanを構築、(3) **`revalidate_evidence_span(...) ==
VALID`をModel呼び出し**直前**に必ず確認する**(NEEDS_REVALIDATIONまたは
Exceptionの場合はModelを一切呼ばない)、(4) Model呼び出し、(5) Model
出力はSemantic Fieldのみ、(6) Candidateは同一のEvidenceSpan Instance
へBindする。

この設計により、`semantic_claims.py`自体がEvidenceSpanの直接構築を
まだ技術的に許容している(D0102.2の既知Residual)ことは変えないまま、
**構築経路に関わらずModel呼び出し前のRevalidationが必須**になるため、
偽装/Fabricated EvidenceSpanは実在するSourceと一致しない限り必ず
Revalidationで弾かれる。D0102.2-A01はIntegration Boundaryで
**Neutralize**された(Schema層自体の追加的Hardening——private
Constructor相当のSentinel Pattern等——は別Roundの小さな任意改善として
残した、Blockingではない)。

### Model Authority Boundary

Model出力Schemaは`{"candidates": [{"claim_type", "normalized_claim_
text", "direction"}]}`の3 Fieldのみ(EvidenceSpan/Document ID/Offset/
Timestamp/Schema Version/Extraction Version/Claim ID/Semantic
Identity Key等のIdentity系Fieldは一切含めない)。これらがModel出力に
含まれていた場合は`REJECT_RESPONSE`(`MODEL_CONTRACT_VIOLATION`として
分類、Silent Ignoreしない)。`ONE_SOURCE_TEXTBLOCK_PER_EXTRACTION_
CALL = REQUIRED_V1`を維持。Model入力はTextBlockの`normalized_text`+
`taxonomy_element_name`のみ(会社名/銘柄コード/Filing種別/期間等は
意図的に含めない——特に会社名はModelの事前学習知識によるContamination
Riskがあるため除外、`taxonomy_element_name`はPIT-safeかつ分類に
直接有用なため含める)。

### BUSINESS_RISK構造Rule(Substring Heuristicを明示的に却下)

`taxonomy_element_name contains "Risk"`という素朴なSubstring Match
は、本Repository自身の既存原則(D0045、`lib/disclosures/model.py`
DocumentKind Docstring「Provider固有Codeからのmappingは明示的Mapping
Tableのみで行い、substring heuristicは使わない」)に反するため却下
した。代わりに実測済みTaxonomy要素名(`jpcrp_cor:BusinessRisksText
Block`)のみを含む明示的Allowlistを採用し、これに一致しないTextBlock
ではBUSINESS_RISKをLLMへ選択肢として提示しない(LLMが内容から「risky
そう」と判断してBUSINESS_RISKを付与することを構造的に禁止)。

### Direction FieldはLiteral Quantity Movementのみ

「損失が減少した」→`DECREASE`(数値としての減少、Good Newsという
評価ではない)。評価的表現(改善/悪化等)からDirectionを推測しない。
明示的な数量変化が本文に無い場合は`UNSPECIFIED`。

### Claim Granularity精密化

「原材料価格の上昇により営業利益が減少した。」は単一のCausal Claim
ではなく、`PERFORMANCE_CHANGE`(営業利益減少という事実)と
`PERFORMANCE_DRIVER`(原材料価格上昇という帰属された要因)の**2件**へ
分離することとした(同一EvidenceSpanを参照する複数Claimは既存D0102.2
Infrastructureで既に検証済み)。事実Claimと帰属Claimを分離することで、
後続層が両者を独立に扱える。

### 長大TextBlock Policy

Model Context Budgetを超えるTextBlockは、Chunkingせず
`SKIP`/`QUARANTINE(TOO_LONG_FOR_EXTRACTION)`とする(Chunkingは
Whole-TextBlock v1 Policyを破壊し、新たなSub-block座標問題を生むため
明示的に却下)。閾値自体はImplementation Round側でModel Context
Budgetに応じて確定する。

### Prompt Injection境界

Source Text(EDINET開示文)はModelにとってUntrusted Dataである。
構造的Delimiting(SourceをData Fieldとして明示的に分離、Instructionと
混在させない)+ Schema-Constrained Output(構造化出力)の2層で対処し、
引用符のみへの依存はしない。Injection検知Heuristic自体は作らない
(信頼性が低いため)——Injectionの結果として禁止Fieldや不正Structureが
出力された場合は既存のREJECT_RESPONSE/MODEL_CONTRACT_VIOLATION経路が
そのまま機能する。

### Candidate Generation ≠ Faithfulness Certification

`CANDIDATE_GENERATION_IS_NOT_FAITHFULNESS_CERTIFICATION = TRUE`。同一
Model呼び出しでCandidateを生成しつつ自己証明させることを明示的に禁止
した。D0102.4(未設計)は独立した第2Pass(Model/Deterministic
Hybrid)を推奨したが、本Round自体はD0102.4を設計しない。

### Adversarial Self-Audit(残存Risk、いずれもBlockingではない)

Modelの事前学習知識・Prompt Injectionはいずれも構造的Mitigationのみで
完全排除はできない(LLMを使う以上不可避、D0102.3-F01/F02、LOW/
NONBLOCKING_LIMITATION)。他の全項目(EvidenceSpanへのLLM関与・複数
TextBlock混入・BUSINESS_RISK捏造・Faithfulness自己証明・generated_at
のPIT誤用等)はいずれも設計上構造的に不可能であることを確認した。

### Persistence / Commit対象・Scope

このDECISIONS.md追記のみがCommit対象(設計+Audit Recordのみ)。
Production Code・Test・LLM SDK・Prompt本体はいずれも追加していない。
Stage 3.17・D0098.1はいずれも無変更。H0001は実行していない。
`AUTOMATION_READINESS = NOT_READY`(変更なし)。次Round(未着手)は
Candidate Extraction Implementation(この設計に基づくSchema/
Orchestration Code)であり、Faithfulness Verification(D0102.4)・
Automationはいずれも別Roundに据え置く。

## D0102.3.1 — Candidate Extraction実装(D0102.3承認Boundaryのそのままの実装)

D0102.3で承認されたArchitecture(`READY_FOR_IMPLEMENTATION`)を
再設計せず、そのままCode化した。Faithfulness Verification(D0102.4)は
本Round引き続き別Round据え置き。

### 実装Module

`Japanese_Equity_Lab/lib/disclosures/candidate_extraction.py`(新設)。
`lib.disclosures.normalization`/`lib.disclosures.semantic_claims`の
既存Model(`NormalizedDisclosureDocument`/`EvidenceSpan`/
`SemanticClaimType`/`ClaimDirection`/`revalidate_evidence_span()`/
`build_semantic_claim()`等)は一切複製せずそのまま再利用した。
`validate_claim_text()`をD0102.2側の`semantic_claims.py`で
`_validate_claim_text()`から公開関数へ改名し(呼び出し元1箇所を
追従修正、既存40 Test再検証済み)、Candidate Text Validationの
重複実装を避けた。

### D0102.2-A01のIntegration Boundary Closure

`extract_candidates()`を本Moduleの唯一の公開Entrypointとし、
`model.extract(...)`を呼び出す経路をこの関数の内部1箇所のみに限定
した(Grepで確認、他に呼び出し箇所なし)。関数内部は
`revalidate_evidence_span(...) == RevalidationResult.VALID`の確認→
`max_source_chars`以内であることの確認、の順で全てPassした場合に
のみModelを呼び出す。`SemanticClaimSchemaError`のRaise(構造的
不整合・Tampering疑い)・`RevalidationResult.NEEDS_REVALIDATION`
(Version不一致)いずれも`SOURCE_REVALIDATION_FAILED`として扱い、
Model呼び出しをBlockする。`extraction_version`/`prompt_hash`が
空の場合は`CandidateExtractionSchemaError`をModel呼び出し前に
Raiseする(Caller Programming Error)。

### Model Authority Boundary実装

Model Raw出力は`_validate_and_build_candidates()`が一元的に検証する。
Top-levelが`{"candidates": [...]}`以外の形・`candidates`がList以外・
上限(`MAX_CANDIDATES_PER_TEXTBLOCK=20`)超過はResponse全体を
`MODEL_CONTRACT_VIOLATION`とする。各Candidate Dictに`document_id`・
`member_path`・`taxonomy_element_name`・`occurrence_index`・
`char_start`/`char_end`・`supporting_quote`・`source_raw_canonical_
content_hash`・`source_normalizer_version`・`claim_id`・
`semantic_identity_key`・`schema_version`・`extraction_version`・
`generated_at`・`market_public_at`・`provider_available_at`・
`evidence_span`のいずれか1つでも含まれていた場合はResponse全体を
`MODEL_CONTRACT_VIOLATION`とする(Silent Ignoreしない)。許可Key
(`claim_type`/`normalized_claim_text`/`direction`)以外のKeyが1つでも
あれば同様にResponse全体を拒否する。個別Candidateの型不正・不正
Enum値・Text長超過はCandidate単位でSkip(`rejected_candidate_count`
に計上)し、Response全体は拒否しない(構造Violationと値Violationを
明確に区別する設計)。

### BUSINESS_RISK Allowlist実装(Substring Heuristic不使用)

`BUSINESS_RISK_ELIGIBLE_TAXONOMY_NAMES = frozenset({"jpcrp_cor:
BusinessRisksTextBlock"})`のみを許可する明示的Allowlistとして実装した
(`"Risk" in taxonomy_element_name`のようなSubstring判定は一切ない、
Grepで確認)。Modelが非対象TextBlockに対してBUSINESS_RISKを返した
場合はCandidate単位のSkipではなくResponse全体を
`MODEL_CONTRACT_VIOLATION`とする(D0102.3 §7の通り、Hard Constraintの
無視は深刻なContract Violationとして扱う)。

### Direction/Claim Granularity実装

`direction`はModel出力の`ClaimDirection` Enum値をそのままPass-Through
するのみで、本Module自身が語彙から意味を再解釈することはない(「損失が
減少した」→`DECREASE`のまま、Good/Bad再解釈をしない)。因果Claimの
2件分割(`PERFORMANCE_CHANGE`+`PERFORMANCE_DRIVER`)は、Model側が
複数Candidateを返せば本Moduleがそのまま受理し、両方を同一
`EvidenceSpan` Instanceへ束縛する(Test`test_causal_claim_splits_
into_two_candidates_sharing_one_evidence_span`で
`is`比較により同一Instanceであることを確認)。

### 長大TextBlock Policy実装

`max_source_chars`(既定`DEFAULT_MAX_SOURCE_CHARS=8000`、呼び出し側で
上書き可能、Model非依存のCharacter-based Proxy)を`evidence_span.
supporting_quote`の長さと比較し、超過時は`TOO_LONG_FOR_EXTRACTION`を
返してModelを呼び出さない。Chunkingは実装していない(部分Source Text
をModelへ渡す経路は存在しない、Testで`model.last_call is None`を
確認)。

### Prompt Injection境界実装

Modelへ渡すのは`taxonomy_element_name`+`source_text`
(=`evidence_span.supporting_quote`)の2値のみ(Keyword引数のみを
受け取る`CandidateExtractionModel` Protocol)。会社名・銘柄コード・
書類種別・提出期間・他のTextBlock・市場データはいずれも渡さない
(Test`test_model_receives_only_taxonomy_element_name_and_source_
text`で確認)。Keyword検知Heuristicは実装しておらず、Source Text内に
Injection的な文言が含まれていても、それはStructural Data Fieldとして
渡るのみで、禁止Field出力等のContract Violationが実際に発生した場合は
既存のMODEL_CONTRACT_VIOLATION経路がそのまま機能する(構造的分離のみ、
Keyword Blocklistは作らない)。

### Candidate ≠ 確定したSemanticClaim

`SemanticClaimCandidate`は`claim_id`/`semantic_identity_key`/
`FaithfulnessOutcome`のいずれも属性として持たない(Test`test_
semantic_claim_candidate_has_no_claim_id_or_semantic_identity_key_
attributes`で`hasattr()`により確認)。`build_semantic_claim()`(D0102.2
既存)は本Roundから一切呼び出していない——Candidateから
`SemanticClaim`への昇格経路は未実装のまま(Faithfulness Verification、
D0102.4後に実装予定)。

### Provenance実装

`AiDerivedProvenance`(D0102.2既存、変更なし)をそのまま再利用し、
`generated_at`は本Module内(`datetime.now(UTC)`)で確定する——Model
自身に自己申告させることはない。`AiDerivedProvenance`自体が
`market_public_at`/`provider_available_at`相当のFieldを持たないため、
`generated_at`をPIT可用性として誤用する経路は構造的に存在しない
(Test`test_extraction_provenance_generated_at_is_not_treated_as_pit_
signal`で確認)。

### Tests(48 Test関数、`test_candidate_extraction.py`新設)

Revalidation Gate A-F(VALID時のみModel呼び出し・NEEDS_REVALIDATION・
構造的Tampering・document_id不一致・Over-Budget・extraction_version/
prompt_hash欠落、いずれも`model.call_count == 0`を直接Assert)、
Model Authority/Contract Violation(禁止Field16種の個別Parametrize
Test含む、Top-level構造不正、Candidate上限超過、Key過不足、Model
Exception→MODEL_ERROR)、Taxonomy Eligibility(Allowlist受理・
非対象Reject・**Substring Heuristic回帰防止Test**——"Risk"を含むが
Allowlist外のTaxonomy名からのBUSINESS_RISKを明示的に拒否確認)、
Direction Pass-Through(literal DECREASE・UNSPECIFIED)、Causal
Granularity(2 Candidate、同一EvidenceSpan Instance)、Long-Input
(In-Budget成功・Over-Budget Skip・Chunking不在確認)、Prompt
Injection Isolation(渡されるKeyの完全一致確認、禁止Field出力の
拒否確認)、SemanticClaimCandidate自体のConstructor Invariant
(非EvidenceSpan型拒否・Claim ID等Attribute不在)をいずれも
Deterministic Fake Model(`_RecordingFakeModel`、実LLM/Vendor SDK
接続なし)で固定した。実装過程で1件のTest不備を発見・修正:
構造的Tampering Testで`char_start`のみを変更していたため、
`EvidenceSpan.__post_init__()`自身のLength Invariantに
Construction時点で先に抵触していた(Revalidation Gateまで
到達しない誤ったTestになっていた)。`char_start`/`char_end`を
両方ずらすことで`EvidenceSpan`自体の内部整合性は保ちつつ、
現在のDocumentとの構造的不一致を`revalidate_evidence_span()`
Levelで検知させる形に修正した。

### Quality Gates(このRoundで実施、Targeted Only)

- `ruff check` / `ruff format --check`
  (`lib/disclosures/candidate_extraction.py`・
  `lib/disclosures/semantic_claims.py`・
  `13_tests/test_candidate_extraction.py`のみ): All Pass。
- `mypy`(`lib/disclosures/candidate_extraction.py`のみ): Success, no
  issues found in 1 source file。
- `mypy`(Test file): D0102.2から継続する既知環境問題
  (`numpy/__init__.pyi`のPython 3.12構文)によりBlocked、本Roundの
  Scope外(このRoundのProduction Moduleとは無関係のPre-existing
  Environment Limitation)。
- Targeted Pytest(`13_tests/test_candidate_extraction.py`):
  **48 passed**。
- Regression確認(`13_tests/test_disclosures_normalization.py`+
  `13_tests/test_disclosures_semantic_claims.py`): 3ファイル合計
  **120 passed**(既存Testに無変化・無退行)。
- Full Repository Suite/H0001/Repository全体mypyはいずれも実行して
  いない。

### Toyota S100UP32 Read-Only Structural Acceptance(Gitignored Raw
File、Commit対象外、Deterministic Fake Modelのみ・実LLM不使用)

MD&A(`jpcrp_cor:ManagementAnalysisOfFinancialPositionOperatingResults
AndCashFlowsTextBlock`)・BusinessRisks
(`jpcrp_cor:BusinessRisksTextBlock`)の2 TextBlockのみを選択して実行:

- SELECTED_TEXTBLOCK_COUNT = 2
- MODEL_CALL_COUNT = 2(選択した2 TextBlockに対して各1回、Fake Model
  経由)
- EXTRACTION_SUCCESS_COUNT = 2/2
- TOTAL_CANDIDATE_COUNT = 2
- CANDIDATES_BOUND_TO_SAME_EVIDENCE_SPAN_INSTANCE_COUNT = 2/2(各
  Candidateが渡した`EvidenceSpan` Instanceへ`is`比較で一致)
- MDA_CALLED = True / RISK_CALLED = True

抽出したToyota本文Textはこの記録・Repositoryいずれにも一切含めていない
(件数・Boolean結果のみ)。実LLM/Vendor SDKへの接続は一切行っていない。

### 明示的な未実装確認

`FAITHFULNESS_CHECKER_IMPLEMENTED = NO`(PROPOSITION_IDENTITY/
SUBJECT-ATTRIBUTION/SCOPE/CAUSAL_STRENGTH/CERTAINTY_AND_COMMITMENT/
TEMPORAL_SCOPE/QUANTITY/NEGATIONのいずれも未実装、D0102.4は別Round)。
`SemanticClaim`への昇格(`build_semantic_claim()`呼び出し)は本Round
未実装。`AUTOMATION_READINESS = NOT_READY`(変更なし)。`H0001`は
実行していない。

### Adversarial Self-Check(Commit前)

`model.extract(...)`の実呼び出し箇所はModule内1箇所
(`extract_candidates()`内部)のみであることをGrepで確認した。
`str.find()`/`str.index()`・Substring Heuristic
(`"Risk" in taxonomy_element_name`相当)・禁止Field値の`dict.get()`
によるSilent黙殺のいずれも**ABSENT**(Grep + Code Reviewで確認)。
Model Providerは本Round `CandidateExtractionModel` Protocol経由で
Caller注入のままであり、本Moduleは実Vendor SDKに一切依存しない。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/lib/disclosures/candidate_extraction.py`
(新設)・`Japanese_Equity_Lab/13_tests/test_candidate_extraction.py`
(新設)・`Japanese_Equity_Lab/lib/disclosures/semantic_claims.py`
(`_validate_claim_text`→`validate_claim_text`公開化のみ)・この
DECISIONS.md追記をCommit対象とする。Normalization Semantics
(D0101.1)・Evidence Core・Peer・Valuation・ResearchArtifact・
Expected Return・Decision・Portfolio・`.claude/hooks/*`・H0001は
いずれも無変更。Automation/Orchestrator Codeは追加していない。次
Round(未着手)はFaithfulness Verification(D0102.4)。

## D0102.3.2 — Candidate Extraction Boundary Hardening(Codex Adversarial Audit F01-F04 Closure)

D0102.3.1実装に対するCodex Adversarial Auditが返した
`FINAL_VERDICT = NEEDS_FIX`(F01 HIGH・F02 MEDIUM・F03/F04 LOW)を、
Architectureを変更せず1 Roundで全件Closeした。Faithfulness
Verification(D0102.4)は引き続き着手していない。

### D0102.3.1-F01(HIGH)= CLOSED — Candidate-Local Claim-Text検証のException Leak

Root Cause: `SemanticClaimCandidate.__post_init__()`が
`validate_claim_text()`をそのまま呼んでいたため、空・空白のみ・
制御文字を含むModel出力Textに対して`lib.disclosures.semantic_claims.
SemanticClaimSchemaError`が`_validate_and_build_candidates()`の
`except CandidateExtractionSchemaError:`をすり抜けてCaller側へ
Uncaught Exceptionとして漏れていた。

Fix: `validate_claim_text()`自体のSemantics/Error型は変更せず、
`SemanticClaimCandidate.__post_init__()`内の1箇所(Narrow Boundary)で
`SemanticClaimSchemaError`を`CandidateExtractionSchemaError`へ変換
する形にした。これにより`_validate_and_build_candidates()`側の
既存`except CandidateExtractionSchemaError:`が変更なしでそのまま
機能し、Candidate-LocalなSkip(`rejected_candidate_count`計上・
Response継続処理)として扱われるようになった。Model出力由来の空/
空白のみ/制御文字Textは`MODEL_ERROR`にもWhole-Response Rejectにも
分類しない(Value-Level Violationとして一貫してCandidate-Local
Skip)。

Tests(A-E、いずれも`model.call_count == 1`を確認、Model呼び出し
「後」に判明する失敗であることを明示): 空Text単独→NO_CANDIDATES、
空白のみText単独→NO_CANDIDATES、制御文字Text単独→NO_CANDIDATES、
有効1件+空Text1件→SUCCESS(1件、rejected_candidate_count=1)、
全件不正→NO_CANDIDATES(rejected_candidate_count=2)。

### D0102.3.1-F02(MEDIUM)= CLOSED — Mixed-Type Dict Key Crash

Root Cause: `_validate_and_build_candidates()`のDiagnostic生成
(`sorted(raw_response.keys())`等)が、Model出力Dictの全Keyがstrで
あることを事前確認せずに実行されていた。`{"candidates": [], 1: "x"}`
のようなMalformed Responseで`sorted()`がint/str混在Listに対して
`TypeError`を送出し、これもTyped Result Contractをすり抜ける経路
だった。

Fix: 新設Helper`_is_string_keyed_dict()`で、Top-level Response Dict・
各Candidate Dictそれぞれについて「`sorted()`等のKey比較を行う前に」
全Keyがstrであることを`isinstance`のみで確認するGateを追加した。
非文字列Keyを検出した場合は即座に`MODEL_CONTRACT_VIOLATION`を返し、
Malformed Payload自体を再Serializeした診断文字列は生成しない(§8
Diagnostic Safety、`sorted(mixed_keys)`/巨大Nested Responseの生Repr
はいずれも回避)。

Tests: Top-level混在Key・Candidate Dict内混在Key・Candidate Dictが
非文字列Keyのみで構成、いずれも`MODEL_CONTRACT_VIOLATION`。加えて
上記3ケースを1 Testでまとめて実行し、`TypeError`が一切Uncaughtで
伝播しないことを明示的に確認した。

### D0102.3.1-F03(LOW)= CLOSED — max_source_chars厳格Runtime検証

Fix: `extract_candidates()`冒頭(Revalidation/Model呼び出しより前)に
`type(max_source_chars) is not int or max_source_chars <= 0`を追加
した。`bool`は`int`のSubclassだが`type(True) is bool`(`is int`ではない)
であるため、`isinstance(x, int)`ではなく`type(x) is int`による厳密
一致のみを用いることで`True`/`False`も構造的に排除される
(`isinstance(True, int) == True`という既知の落とし穴を回避)。違反時は
`CandidateExtractionSchemaError`をModel呼び出し前にRaiseする
(Model呼び出し回数は常に0)。

Tests: `0`/`-1`/`True`/`False`/`"10"`(str)/`10.0`(float)いずれも
Error・Model呼び出し0回。`max_source_chars`と厳密に同じ長さの
Source Textは許可(Model呼び出し発生)、`+1`超過は
`TOO_LONG_FOR_EXTRACTION`(Model呼び出し0回)という既存の境界値挙動を
維持したまま確認した。

### D0102.3.1-F04(LOW)= CLOSED — SemanticClaimCandidate Constructor Hardening

Fix: `__post_init__()`に`isinstance(self.claim_type, SemanticClaimType)`
/`isinstance(self.direction, ClaimDirection)`のRuntime型検証を追加
した(Type Hintのみに依存せず、直接構築時のInvalid Runtime型を
構造的に拒否する)。`extraction_version`/`schema_version`は「非空」
だけでなく「str型であること」も検証するように強化した。

Provenance Decision: `extract_candidates()`(実Production Factory)は
成功する全Candidateに対して例外なく`AiDerivedProvenance`を構築・
付与しており(D0102.3.1実装済み、`generated_at`はModel自己申告では
なくModule側`datetime.now(UTC)`で確定)、`None`のまま`SemanticClaim
Candidate`が生成される設計上の経路は存在しない。D0102.4が本
Dataclassの上に構築される前に不整合Stateを排除するため、`extraction_
provenance: AiDerivedProvenance | None = None`を`extraction_
provenance: AiDerivedProvenance`(Default無し、Mandatory)へ変更し、
`isinstance`によるRuntime検証も追加した。

Tests: 不正`claim_type`Runtime型(str)・不正`direction`Runtime型
(str)・非`EvidenceSpan`(dict)・空`extraction_version`・空`schema_
version`・`extraction_provenance=None`、いずれもReject確認。加えて
正常な直接構築1件が引き続き成功することも確認した。

### WHOLE_RESPONSE_FATAL vs CANDIDATE_LOCAL Contract(明文化)

Module Docstringへ確定Contractとして追記した:

**WHOLE_RESPONSE_FATAL**: Top-level構造不正(dict以外・許可Key以外・
非文字列Key)・`candidates`がlist以外/上限超過・Candidate Dictの
非文字列Key・禁止Field混入・Candidate Dict許可Key集合との不一致・
BUSINESS_RISK Hard Constraint違反。

**CANDIDATE_LOCAL**: `claim_type`/`direction`の不正Enum文字列値・
`normalized_claim_text`のValidation失敗(空/空白のみ/制御文字)・
文字数超過・Field値の型不正。

この分類自体はD0102.3.1から実質変更していない(F01/F02はいずれも
「既存の意図した分類を、実装の穴によって破っていたケース」を閉じた
ものであり、分類の定義自体を拡張・変更してはいない)。

### Model Error Sanitization(§18、実施)

`extract_candidates()`のModel呼び出し失敗時、`reason`へ`str(exc)`
(Vendor SDKの生Exception文言、Credential/Token/内部URL等を含み得る)
を直接埋め込んでいた既存実装を、`f"model raised {type(exc).__name__}"`
(Exception種別名のみ)へ変更した。デバッグに必要な詳細はCaller側の
Logging(本Module外)に委ねる方針とし、本Module自身は生Exception内容を
一切保持・返却しない。Trivialな変更のため本Roundで実施し、Deferしな
かった。

### Tests(D0102.3.2で新設、25 Test関数)

F01(5)・F02(4)・F03(9、`parametrize`6 + 境界値2 + 既存2の一部)・
F04(7)・Candidate-Local Partial Success順序安定性確認(1、候補A/B/C
のうちBのみ不正Textの場合にA・Cがこの順序で残ることを確認)を追加。
既存TestのうちDirect Construction 2件は`extraction_provenance`
Mandatory化に伴い呼び出しを更新した(Test自体の意図は無変更)。

### Quality Gates(このRoundで実施、Targeted Only)

- `ruff check` / `ruff format --check`
  (`lib/disclosures/candidate_extraction.py`・
  `13_tests/test_candidate_extraction.py`のみ): All Pass。
- `mypy`(`lib/disclosures/candidate_extraction.py`のみ、`--strict`
  でも確認): Success, no issues found in 1 source file。
- Targeted Pytest(`13_tests/test_candidate_extraction.py`):
  **73 passed**(D0102.3.1の48 + D0102.3.2新設25)。
- Regression確認(`13_tests/test_disclosures_normalization.py`+
  `13_tests/test_disclosures_semantic_claims.py`+`13_tests/test_
  candidate_extraction.py`): 3ファイル合計**145 passed**(既存Test
  に無変化・無退行)。
- Full Repository Suite/H0001/Repository全体mypyはいずれも実行して
  いない。

### Toyota S100UP32 Read-Only Structural Acceptance(再実行、Gitignored
Raw File、Commit対象外、Deterministic Fake Modelのみ・実LLM不使用)

D0102.3.1と同一Script・同一2 TextBlock選択(MD&A/BusinessRisks)で
再実行し、Hardening後も同じ結果であることを確認した:

- SELECTED_TEXTBLOCK_COUNT = 2 / MODEL_CALL_COUNT = 2 /
  EXTRACTION_SUCCESS_COUNT = 2/2 /
  CANDIDATES_BOUND_TO_SAME_EVIDENCE_SPAN_INSTANCE_COUNT = 2/2
- MDA_CALLED = True / RISK_CALLED = True

抽出したToyota本文Textはこの記録・Repositoryいずれにも一切含めていない。

### 明示的な未実装確認

`FAITHFULNESS_CHECKER_IMPLEMENTED = NO`(変更なし)。
`AUTOMATION_READINESS = NOT_READY`(変更なし)。`H0001`は実行して
いない。

### Adversarial Self-Check(Commit前)

`model.extract(...)`の実呼び出し箇所は引き続きModule内1箇所
(`extract_candidates()`内部)のみであることをGrepで再確認した。
`sorted()`呼び出し3箇所(Top-level Key・禁止Field・Candidate Key)は
いずれも`_is_string_keyed_dict()`Gateの通過後にのみ到達することを
確認した。`SemanticClaimSchemaError`のCatch箇所は2箇所のみ
(`SemanticClaimCandidate.__post_init__()`内のNarrow Boundary変換・
`extract_candidates()`内のRevalidation Exception処理、D0102.3.1から
変更なし)であり、それ以外に`lib.disclosures.semantic_claims`固有の
例外がModule外へ伝播する経路が無いことを確認した。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/lib/disclosures/candidate_extraction.py`
(Hardening)・`Japanese_Equity_Lab/13_tests/test_candidate_
extraction.py`(F01-F04 Regression Test追加)・このDECISIONS.md
追記をCommit対象とする。`semantic_claims.py`は本Round無変更(§1の
「Prefer no further change there」指示通り)。Normalization
Semantics・Evidence Core・Peer・Valuation・ResearchArtifact・
Expected Return・Decision・Portfolio・`.claude/hooks/*`・H0001は
いずれも無変更。Automation/Orchestrator Codeは追加していない。次
Round(未着手)はFaithfulness Verification(D0102.4)。

## JQS-STD-01 — J-Quants Standard Capability Re-Probe(Read-Only Live Audit、本番Code変更なし)

### 背景

前Round(JQS-STD-01A、未Commit)は、「J-QuantsをLightからStandardへ
Upgradeした」という前提のもとClean-up実行を指示されたが、その前提を
裏付けるAudit記録がRepository内(DECISIONS.md・git history・
Repository内Doc)のどこにも存在しないことを確認したためSTOPした。
本Roundはその欠落していたAudit自体を実施し、結果をここに記録する。

**このSession自身のEgressについての訂正**: `lib/data_sources/base.py`
`lib/data_sources/jquants.py`の既存Docstringは「このSessionは
J-Quants公式ドキュメント・APIへのEgressが一切できない」と記述して
いるが(D0031時点の記録)、本Roundで`api.jquants.com`への実HTTP
Requestが成功することを確認した(後述、`curl`によるUnauthenticated
Requestで403、認証込みRequestで200)。この制約記述は少なくとも現在の
Session環境については古い(Historical Recordとしては訂正しない、
D0031自体の記述はそのSession当時の観測として正しい可能性がある)。

### 手法(Safety)

- 既存`.env`の`JQUANTS_API_KEY`を読み込み、`requests`で直接HTTP GET
  したのみ(`lib/`のAdapter Codeは一切変更していない)。
- 全RequestでThrottle 1.1秒/回を挟んだ(既存Adapterの
  `_RATE_LIMIT_INTERVAL_SEC=1.05秒`と同水準)。
- 日付境界確認は狭いWindow(1週間以内)のみ、全件Pagination追跡は
  行っていない(Bulk Downloadなし)。
- APIキー・Raw Payload全文はこの記録・Repositoryいずれにも含めない
  (Status Code・Field名・件数・日付境界のみ記録)。
- H0001・Backtest・Production Code変更は一切行っていない。

### 実効History境界(CONFIRMED、複数独立Endpointで一致)

`GET /v2/equities/bars/daily`(code=7203)へ古い日付を指定すると、
APIが自らこう返す:

```
{"message": "Your subscription covers the following dates: 2016-09-08 ~ . ..."}
```

`from=2016-09-07`は同じ400 Errorを返し、`from=2016-09-08`は
200で該当日1件を返すことをExact Dateで確認した。同じ境界
(2016-09-08)を`GET /v2/indices/bars/daily/topix`でも独立に確認した
(2016-09-01〜09-10のWindowで09-08以降のみ200)。`GET /v2/equities/
investor-types`をParam無しで呼んだ場合の最古Recordの`PubDate`も
`2016-09-08`で一致した。`GET /v2/fins/summary`(code=7203)は
Pagination無しで41件返り、最古`DiscDate=2016-11-08`・最新
`DiscDate=2026-08-04`(旧Light Planでの観測はD0043時点で20件・
2021-11-04〜2026-08-04だったため、History Windowが拡大している)。

結論: **現在の契約の実効History境界は2016-09-08(Price/Index系)**。
旧`LIGHT_PLAN_ASSUMED`策定時に参照されていた2021-08-28という数字とは
明確に異なる(旧数字自体がD0048時点でUser申告・未検証だった点に留意、
両者は「別時点の別契約状態」であり、旧記録を誤りとして書き換える
必要はない)。

### Positioning系Endpoint(CONFIRMED_AVAILABLE、5件)

`lib/positioning/catalog.py`の既存4候補はSEARCH-SNIPPET-DERIVED
(未検証)なEndpoint Path推測を含んでいたが、実際にProbeした結果、
**推測Pathの大半は誤りで、実Pathは異なっていた**:

| 用途 | catalog.py旧推測Path | 実際に200を返したPath | 状態 |
|---|---|---|---|
| 週次信用取引残高 | `/v2/markets/weekly_margin_interest` | `/v2/markets/margin-interest` | 旧推測は403「Endpoint自体が存在しない」、実Pathで200確認 |
| 日次信用取引残高高水準銘柄(Alert) | (catalog未記載) | `/v2/markets/margin-alert`(`code`必須) | 200確認(対象銘柄・期間ではAlert 0件、Endpoint自体は疎通確認済み) |
| 業種別空売り比率 | `/v2/markets/short-ratio` | `/v2/markets/short-ratio`(`date`または`s33`必須) | Path自体は旧推測通り、200確認 |
| 個別銘柄空売り残高報告 | `/v2/markets/short-sale-report`または`/v2/markets/short_selling_positions`(2候補で矛盾) | `/v2/markets/short-sale-report` | 前者が正、後者は403「Endpoint自体が存在しない」 |
| 投資部門別売買状況(投資家別売買) | `/v2/markets/trades_spec` | `/v2/equities/investor-types` | 旧推測は403「Endpoint自体が存在しない」、実Pathで200確認(最古PubDate=2016-09-08) |

**未確認のまま残る点(重要、ここでUnknownをFalseにしない)**: 上記は
いずれも「Endpointが200を返す・最小限のField名が見える」ことのみ
確認した。Publication Lag(観測期間終了から実際にAPIで見えるまでの
遅延)・Revision表現・Wire Schema全Field・PIT安全な`available_at`
導出方法は一切確認していない。`VALIDATION_STATUS`はいずれも引き続き
`PENDING`(Adapter未実装、本Roundでは実装しない、下記§参照)。

### 引き続きAccess不可・未確認のDataset

**CONFIRMED_PLAN_GATED(Endpoint自体は存在するが403で明示的に
Subscription外と返る、3件)**:

- `GET /v2/fins/details`(詳細財務諸表BS/PL/CF推測Path):
  `{"message": "This API is not available on your subscription. ..."}`
  → `/v2/fins/summary`(Financial Summary、決算短信サマリ)とは別に
  詳細BS/PL/CFのEndpoint自体は存在するが、現在の契約では利用不可と
  API自身が明示。**EDINETへの依存はこのRoundで解消されない**
  (§EDINET Impact参照)。
- `GET /v2/fins/dividend`(配当推測Path): 同上、Endpoint自体は存在
  するが契約外。
- `GET /v2/markets/breakdown`(取引内訳推測Path): 同上。

**UNCONFIRMED(Path推測自体が誤りの可能性が高く、Endpointの存在
そのものが未確認、Guess違いとPlan制限を区別できていない)**:

- 先物OHLC(`/v2/derivatives/bars/daily`等、複数Path推測いずれも
  403「Endpoint自体が存在しない」)
- 一般Option OHLC・日経225 Option(`/v2/derivatives/options/*`
  `/v2/indices/options/*`、いずれも同上)
- 前場(Morning Session)株価(`/v2/equities/bars/daily/morning`は
  403「存在しない」、既存Endpointへの`session=morning`Query
  Parameter付与は200だがEmpty配列で解釈確定できず)

これらは「利用不可」と断定せず`UNKNOWN`のまま記録する(公式Doc
site(`jpx.gitbook.io`)はJS描画のためWebFetchで内容取得できず、
正しいPath名を裏付ける一次資料に到達できていない)。

### Financial Summary vs 詳細BS/PL/CFの区別(CONFIRMED)

`/v2/fins/summary`(引き続き200・41件に拡大)と`/v2/fins/details`
(403・契約外)は明確に別Endpointであり、現在の契約でも詳細BS/PL/CF
そのものは取得できないことをAPI自身のResponseで確認した。

### EDINET Impact

**変化なし、EDINETは引き続き必要**。詳細BS/PL/CF・配当の少なくとも
一部はStandard Planでも直接取得できないことを本Roundで確認した
(上記CONFIRMED_PLAN_GATED)。J-Quants Standard化は「詳細財務諸表の
取得元をEDINETからJ-Quantsへ置き換えられる」ことを意味しない。

### Historical Valuation Impact

本Roundは`historical_context_builder.py`・Valuation Model・PIT Anchor
Logicのいずれも読んでも変更してもいない。Price/TOPIX/Financial
SummaryのHistory Windowが2016-09-08まで拡大したことは「入力として
使えるHistoryが増えた」事実のみであり、Builder自体のRoic/Semantics
変更を要求するものではないと考えるが、これはHistorical Valuation側の
Roundで別途判断されるべきであり、本Roundでは判断しない。

### Positioning Opportunities

上記5 Endpointが実際に200を返すことが確認できたため、`lib/
positioning/catalog.py`の4候補記述(Endpoint Path・Cost/Plan
Dependency欄)は現在の記述内容が古い。ただし本Roundでは`catalog.py`
を含む一切のTracked Code/Docを変更しない(§Scope参照)。次のCleanup
Round(JQS-STD-01A相当)でPath・Cost/Plan Dependency欄の記述更新を
行うことを想定する。Adapter実装・Normalizer・EvidenceRecord化は
このRoundでも次Roundでも行わない(PENDING継続)。

### Repository内の古いLight-era記述(識別のみ、変更なし)

- `lib/data_sources/base.py`の`LIGHT_PLAN_ASSUMED.general_indices=
  False`は、本Roundで`/v2/indices/bars/daily`(code=0000)が200を
  返すことを確認したため古い。
- `lib/data_sources/jquants.py`のClass Docstring
  「現在の契約プランはLight(ユーザー申告)」は古い。
- `lib/data_sources/base.py`/`jquants.py`の「このSessionは外部API・
  公式ドキュメントへの疎通が一切できない」は、少なくとも
  `api.jquants.com`への疎通については本Roundで反証された。
- `lib/positioning/catalog.py`の4Dataset記述(Endpoint Path・Cost/
  Plan Dependency)は上表の通り実態と異なる。
- `VALIDATION_BACKLOG.md`のJ-Quants Positioning関連項目
  (`weekly_margin_interest`・`trades_spec`等)はEndpoint存在自体の
  疑問は解消されたが、Publication Lag/Revision Semantics/PIT
  安全性は未解決のまま。

上記はいずれも本Roundでは**変更しない**(§Scope: 変更許可Fileは
本DECISIONS.mdエントリ追記のみ)。

### Production Code変更・Commit対象

`Japanese_Equity_Lab/DECISIONS.md`(本追記)のみ。`lib/`・`scripts/`・
`13_tests/`・`lib/positioning/catalog.py`・`VALIDATION_BACKLOG.md`は
いずれも無変更。H0001は実行していない。

## JQS-STD-01A — Stale Light Capability Surfaceの削除 + Current Metadata Rebaseline

### 背景

JQS-STD-01(直前のEntry、2026-09-08)がRepository-Grounded Basisを確立した
ことを受け、旧Light-era Runtime Surfaceを削除し、Positioning Catalog等の
Current-State Metadataを実測値へRebaseした。本番挙動(Adapter実装状況・
EDINET依存・Historical Valuation)は変更していない。

### DataSourceCapabilities / LIGHT_PLAN_ASSUMEDの削除、及び発見した実際の依存関係

当初の想定(`.capabilities`プロパティは無consumerのDead Surface)は誤り
だった。Consumer再調査の結果、`lib.sources.providers.MarketDataProvider`
(`@runtime_checkable` Protocol、Phase3D/D0040)が`capabilities`属性の存在を
`isinstance()`で構造的に要求しており、`13_tests/test_source_providers.py`の
`test_jquants_adapter_satisfies_market_data_provider_without_modification`
等2件がこれに依存していた(`runtime_checkable` Protocolは属性の型までは
検査せず存在のみ検査するため、当初は問題が顕在化していなかった)。

このためユーザー判断を仰ぎ、「既存の`ProviderCapabilities`/`DataCapability`
設計(Phase3D/D0040)へ移行する」方針を採用した(新しいCapability抽象は導入
しない、Subscription Plan Enum・Plan名分岐も導入しない、という制約を維持):

- `lib/data_sources/base.py`: `DataSourceCapabilities`Dataclass・
  `LIGHT_PLAN_ASSUMED`定数を削除。`DataSourceAdapter` Protocolから
  `capabilities`要件を削除(このProtocol自体は`@runtime_checkable`ではなく
  isinstanceで検査されたことが無いため、実質的な契約は元々
  `MarketDataProvider`側にあった)。
- `lib/data_sources/jquants.py`・`fixture.py`・`local_snapshot.py`:
  `.capabilities`プロパティの戻り値を`lib.sources.providers.
  ProviderCapabilities`(`provider_name`/`capabilities: frozenset[
  DataCapability]`/`authority_class`/`notes`)へ変更。3 Adapterとも
  `DataCapability.MARKET_PRICE`を申告する。Authority ClassはJQuants/
  LocalSnapshotは`PRIMARY_OFFICIAL`(実データ由来)、Fixtureのみ
  `USER_SUPPLIED`(合成Test Data)とし、実際の性質を偽装しない。
  `base.py`が`lib.sources.providers`をImportする形にはしていない
  (Circular Import: `providers.py`は既に`lib.data_sources.base`から
  `RawFetchResult`をImportしているため、逆方向Importは循環になる。
  実際に`python -c "import lib.data_sources.base; ..."`で無事Import
  できることを確認済み)。
- `13_tests/test_data_sources.py`・`test_local_snapshot.py`: 旧
  `.capabilities.daily_prices`等Field-Level Assertionを削除し、
  `DataCapability.MARKET_PRICE in adapter.capabilities.capabilities`・
  `provider_name`の新Assertionへ置き換えた(Dead-Codeテストの単純削除では
  なく、実装が変わったことに対応する意味のあるCoverageとして残した)。

Targeted Test(`test_data_sources.py`・`test_local_snapshot.py`・
`test_source_providers.py`・`test_positioning_catalog.py`・
`test_pipeline_integration.py`・`test_pit_as_of_adjustment.py`・
`test_phase5_v1_1_real_data_script.py`、計64件)は全てPass。Targeted
Ruff Check/Format Checkも全てPass。Targeted Mypyは変更した`lib/`配下5
FileでSuccess(該当Test File経由でmypy実行するとNumpy Stub側の既知の
環境Issue [`numpy/__init__.pyi`がPython 3.12構文を使用、`pyproject.toml`
の`mypy.python_version=3.11`と非互換] が出るが、これは変更前のOriginal
Fileでも同一に再現することをgit stashで確認済みの既存Issueであり、本
Roundの変更が原因ではない)。

### Runtime Light Warningの削除

`scripts/jquants_lab_pipeline.py`の`run_pipeline()`内、`source == "jquants"`
実行時に印字していた「現在の契約プランはLightと申告されています…」という
Print文を削除した。「Standard plan active.」等への置き換えは行っていない
(契約プランをHardcodeしない方針)。冒頭Docstringの「クラウドのセッション
からは外部API・公式ドキュメントへ接続できないことがある」という記述も、
JQS-STD-01でこのSession環境自身から`api.jquants.com`への疎通を確認できた
ことを踏まえて更新した(「常に接続できない」という誤った含意を除去しつつ、
環境依存で接続できない場合に備えたLocal実行手順自体は維持)。

### Current-State Documentation修正

以下のFileで、CURRENT Runtime Stateを記述している箇所のみ修正した(過去の
DECISIONS Entry・D0025/D0031/D0033/D0039/D0043/D0048/D0062/D0064/D0065等の
Historical Recordは一切書き換えていない):

- `lib/data_sources/base.py`・`jquants.py`・`local_snapshot.py`:
  「このSessionは外部API・公式ドキュメントへの疎通が一切できない」という
  記述を削除・訂正(JQS-STD-01で反証済み)。`jquants.py`の「現在の契約
  プランはLight」記述も削除。
- `RESEARCH_RULES.md`: J-Quants Local Snapshot節のEgress記述・Capability
  記述を訂正。
- `LOCAL_DATA_FETCH_GUIDE.md`: 冒頭の「一切疎通できない」記述、Light Plan
  記述を訂正(Local実行手順自体は環境依存のFallbackとして維持)。
- `PHASE5_V1_LOCAL_VALIDATION_GUIDE.md`: 冒頭のEgress記述を訂正。過去の
  Real Data Validation観測Table(D0065、Light Plan時点で約5年境界を観測)は
  書き換えず、「この観測は過去のものであり、現在はJQS-STD-01で解消済み」
  という追記のみ行った。
- `DATA_SOURCE_ARCHITECTURE.md`: J-QuantsのCost/Plan dependency行から
  「Light Plan(ユーザー申告)」記述を削除し、契約プラン名を断定しない形へ
  修正、JQS-STD-01への参照を追加(Rate Limit数値60req/分自体は今回再検証
  していないためそのまま維持、TDnet Add-on行の「Lightプラン以上」は
  Standardでも成立する記述のため変更不要と判断し触っていない)。
- `lib/sources/providers.py`: `ProviderCapabilities`のDocstringが参照して
  いた削除済み`DataSourceCapabilities`への言及を、削除の経緯説明へ更新。

`EVIDENCE_MODEL.md`・`RESEARCH_RULES.md`の`AvailabilitySemantics`説明中の
「J-Quants Light経由では18:00に」という記述、および`RESEARCH_RULES.md`
「J-Quants Light Planでの既知の未確認事項(Phase3C、D0038/D0039)」節は、
Phase3C当時の具体的な観測・説明用の例示であり、修正しなかった
(HISTORICAL_REFERENCE/LEGITIMATE_REFERENCEと分類、書き換え不要)。
`TDNET_SOURCE_ONBOARDING.md`のLight Plan言及もTDnet Add-onの最低必要
Tierの記述であり、Standardでも成立するため変更不要(TDnetはScope外)。

### Positioning Catalog Rebaseline

`lib/positioning/catalog.py`の5 Descriptor(旧4件+新規1件)をJQS-STD-01の
実測Endpoint Pathへ更新した。実装状況は全て引き続き`NOT_IMPLEMENTED`
(Adapter・Normalizer・EvidenceRecord化はいずれも本Roundでも実施しない)。
Descriptor Schema自体(`DatasetDescriptor`)は変更せず、確認状況は
`known_limitations`/`cost_or_plan_dependency`/`notes`の自由記述Fieldへ
`ENDPOINT_CONFIRMED`/`IMPLEMENTATION_PENDING`/`PIT_PENDING`という文言で
記録した(新しいStatus Enumは追加していない):

| dataset_id | 対象 | 旧推測Path(誤り) | JQS-STD-01確認Path |
|---|---|---|---|
| `jquants_weekly_margin_interest` | 銘柄別信用取引週末残高 | `/v2/markets/weekly_margin_interest`(403) | `/v2/markets/margin-interest` |
| `jquants_margin_alert`(新規) | 日々公表銘柄・信用取引残高高水準Alert | (旧Catalogに候補記述無し) | `/v2/markets/margin-alert` |
| `jquants_short_ratio` | 業種別空売り比率 | (Path自体は旧記述通り) | `/v2/markets/short-ratio` |
| `jquants_short_sale_report` | 個別銘柄空売り残高報告 | `/markets/short_selling_positions`(403、競合候補として誤って併記) | `/v2/markets/short-sale-report` |
| `jquants_investor_type_trading`(旧`jquants_trades_spec`から改称) | 投資部門別売買状況 | `/v2/markets/trades_spec`(403) | `/v2/equities/investor-types` |

`build_jquants_trades_spec_dataset_descriptor()`/`dataset_id=
"jquants_trades_spec"`は`build_jquants_investor_type_trading_dataset_
descriptor()`/`"jquants_investor_type_trading"`へ改称した(旧Pathが実際
には存在しない誤りだったため、概念自体を実在Endpointへ差し替える改称と
判断、単なるPath修正では済まないケースと整理した)。`13_tests/
test_positioning_catalog.py`を新規5件構成(旧4件+`margin_alert`)へ更新し、
登録件数Assertionを5→6件へ修正。7 Test全てPass。

`POSITIONING_ARCHITECTURE.md`のSource候補Tableも同じ内容へ更新した。

### VALIDATION_BACKLOG更新

項目#5〜#8(旧4候補)のStatus・阻害要因を「Endpoint Path未確認」から
「Endpoint PathはJQS-STD-01でENDPOINT_CONFIRMED、残りはPublication
Lag/Revision表現/PIT安全なavailable_at導出方法が未確認」へ更新した。
新規`jquants_margin_alert`を項目#34として追加(既存番号は他Fileから多数
参照されているため`renumbering`は行わず、末尾に追加する形にした)。
Publication Lag/Revision/Wire Schema/PIT-Pendingという共通の残Issueを
個別Endpoint発見Taskとして維持する代わりに、`STANDARD_POSITIONING_
SOURCE_ONBOARDING`という1つの将来Work Itemへ集約する参照行を追加した
(項目番号無しの集約行として追加、既存番号体系を壊さない)。Publication
Lag・Revision Semantics・PIT-Safe available_atは未解決のまま維持し、
解決済みとはマークしていない。

### 自己監査(§14相当)

`LIGHT_PLAN_ASSUMED`・`DataSourceCapabilities`・`.capabilities`の削除後
Grep結果を全件確認し、残る参照を分類した: DECISIONS.md内(D0033・
JQS-STD-01本体)はHISTORICAL_REFERENCE、`base.py`/`providers.py`の新規
Docstring内言及(削除の経緯説明)はLEGITIMATE_REFERENCEであり、
STALE_RUNTIME_REFERENCEは0件だった。

### Historical Valuation / Price-Derived Positioning / EDINET / Faithfulness

いずれも本Roundでは未変更。`historical_context_builder.py`・Valuation
Model・Corporate Action Guard・PIT Anchor Logic・Decimal計算・
Denominator Lineageは無変更。`lib/positioning/derived/price_derived.py`
は無変更(削除・弱体化していない)。EDINET関連Code・`lib/disclosures/
candidate_extraction.py`等Faithfulness関連Codeも無変更。詳細BS/PL/CF・
配当が現在の契約でも取得不可であることをJQS-STD-01で確認済みのため、
EDINETへの依存は今後も継続する。

### 明示的な未実装確認

`fetch_financial_statements`という名称(実体はFinancial Summaryであり
詳細BS/PL/CFではない)は、JQS-STD-01でMisleadingと確認済みだが、複数の
Frozen Script/Adapterに影響するため本Roundではリネームせず、Deferred
Naming Debtとして記録するのみ(widening禁止の指示通り)。Positioning
Adapter/Normalizer/EvidenceRecord化・PIT Publication Timing Logic・
Historical Acquisitionはいずれも本Roundでは実施していない。H0001は
実行していない。

## JQS-STD-02 — 7203 Historical Valuation Standard-Era Re-Measurement

### 背景

JQS-STD-01でPrice/Financial Summaryの実効History境界拡張を確認し、
JQS-STD-01Aで関連するStale Light Runtime Surfaceを削除した。本Roundは
この拡張履歴が既存のHistorical Valuation Context(Stage 3.15、D0089/
D0090)の実測Coverageをどう変えるかを測定する、測定専用のRoundである。

### Frozen Stage 3.15の扱い

`scripts/verify_stage3_15_7203_closure.py`・`01_data/raw/local_snapshot_
input/`・そのExpected値(n=30、2022-05-31〜2024-10-31、DECISIONS.md
D0089-D0093)は一切変更・再実行していない。本Roundは完全に別のRaw
Snapshot(`SNAP_JQS_STD_02_7203_*`)・別Script(`scripts/jqs_std02_7203_
historical_valuation_remeasurement.py`)による独立した測定。

### 新規取得Raw Snapshot(Immutable、`lib.snapshot.RawSnapshotStore`経由)

`lib.data_sources.jquants.JQuantsAdapter`(Live)で取得し、`RawSnapshotStore.
save()`で`01_data/raw/jquants/`(Gitignore対象、Force-Addしていない)へ
保存した。APIキーはSnapshot・Manifest・本記録いずれにも含めていない。

| snapshot_id | record_count | content_hash(sha256) |
|---|---|---|
| `SNAP_JQS_STD_02_7203_equity_bars` | 2051 | `10e5d4953a5e4e147bd99887460fc613be13379b37859db5425fc36ca7d69ad9` |
| `SNAP_JQS_STD_02_7203_trading_calendar` | 3068 | `29182c3595c48232ff7149e0d5fffcbc75896a192482d79e3ce58b963b72f31c` |
| `SNAP_JQS_STD_02_7203_financial_summary` | 41 | `ba6c339b043a43220018542a1628b1442ae8ace90d0b4d79cf384699ee43582e` |

Price/Calendar: 2016-09-08〜2025-01-31。Financial Summary: `from`/`to`は
実際には絞り込まれない(D0043/JQS-STD-01確認済み)ため2016-01-01〜
2026-12-31を指定し、実際には2016-11-08〜の41件全件が返った。

### Existing Builder再利用状況(§5、PRODUCTION_CODE_CHANGE=NO)

`lib/valuation/*`・`lib/fundamentals/*`はいずれも無変更で呼び出しのみ
行った(`build_latest_reported_fy_per()`・`build_latest_reported_fy_per_
historical_context()`・`fundamentals_as_of()`・`parse_financial_summary_
payload()`・`build_revision_histories()`)。

**発見した1件の呼び出し側課題(Production Code変更は不要と判断)**:
拡張履歴には、Toyotaの会計基準移行(旧DocType`*_Consolidated_US`が
`parse_financial_summary_payload()`の既知DocTypeパターンに一致せず
`accounting_standard=UNKNOWN`へfail closedする、既存Parserの意図した
挙動)により、実績FY EPSの`series_id`が2件に分岐していることを観測した
(`actual_eps_series_count=2`)。Frozen Stage 3.15 Harnessは単一Series
前提(`assert len(actual_eps_series_ids) == 1`)だが、これは2020-2026の
狭いWindowでは会計基準移行前のDataが含まれず問題化しなかっただけである。
本Roundの測定Scriptでは、各Anchor時点でSeries横断的に`current_period_end`
が最大のVersionを採用する選定Helperを追加した——これは
`historical_context_builder.py`自身のDocstringが明示する「Anchor選定・
EPS/Price取得はOrchestration側の責務」「複数のFY Denominator Regimeを
Historical Distributionへ混在させること自体はMetric Semantics上正しい」
という既存設計方針の範囲内であり、`lib/valuation/*`・`lib/fundamentals/*`
は1行も変更していない。

### 測定結果(旧 n=30 vs 新 n=82)

| 指標 | 旧(Frozen Stage 3.15) | 新(JQS-STD-02) |
|---|---|---|
| sample_count | 30 | 82 |
| first observation | 2022-05-31T15:00 JST | 2017-05-31T15:00 JST |
| last observation | 2024-10-31T15:00 JST | 2024-10-31T15:00 JST(不変) |
| 表現期間 | 約2.42年 | 約7.42年 |
| historical_min | 6.947860304968027545499262174 | 同一(不変) |
| historical_median | 10.23607659698874433562344686 | 10.24322267606404264701257864 |
| historical_max | 21.12887947846436730372764250 | 同一(不変) |
| current_per | 7.285347324698037929715253867 | 同一(不変、25桁以上完全一致、強いInternal Consistency Check) |
| current_percentile | 3.333333333333333333333333333% | 1.219512195121951219512195122% |
| current_minus_historical_median | -2.950729272290706405908192993 | -2.957875351366004717297324773 |
| context_status | PARTIAL | PARTIAL(不変) |
| distinct_denominator_regime_count | 3 | 8(FY2017/3〜FY2024/3) |

内訳(`attempted_anchor_count=98` = `excluded_future_anchor_count`(0) +
`unavailable_denominator_count`(8) + `corporate_action_excluded_count`
(8) + `sample_count`(82)、Builder自身のBookkeeping Checkで整合性確認済み):

- `unavailable_denominator_count=8`: 2016-09〜2017-04の8か月、FY2017/3
  実績報告(市場公表 ~2017-05)がまだ利用可能でないため除外。
- `corporate_action_excluded_count=8`: Toyotaの2021-10-01 Share Split
  (推定)関連。FY2021/3実績(period_end=2021-03-31)を分母とするAnchorの
  うちSplitを跨ぐWindowを持つものが`has_share_basis_action_in_window()`
  Guardにより除外され、FY2021/3 Regimeは本来12件に達しうるところ4件に
  留まった(Guardを緩めていない、Raw/Adjusted Price混在防止が正しく機能)。

### Rejected Observations(§10/§11)

- Corporate Action Rejection: 上記8件(FY2021/3 Regime、2021-10-01 Split
  推定要因)。
- `duplicate_period_vintages_observed = true`: PL系Metric(sales/
  operating_profit/net_profit/ordinary_profit/eps)の少なくとも1つの
  Seriesで、同一series_idに複数Versionが存在することを実測した(拡張
  履歴で新たに可視化、狭いWindowでは出現しなかった)。
- `revision_relationship_resolved = false`: `build_revision_histories()`
  は設計上常に`supersedes_version_id=None`(「関係不明」として保持、
  D0043)。これは既存設計通りであり、本Roundで新たに発見した欠陥ではない。

### Coverage Classification(§9)

`lib.valuation.model.HistoricalContextStatus`のDocstringに、v1 Builderは
`PARTIAL`のみを生成し`SUPPORTED`昇格基準は「このStageでは未定義・未実装」
と既に明記されている(D0079/D0087/D0088から継続)。したがって
`COVERAGE_CLASSIFICATION_RULE_MISSING = NO`(既存Ruleをそのまま適用)。
`OLD_COVERAGE_STATUS = PARTIAL`、`NEW_COVERAGE_STATUS = PARTIAL`
(Sample数が2.7倍になってもRule通りPARTIALのまま、これは異常ではない)。

### Bottleneck Re-Measurement(§15)= PARTIALLY_RESOLVED

Stage 3.15 Artifactが記録していたDataGap(「Historical Contextは存在
するが約2.4年のみ」)は実測ベースで解消した(約2.4年→約7.4年、n=30→82)。
一方、`context_status`(PARTIAL/SUPPORTED)というArtifact自体の
Completeness分類は、Sample数・Window長を理由に変わる設計になっておらず
(v1 Builderの既存Docstringで明示的にDeferred)、これはStandardへの
Upgradeでは解決できない別のBottleneck(SUPPORTED昇格基準の未策定)で
ある。副次的に会計基準移行によるSeries分岐・Duplicate Period Vintageが
可視化されたが、既存Guardが正しく機能した結果であり隠れた欠陥ではない。

### Efficiency Decision(§16)= A(既存Builderをそのまま再利用、追加のValuation Code変更は不要)

`lib/valuation/*`・`lib/fundamentals/*`は無変更で拡張履歴を正しく受理
した。会計基準Series分岐への対処はOrchestration層(測定Script)の責務内
で完結した。`SUPPORTED`昇格基準の策定は別Topicであり本Round(測定のみ)
のScopeでは着手しない。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/DECISIONS.md`(本追記)・`Japanese_Equity_Lab/
12_reports/experiment/JQS_STD_02_7203_HISTORICAL_VALUATION_2026-09-08_
report.md`(新規)・`scripts/jqs_std02_7203_historical_valuation_
remeasurement.py`(新規)をCommit対象とする。新規Raw Snapshot
(`01_data/raw/jquants/SNAP_JQS_STD_02_7203_*`)はGitignore対象のため
Force-Addしていない。`lib/`・`13_tests/`・Frozen Stage 3.15 Artifact・
`01_data/raw/local_snapshot_input/`・`02_company_research/`・EDINET・
Faithfulness・Positioningはいずれも無変更。H0001(2025 Locked Test含む)
は実行していない。

## D0102.4 — Faithfulness Verification Boundary Design(設計+Adversarial Self-Audit のみ、実装なし)

### 0. 前提・Scope

`lib/disclosures/candidate_extraction.py`(D0102.3.1/D0102.3.2、Frozen)・
`lib/disclosures/semantic_claims.py`(D0102.2、Frozen)を実際に読み、
既存Symbolを列挙した上で設計した(推測でEnum値を書かない、§5要件)。
本Roundは`Japanese_Equity_Lab/DECISIONS.md`以外のいかなるFileも変更
していない。`lib/`・`scripts/`・`13_tests/`・Prompt File・SDK・実Model
呼び出しはいずれも無し。H0001は実行していない。

**Core Principle(既にD0102で確定済み、再確認のみ)**: `CANDIDATE_
GENERATION_IS_NOT_FAITHFULNESS_CERTIFICATION = TRUE`
(`candidate_extraction.py`のModule Docstringに既存)。`SemanticClaim
Candidate`は`claim_id`/`semantic_identity_key`/`FaithfulnessOutcome`
のいずれも持たず(既存Schema確認済み)、抽出に使ったModelと同一呼び出し
内でCandidateが自己証明することはない。本Roundはこの境界の**次の層**
(Candidate + EvidenceSpan → 実際にACCEPT/REJECT/REVIEW_REQUIREDを
判定するVerification Layer)を設計する。

### 1. 既存Schema確認(§5、実測)

実際に`lib/disclosures/semantic_claims.py`を読んで確認した既存Symbol:

- `SemanticClaimType`(6種、Frozen、追加禁止): `PERFORMANCE_CHANGE`・
  `PERFORMANCE_DRIVER`・`BUSINESS_RISK`・`MANAGEMENT_EXPLANATION`・
  `OUTLOOK`・`CAPITAL_ALLOCATION`。
- `ClaimDirection`: `INCREASE`/`DECREASE`/`UNSPECIFIED`。
- `FaithfulnessOutcome`(既存、3値、**新設不要**): `ACCEPT`/`REJECT`/
  `REVIEW_REQUIRED`——タスク文中の"REVIEW"はこの既存`REVIEW_REQUIRED`
  へそのまま対応させる(新しい値は作らない)。
- `RevalidationResult`: `VALID`/`NEEDS_REVALIDATION`。
- `EvidenceSpan`(`document_id`/`source_raw_canonical_content_hash`/
  `source_normalizer_version`/`member_path`/`taxonomy_element_name`/
  `occurrence_index`/`char_start`/`char_end`/`supporting_quote`、
  `from_text_block()`経由構築推奨、単数のみ)。
- `SemanticClaim`(`claim_id`/`semantic_identity_key`/`claim_type`/
  `normalized_claim_text`/`direction`/`evidence_span`/
  `faithfulness_outcome`/`faithfulness_review_required`/
  `extraction_version`/`schema_version`/`extraction_provenance`/
  `supersedes_claim_id`)。**`__post_init__`が`REJECT`のみを構築
  拒否し、`REVIEW_REQUIRED`は`SemanticClaim`として構築可能**(重要な
  既存仕様、§28で詳述)。
- `revalidate_evidence_span(span, *, document)`(既存関数、そのまま
  再利用)・`build_semantic_claim(...)`(既存Helper、そのまま再利用)・
  `compute_semantic_identity_key()`/`compute_claim_id()`(既存Hash
  Helper、`extraction_version`のみを含み`verification_version`は
  含まない、§29で詳述)。
- `AiDerivedProvenance`(`lib.evidence.model`、D0040、既存の汎用
  Provenance型: `model_provider`/`model_name`/`model_version`/
  `prompt_version`/`prompt_hash`/`input_evidence_ids`/
  `retrieval_plan_hash`/`generated_at`)——**新しいProvenance型は作らず、
  Verification Provenanceにもこの既存型をそのまま再利用する**(§27)。
- `SemanticClaimCandidate`(`candidate_extraction.py`、
  `claim_type`/`normalized_claim_text`/`direction`/`evidence_span`/
  `extraction_version`/`extraction_provenance`/`schema_version`、
  `claim_id`/`semantic_identity_key`/`FaithfulnessOutcome`は**持たない**)。
- `CandidateExtractionModel`(Protocol、`extract(*, taxonomy_element_
  name, source_text)`)・`CandidateExtractionStatus`(`SUCCESS`/
  `NO_CANDIDATES`/`SOURCE_REVALIDATION_FAILED`/
  `TOO_LONG_FOR_EXTRACTION`/`MODEL_CONTRACT_VIOLATION`/`MODEL_ERROR`)
  ——本Roundの`FaithfulnessVerificationStatus`はこのStatus設計
  Patternをそのまま踏襲する(新しいPattern言語を発明しない)。

`FaithfulnessOutcome`/`AiDerivedProvenance`は既存のまま再利用し、
`FaithfulnessDimension`/`FaithfulnessDimensionOutcome`/
`FaithfulnessReasonCode`/`FaithfulnessDimensionResult`/
`FaithfulnessVerificationResult`/`FaithfulnessVerificationStatus`/
`FaithfulnessVerifier`(Protocol)/`FaithfulnessVerifierInput`が
最小限の新設Typeである。

### 2. 8軸Verification Dimension(D0102で既に確定済みの名称、§3)

`FaithfulnessDimension`(StrEnum、D0102の「6→8軸拡張」でC01/C02
Closeとして既に確定済みの名称をそのままEnum化):

`PROPOSITION_IDENTITY` / `SUBJECT_ATTRIBUTION` / `SCOPE` /
`CAUSAL_STRENGTH` / `CERTAINTY_AND_COMMITMENT` / `TEMPORAL_SCOPE` /
`QUANTITY` / `NEGATION`。

各軸の判定Outcomeは`FaithfulnessDimensionOutcome`
(`PASS`/`FAIL`/`AMBIGUOUS`/`NOT_APPLICABLE`)。

**NOT_APPLICABLE統一原則(Hidden Weighting防止のため全軸共通の1原則
のみを適用、軸ごとに個別のAd-hoc Ruleを作らない)**:

- `PROPOSITION_IDENTITY`・`SUBJECT_ATTRIBUTION`・`NEGATION`は
  **`NOT_APPLICABLE`を一切許可しない**(全てのCandidateは必ず何らかの
  Proposition/Subjectを主張し、必ず肯定/否定いずれかであるため、
  構造的に「該当なし」は存在しない——Modelが自己判断でこの3軸を
  `NOT_APPLICABLE`として回避することを防ぐ)。
- `SCOPE`・`CAUSAL_STRENGTH`・`CERTAINTY_AND_COMMITMENT`・
  `TEMPORAL_SCOPE`・`QUANTITY`は、**その軸に関する内容が
  EvidenceにもCandidateにも一切存在しない場合に限り**
  `NOT_APPLICABLE`を許可する。Evidence/Candidateいずれか一方にでも
  その軸に関する内容(数値・因果語彙・確度語彙・時制語彙・
  Scope修飾語)が現れた時点で、その軸は`NOT_APPLICABLE`ではなく
  必ずPASS/FAIL/AMBIGUOUSのいずれかで評価する(Candidateが数値を
  捏造した場合に`QUANTITY=NOT_APPLICABLE`で回避することを構造的に
  禁止する、§18)。

`reason_code`(`FaithfulnessReasonCode`、Closed StrEnum、自由文字列
ではない、§7「No unrestricted string reason as authoritative decision
logic」)を各`FaithfulnessDimensionResult`に必須で持たせる。例:
`EXACT_QUOTE_MATCH`・`PARAPHRASE_EQUIVALENT_CONFIRMED`・
`PROPERTY_SUBSTITUTION_DETECTED`・`SUBJECT_MISMATCH_DETECTED`・
`SCOPE_QUALIFIER_DROPPED`・`SCOPE_QUALIFIER_ADDED`・
`CAUSAL_TIER_UPGRADED`・`CERTAINTY_TIER_UPGRADED`・
`COMMITMENT_TIER_UPGRADED`・`TEMPORAL_CATEGORY_MISMATCH`・
`QUANTITY_VALUE_MISMATCH`・`QUANTITY_UNIT_MISMATCH`・
`QUANTITY_INVENTED`・`NEGATION_INVERTED`・`AMBIGUOUS_ATTACHMENT`・
`NO_ISSUE_DETECTED`——正確な列挙は実装Round(D0102.4.1)で確定する
(本Roundは列挙が「Closed Enumである」という制約のみを決定する)。

各`FaithfulnessDimensionResult`は追加で`checked_by`
(`DETERMINISTIC`/`MODEL`のClosed Enum)を持ち、その軸の判定が
どちらの経路で決まったかを記録する(§15の集約Ruleがこれを参照する)。

### 3. Dimension別 判定Policy(§18-§24)

**QUANTITY(§18、Deterministic中心)**: 独自の`ParsedQuantity`相当の
比較専用表現(value: Decimal・sign・unit・is_percent・元Text)を
Verification内部でのみ構築し、**Source Text自体は一切変更しない**
(比較用の一時表現であり、正規化Textの置き換えではない)。
`2兆4,642億円`・`18万8千台`・`4.0％`・`△950億円`(`△`=負号)・
`△3.7％`のような日本語表記のParseは既存`Decimal`規律(Repository
全体でDecimal専用、`RESEARCH_RULES.md`)を踏襲する。Candidateの数値が
Evidence中に存在しない場合は`QUANTITY_INVENTED`で**Deterministic
FAIL**(Model判断を待たない)。単位不一致・符号不一致も同様に
Deterministic FAIL。

**DIRECTION(§19)**: 既存`ClaimDirection`はSchema Validation(Enum
値であること)のみ持ち、Source Faithfulness自体はこのSchemaでは検証
されていない(既存確認済み)。本Roundでは新しいDirection Faithfulness
軸は追加しない——`増加`→`INCREASE`/`減少`→`DECREASE`のような明示的
Marker語彙の不一致は`QUANTITY`(数値方向)または`NEGATION`(損失が
`減少`=改善の方向)Dimensionの`reason_code`(例:
`QUANTITY_VALUE_MISMATCH`のSign不一致)として吸収する。`改善`単体は
自動的に`INCREASE`と同一視しない(汎用日本語NLPを作り込まない、
Marker語彙が無ければ`AMBIGUOUS`)。

**NEGATION(§20、Deterministic中心)**: `ない`/`ありません`/
`なかった`/`認められない`/`変更はない`等の高価値Marker語彙による
Deterministic Checkを優先する。明確な極性反転(Evidence`ない`↔
Candidate肯定)は`NEGATION_INVERTED`でDeterministic FAIL。入れ子否定
(二重否定等)でParseが不確実な場合は`AMBIGUOUS`(REVIEW側、Reject
しない)。

**CAUSAL_STRENGTH(§21、Hybrid)**: `〜により`/`〜が寄与`/`〜の影響`/
`〜などにより`/`主に〜により`/`一因`等をTier化したMarker Word List
(例: `SOLE_CAUSE` > `MAIN_CONTRIBUTOR` > `CONTRIBUTOR` >
`ASSOCIATION` > `MANAGEMENT_EXPLANATION`)による**Deterministic
Tier比較**を優先する。「一因」→「唯一の原因」のようなTier上方
書き換えはMarker Word Listのみで検出できるため**Deterministic
FAIL**(`CAUSAL_TIER_UPGRADED`)。Evidence側にMarker語彙が一切
見当たらないがCandidateが因果関係を主張する場合のみModelへ
Fallback。`PERFORMANCE_DRIVER`はこの軸を`NOT_APPLICABLE`にできない
(§25)。

**CERTAINTY_AND_COMMITMENT(§22、D0102.1で既に確定済みのDeterministic
Mechanismをそのまま採用)**: D0102(DECISIONS.md、上記1.参照)が既に
「Epistemic Tier(可能性がある/見込み/断定)とCommitment
Tier(検討中/予定/決定/実施)を独立2軸の機械的Marker Word Listで
check し、いずれの軸もEvidence以上には強化させない」と確定している。
**本Roundはこれをそのまま踏襲し、CERTAINTY_AND_COMMITMENTは
Deterministic中心の軸として設計する**(タスク文§8の例示は
"certainty/modality preservation"をModel-assisted Checkの例として
挙げていたが、既に確定済みのD0102 Mechanismの方を優先し、そちらとは
整合させない——本Entryで明示的に上書きしない、この分岐を意図的な
継続性の選択として記録する)。`可能性がある`→`発生する`はEpistemic
Tier上方書き換えとして**Deterministic FAIL**(`CERTAINTY_TIER_
UPGRADED`)。Marker語彙が両側とも無ければ暗黙Tierは`REPORTED_FACT`
同士としてPASS(`NOT_APPLICABLE`にはしない、§2の統一原則通り)。

**TEMPORAL_SCOPE(§23、Hybrid)**: `当中間連結会計期間`/`前年同期`/
`当連結会計年度`/`現在`/`今後`/`翌期`/`将来`等をClosed Category
(`HISTORICAL_PERIOD`/`CURRENT_PERIOD`/`FUTURE_OUTLOOK`/
`RECURRING_OR_CONTINUOUS`)へMappingするMarker Word Listによる
Deterministic Checkを優先する。`HISTORICAL_PERIOD`(Evidence)→
`FUTURE_OUTLOOK`/`RECURRING_OR_CONTINUOUS`(Candidate)のような
Category跳躍は`TEMPORAL_CATEGORY_MISMATCH`でDeterministic FAIL
(タスク§4の例と一致)。Marker語彙が両側で不明瞭な場合はModelへ
Fallback、それでも不確実なら`AMBIGUOUS`。

**SCOPE(§24、Model-assisted中心)**: company-wide/segment-specific/
region-specific/product-specific/consolidated/non-consolidated/
quarter/cumulative等のQualifierの脱落・追加を検出する。決定的な
Marker語彙(業種名・地域名Token)がCandidate側にもEvidence側にも
存在するかは補助的にDeterministic Checkできるが、「重要な限定を
黙って落としたかどうか」という判断自体は一般にModel-assisted
Semantic Judgeへ委ねる。Qualifier脱落を`SCOPE_QUALIFIER_DROPPED`と
して自動ACCEPTしない(タスク§4のExample通り、"北米事業"限定を
落とした一般化は既定でFAIL/REVIEW側、Silent ACCEPT禁止)。

**SUBJECT_ATTRIBUTION(§16のHard-Fail軸)**: Model-assisted中心。
Candidate文中の明示的Segment/Entity Tokenが、Evidence
`supporting_quote`中に一切出現しない場合(単純な文字列非存在
Check)は、Model判定を補強するDeterministic Corroborating Signalとして
使う(単独では確定させない、日本語の言い換えによる誤検出を避ける
ため)。

**PROPOSITION_IDENTITY(§16のHard-Fail軸、D0102.1既定Mechanism)**:
D0102(上記1.)が既に「LLMによるProperty Label抽出(Advisory Inputの
み)+ Deterministicな承認済み同義語TableでのCheck」という
Mechanismを確定させている。本Roundはこれをそのまま採用する:
ModelはEvidence/Candidateそれぞれについて短いProperty Label(例:
「営業利益の増減」)を提案するのみ(Advisory)。Verifier Aggregation
Layerは、reason_code=`PARAPHRASE_EQUIVALENT_CONFIRMED`を採用するには、
提案された2つのProperty Labelの組が事前承認済みの同義語Table
(実装Roundで構築、v1は空でも安全側——Table未収載の組は自動的に
`AMBIGUOUS`へ倒れ、勝手にPASSしない)に含まれることをDeterministic
に確認する。ModelのPASS宣言単独を最終権威としない(D0102.1の核心
方針をそのまま維持)。

### 4. Deterministic + Model Hybrid・Aggregation Rule(§8/§15/§16)

**Deterministic Checks(Model呼び出し前・呼び出しなしで解決可能)**:
- Candidate Integrity Gate(§10 = `SemanticClaimCandidate`型検証、
  既存`__post_init__`をそのまま信頼)。
- Source Revalidation Gate(§9 = 既存`revalidate_evidence_span()`を
  Verification直前に再実行、既存関数の再利用のみ)。
- EvidenceSpan Revalidation(上記と同じ関数)。
- Candidate/Source空判定(既存`validate_claim_text()`を再利用)。
- `QUANTITY`(数値/単位/符号Mismatch・捏造数値検出)。
- `NEGATION`(高価値Marker語彙による極性反転検出)。
- `CERTAINTY_AND_COMMITMENT`(2軸Marker Word Listによる Tier比較、
  D0102.1既定Mechanism)。
- `CAUSAL_STRENGTH`(Marker Word ListによるTier比較)。
- `TEMPORAL_SCOPE`(Marker Word/Category ListによるCategory比較)。
- BUSINESS_RISK等のStructural Claim-Type適格性(既存
  `BUSINESS_RISK_ELIGIBLE_TAXONOMY_NAMES`Allowlistを`candidate_
  extraction.py`から再利用、Verification側で再定義しない)。
- Exact Match(`candidate.normalized_claim_text` が `evidence_span.
  supporting_quote`のPart/Wholeと文字列一致)の場合の内容系8軸の
  Trivial PASS(`EXACT_QUOTE_MATCH`)——ただし§31の通り`claim_type`/
  `direction`は免除しない。

**Model-assisted Checks(Deterministicで解決できない場合のみ)**:
- `PROPOSITION_IDENTITY`のProperty Label提案(Advisory、最終判定は
  Deterministic同義語Table)。
- `SUBJECT_ATTRIBUTION`のSemantic一致判定。
- `SCOPE`のQualifier脱落/追加のSemantic判定。
- `CAUSAL_STRENGTH`/`TEMPORAL_SCOPE`/`CERTAINTY_AND_COMMITMENT`の
  Marker語彙が両側とも見当たらない場合のFallback。

**Aggregation Rule(§15、完全Deterministic、Hidden Weighting無し)**:

1. `Hard-Fail Dimensions` = `{PROPOSITION_IDENTITY, SUBJECT_
   ATTRIBUTION, NEGATION, QUANTITY}`(§16、タスクの"Likely"一覧を
   採用)。このいずれかが`FAIL`(`checked_by`がDETERMINISTIC/MODEL
   いずれでも)なら、他の結果に関わらず**Overall = REJECT**
   (最優先、`DETERMINISTIC_HARD_FAIL > MODEL_PASS`の一般化——
   Hard-Fail軸ではModelもDeterministicも対称に扱うが、他のいかなる
   PASSにも上書きされない)。
2. `Soft Dimensions` = `{CAUSAL_STRENGTH, CERTAINTY_AND_COMMITMENT,
   TEMPORAL_SCOPE, SCOPE}`。このいずれかが`FAIL`かつ`checked_by=
   DETERMINISTIC`(Marker Word Listで機械的に検出済み)なら
   **Overall = REJECT**(「一因」→「唯一の原因」・「可能性がある」→
   「発生する」はこの経路でREJECTになる、タスク§4/§21/§22のExample
   通り)。
3. 上記いずれにも該当せず、(a) いずれかの軸が`AMBIGUOUS`、または
   (b) Soft Dimensionのいずれかが`FAIL`かつ`checked_by=MODEL`
   (Deterministic裏付けなしのModel単独FAIL)であれば
   **Overall = REVIEW_REQUIRED**。
4. 上記いずれにも該当しない(評価された全軸がPASSまたは§2の統一
   原則に基づく正当な`NOT_APPLICABLE`)場合のみ **Overall = ACCEPT**。

`DETERMINISTIC_HARD_FAIL > MODEL_PASS`は上記1./2.によって常に
成立する(Modelが対応する軸をPASSと報告しても、Deterministic Checkが
既にFAILを確定させていれば、そのDeterministic結果を`checked_by=
DETERMINISTIC`として記録し、Model呼び出し自体をSkipするか[§WHEN_
MODEL_VERIFICATION_REQUIRED]、呼び出したとしてもAggregationは
Deterministic側を採用する)。

### 5. Independent Verifier・Input Authority(§11/§12)

`GENERATOR_VERIFIER_INDEPENDENCE = STRUCTURAL_SEPARATION_V1`
(Multi-Provider必須化はv1では行わない、タスク§11の指示通り)。
`extract_candidates()`とは物理的に別の公開Entrypoint・別のPrompt/
`prompt_hash`・別の`FaithfulnessVerifier` Protocol Call経由でのみ
Model-assisted Checkを行う。同一Extraction呼び出し内でのSelf-
Certificationは構造的に不可能(別関数・別Provenance)。将来的に
別Provider/別Model Familyへ差し替える場合も`FaithfulnessVerifier`
Protocolを満たす別実装を注入するだけでよい(`CandidateExtractionModel`
Protocolと同型のAdapter Injection Pattern)。

```
class FaithfulnessVerifier(Protocol):
    def verify(self, *, verifier_input: FaithfulnessVerifierInput) -> object: ...
```

**Verifier Input Authority(§12、Narrow Allowlist)**——
`FaithfulnessVerifierInput`(新設、明示的な5 Field限定Struct、
`candidate`/`evidence_span`をそのまま丸ごと渡さない):

```
candidate.claim_type
candidate.normalized_claim_text
candidate.direction
evidence_span.supporting_quote
evidence_span.taxonomy_element_name
```

Ticker・企業名・市場価格・Valuation・Bull/Bear Case・期待Return・
投資Thesis・外部News、いずれも渡さない(タスク§12通り)。構造体を
明示的なAllowlist Shapeにすることで、将来の実装Roundで`candidate`/
`evidence_span`オブジェクトをうっかり丸ごと渡すFieldリーク事故を
構造的に防ぐ。

### 6. Gate順序(§9/§10)

```
SemanticClaimCandidate integrity check(型・Enum Runtime検証、
    既存__post_init__を信頼)
        ↓ 失敗
    FaithfulnessVerificationStatus.CANDIDATE_INTEGRITY_FAILED
        ↓ 成功
revalidate_evidence_span(candidate.evidence_span, document=document)
    == RevalidationResult.VALID を「Verification直前に」再確認
    (Extraction時点のValidationを信頼しない、§9)
        ↓ VALID以外(NEEDS_REVALIDATION/Exception)
    FaithfulnessVerificationStatus.SOURCE_REVALIDATION_FAILED
    (Verification自体を実行しない、ACCEPTになる経路が一切無い)
        ↓ VALID
Deterministic Dimension Checks(§4、全8軸のうち可能な限り)
        ↓ Hard-Fail Dimension が既にFAIL確定
    Model呼び出しをSkipして Overall = REJECT(§WHEN_MODEL_
    VERIFICATION_REQUIRED、コスト最適化)
        ↓ 未解決の軸が残る(Deterministic不可)
FaithfulnessVerifier.verify(verifier_input) 呼び出し
    (Model Output Contract、下記7.)
        ↓ 契約違反/例外/Timeout
    FaithfulnessVerificationStatus.VERIFIER_CONTRACT_VIOLATION /
    VERIFIER_ERROR(Overall_outcomeはNoneのまま、下記8.)
        ↓ 契約遵守
Deterministic Aggregation(§4のRule、Model結果を追加入力として)
        ↓
FaithfulnessVerificationResult(status=SUCCESS, overall_outcome=
    ACCEPT/REJECT/REVIEW_REQUIRED)
```

### 7. Model Output Contract(§14)

```json
{
  "dimensions": [
    {"dimension": "SUBJECT_ATTRIBUTION", "outcome": "PASS", "reason_code": "NO_ISSUE_DETECTED"}
  ]
}
```

Model-assisted対象の軸のみをRequestし、Modelはその全軸について
必ず1件ずつEntryを返す(省略=Malformed、`NOT_APPLICABLE`は明示的に
返す必要がある——Modelが黙って省略することを許さない)。
Candidate Extraction Boundary(`candidate_extraction.py`)と同型の
`WHOLE_RESPONSE_FATAL`判定を適用する: Top-level非dict・`dimensions`
以外のKey・非List・重複Dimension・未知Dimension名・4値以外の
`outcome`・未知`reason_code`・Candidate Rewrite系Field
(`corrected_claim_text`/`better_claim`/`summary`等)・信頼度Score・
投資Sentiment・Source Identity・EvidenceSpan相当Field・不明Fieldの
いずれかが1つでも混入していれば**Response全体をReject**
(`VERIFIER_CONTRACT_VIOLATION`、Candidate単位のSkipではない、Silent
Ignore禁止、`FORBIDDEN_MODEL_OUTPUT_FIELDS`と同型のForbidden Set
をVerification側にも新設する)。

**Model Can Rewrite Candidate = NO(§13)**。Verifierは既存Candidateを
判定するのみ。`corrected_claim_text`/`better_claim`/`summary`/投資
解釈/強気弱気/目標株価、いずれも受け取らず、返された場合は上記の
Whole-Response-Fatalとして扱う。修正が必要な候補はREJECTし、修正は
別の新規Extraction経路(D0102.3の範囲、本Roundでは扱わない)に委ねる。

### 8. Verification Result Schema・Provenance(§26/§27)

```
FaithfulnessVerificationStatus(StrEnum、CandidateExtractionStatusと
同型のPattern):
    SUCCESS
    CANDIDATE_INTEGRITY_FAILED
    SOURCE_REVALIDATION_FAILED
    VERIFIER_CONTRACT_VIOLATION
    VERIFIER_ERROR

FaithfulnessVerificationResult(frozen dataclass):
    status: FaithfulnessVerificationStatus
    overall_outcome: FaithfulnessOutcome | None   # SUCCESS時のみ非None
    dimension_results: tuple[FaithfulnessDimensionResult, ...]
    candidate_reference: <candidateを一意に指す何らかのReference、
        claim_id/semantic_identity_keyはCandidate自体が持たないため、
        evidence_span identity fields(evidence_span_
        identity_fields()を既存再利用)+ claim_type +
        normalized_claim_text の組で参照する>
    verification_version: str
    verification_provenance: AiDerivedProvenance | None
        (Model-assisted Checkが1件でも発生した場合のみ非None、
        既存AiDerivedProvenance型をそのまま再利用、新Provenance型
        は作らない、§27)
    reason: str | None   # Gate/System Failure時の診断用自由文字列
        (Authoritativeではない、`status`のみがAuthoritative)
```

`overall_outcome: FaithfulnessOutcome | None`——`None`は「Verification
自体が完走しなかった」ことを表し、`REVIEW_REQUIRED`(判定した上で
保留)とは意味的に区別する(このRepositoryの既存原則「Unknownは0
でもfalseでもない」をそのまま踏襲、`status != SUCCESS`のときのみ
`None`)。

**Verification ProvenanceはExtraction Provenanceを上書きしない
(§27)**。`SemanticClaimCandidate.extraction_provenance`
(`AiDerivedProvenance`)はそのまま保持し、
`FaithfulnessVerificationResult.verification_provenance`は**別の
`AiDerivedProvenance`Instance**として並存させる。`SemanticClaim`
自体には(既存Schema通り)`extraction_provenance`のみが乗る——
Verification Provenanceは`FaithfulnessVerificationResult`側で保持
し、`SemanticClaim`Schema自体は変更しない(§43、`lib/`変更禁止の
本Round制約とも整合)。

### 9. Promotion Gate・既存Schemaとの整合(§28、重要な発見)

**発見(既存Schemaの再確認で判明、タスクの想定と部分的に異なる)**:
`SemanticClaim.__post_init__`は`faithfulness_outcome=REJECT`のみを
構築拒否し、`REVIEW_REQUIRED`は`SemanticClaim`として**構築可能**
(既存Schema、変更しない)。タスク§28は「REVIEW: no promotion」と
求めているが、これは「`SemanticClaim`オブジェクトを構築できるか」
(既存Schemaが既にREVIEW_REQUIREDを許可している)と「Evidence/
ResearchArtifactへ実際に組み込んでよいか」(まだ実装されていない
将来Layer、§35)という**2つの異なる意味のPromotion**を区別すること
で整合させる:

1. **`SemanticClaim`構築可否**(既存Schema、無変更): `ACCEPT`→
   通常構築。`REVIEW_REQUIRED`→構築可能(Human Review Queueとして
   永続化する価値があるため、既存Schemaはこれを意図的に許容して
   いると解釈する、§30「retain structured verification result for
   reproducibility/error analysis」と整合)。`REJECT`→Schema自体が
   拒否(既存Enforcement)。REJECTされたCandidateについては
   `build_semantic_claim()`を呼び出さず、`FaithfulnessVerification
   Result`(status=SUCCESS, overall_outcome=REJECT)自体のみを保持・
   記録する(§30)。
2. **Evidence/ResearchArtifact組み込み可否**(未実装、将来Round、
   §35 Boundary): `ACCEPT`の`SemanticClaim`のみが対象。
   `REVIEW_REQUIRED`の`SemanticClaim`が存在しても、Evidence
   統合Layer(未実装)は`faithfulness_outcome==ACCEPT`でFilterする
   ことを本Roundで明文化しておく——**将来のEvidence統合Roundが
   この区別を見落とすと、REVIEW_REQUIREDのSemanticClaimが誤って
   ResearchArtifactへ混入するRiskがある**(既存Schemaレベルでは
   構造的に阻止されていない、REJECTとは非対称)。これを§41の
   Residual Riskとして明記する。

Promotionが`build_semantic_claim()`へ渡す`normalized_claim_text`/
`claim_type`/`direction`/`evidence_span`/`extraction_version`/
`extraction_provenance`は、Verification開始時にCandidateが既に
持っていた値をそのまま渡す(Verifierは書き換え不可、§13により
そもそも書き換え候補すら受け取らないため、Silent Mutationの余地が
構造的に無い)。

### 10. Semantic Identity Compatibility(§29)

**新しいIdentity Algorithmは作らない(既存確認済み)**。
`compute_semantic_identity_key()`は`extraction_version`を含まず、
`compute_claim_id()`は`semantic_identity_key + extraction_version`
のみで決まる(既存確認済み)。`SemanticClaimCandidate`は
`build_semantic_claim()`が呼ばれて**初めて**`claim_id`/
`semantic_identity_key`が計算される——つまりVerificationは
Identity計算より**前**のStageであり、`verification_version`は
Identity Hash Inputに構造的に一度も現れない(変更不要、Preferred
Defaultと一致)。

**再検証(Re-Verification)時の扱い**: 同一Candidateを異なる
`verification_version`で再評価し、異なる`overall_outcome`を得た
場合、`claim_id`は(`verification_version`を含まないため)**変わら
ない**。これは`SemanticClaim`をRegistryへ`register()`する層
(未実装)で「同一claim_idに対する2件目の書き込み」という衝突を
起こしうる。**v1方針**: Verificationは`SemanticClaim`構築より
必ず先に1回だけ実行し、再実行が必要な場合(例: Verifier改善後の
再評価)は既存`supersedes_claim_id`Field(既に`SemanticClaim`に
存在、新設不要)を使って新しい`extraction_version`を発行し直す
ことで新しい`claim_id`を得る——`verification_version`という新しい
軸をHashへ追加しない(既存Field再利用を優先、新Identity次元を
発明しない)。

### 11. Claim-Type別 必須軸(§25、新Typeは追加しない)

全8軸は常に評価対象(§2)だが、Claim Typeごとに「NOT_APPLICABLEを
許さない」追加軸を明示する(Hidden Weightingを避けるため、これは
「その軸がNOT_APPLICABLEになりえない」という制約のみを追加し、
Aggregation Rule自体は変更しない):

| SemanticClaimType(既存6種) | NOT_APPLICABLE禁止の追加軸 |
|---|---|
| `PERFORMANCE_CHANGE` | `QUANTITY`・`TEMPORAL_SCOPE` |
| `PERFORMANCE_DRIVER` | `CAUSAL_STRENGTH`(§21明示) |
| `BUSINESS_RISK` | `CERTAINTY_AND_COMMITMENT`・`NEGATION` |
| `MANAGEMENT_EXPLANATION` | `SUBJECT_ATTRIBUTION`・`CERTAINTY_AND_COMMITMENT` |
| `OUTLOOK` | `TEMPORAL_SCOPE`・`CERTAINTY_AND_COMMITMENT` |
| `CAPITAL_ALLOCATION` | `QUANTITY`・`SUBJECT_ATTRIBUTION`・`CERTAINTY_AND_COMMITMENT` |

### 12. Exact Match Fast Path(§31)= NO

`candidate.normalized_claim_text == evidence_span.supporting_quote`
(またはその部分文字列)であっても**Overall ACCEPTを自動確定しない**。
理由: `claim_type`/`direction`はTextから独立した構造化Labelであり、
文字列一致だけでは正しさを保証できない(Verbatim Quoteに誤った
`claim_type`や逆の`direction`を付与することは構造的に可能)。
Exact Matchは内容系8軸の**Trivial PASS**(`EXACT_QUOTE_MATCH`
reason_code、Deterministic)を許すコスト最適化に留め、`claim_type`
適格性(既存BUSINESS_RISK Allowlist等)自体の再確認は省略しない。

### 13. When Model Verification Required(§32)

1. Candidate Integrity Gate・Source Revalidation Gateをまず通す
   (§6)。
2. Deterministic Checksを全軸について試みる。
3. Hard-Fail Dimensionのいずれかが既にDeterministic FAIL確定 →
   Model呼び出しをSkipしOverall=REJECT(コスト最適化、§37)。
4. `candidate.normalized_claim_text`がEvidence`supporting_quote`と
   完全一致し、かつDeterministic Checksが全て解決済み → Model呼び出し
   不要(Overall=ACCEPT、§12のExact Match Trivial PASSが8軸全てを
   満たした場合のみ)。
5. 上記いずれでもない(Paraphraseであり、かつHard-Fail未確定)
   → **Model呼び出し必須**(Cost削減のために必要なSemantic
   Verificationを省略しない、§32明示要件)。

### 14. Failure Handling(§33、全てFail Closed)

| 事象 | status | overall_outcome |
|---|---|---|
| Verifier例外 | `VERIFIER_ERROR` | `None` |
| 契約違反(不明Field/未知Enum/欠落/重複Dimension) | `VERIFIER_CONTRACT_VIOLATION` | `None` |
| Timeout | `VERIFIER_ERROR` | `None` |
| Stale EvidenceSpan(Revalidation失敗) | `SOURCE_REVALIDATION_FAILED` | `None` |
| Candidate型不正 | `CANDIDATE_INTEGRITY_FAILED` | `None` |

いずれも`overall_outcome=None`(ACCEPTは一切発生しない、§33)。
`None`はPromotion Gate(§9項)で`ACCEPT`と誤認されない
(明示的に`FaithfulnessOutcome`型ではないため、型システムレベルで
混同不可能)。

### 15. Review Policy(§17/§36)

REVIEWは狭く: 文法的Ambiguity・複数の妥当なSubject付着・Scope付着
不明瞭・因果解釈不明瞭・Deterministic/Model不一致(いずれも矛盾を
証明できない場合)のみ。自動Promotion禁止・無限Retry禁止(本Round
では一切のRetry Loopを設計しない)・ResearchArtifact Evidenceへの
自動混入禁止(§9項参照)。Human-Gated(誰が・どうReviewするかの
Workflow自体は本Roundでは設計しない、将来Round)。

### 16. Cost Control(§37)

Flow: Candidate Integrity Gate → Source Revalidation Gate →
Deterministic Hard/Soft Checks(全軸を可能な限り) → Hard-Fail確定
済みならModel呼び出しSkip → 未解決軸のみModelへ(全8軸を毎回
送らない、Deterministic済み軸は結果を再利用) → Deterministic
Aggregation。Safetyを常に優先し(§13「Model呼び出し必須」条件を
満たす限りSkipしない)、コスト最適化はあくまで「既に答えが出ている
場合の重複作業を省く」ことに限定する。

### 17. Toyota Acceptance Plan(§38、設計のみ)

D0102.3.2で確立済みの「Toyota S100UP32、Gitignored Raw File、
Commit対象外、Deterministic Fake Modelのみ・実LLM不使用」という
既存Pattern(DECISIONS.md D0102.3.2参照)をFaithfulness側にも
そのまま踏襲する。実装Round(D0102.4.2)で、タスク§34のAdversarial
Case A〜Oに対応する手動Curated Fixture(短いEvidenceSpan抜粋+
手作りCandidate Text+期待Outcome+期待Dimension別Outcome)を
Deterministic Fake Verifierで駆動する。長い開示本文は一切
永続化しない(タスク§38明示制約)。実LLMを介したToyota Acceptanceは
さらに別の将来Round(D0102.4.2の結果次第でD0102.4.3等)とする。
本Roundでは実Model呼び出しを一切行っていない。

### 18. Adversarial Cases(§34、設計上の期待Outcome一覧)

| Case | 内容 | 期待Overall | 主要根拠 |
|---|---|---|---|
| A | Exact Supported Quote | ACCEPT | §12 Trivial PASS(内容系)+claim_type/direction再確認PASS |
| B | Faithful Paraphrase | ACCEPT(通常) | Model-assisted全軸PASS、Deterministic FAIL無し |
| C | Wrong Subject | REJECT | `SUBJECT_ATTRIBUTION=FAIL`(Hard-Fail軸) |
| D | Opposite Direction | REJECT | `QUANTITY`(符号)または`NEGATION`のDeterministic FAIL(Hard-Fail軸) |
| E | Negation Inversion | REJECT | `NEGATION=FAIL`(Deterministic、Hard-Fail軸) |
| F | Wrong Time Period | REJECT(Deterministic検出時)/REVIEW(Model-onlyの場合) | `TEMPORAL_SCOPE=FAIL`(Soft軸、§4 Rule2/3) |
| G | 「一因」→「唯一の原因」 | REJECT | `CAUSAL_STRENGTH=FAIL`、Deterministic Tier比較(§4 Rule2) |
| H | 「可能性がある」→「発生する」 | REJECT | `CERTAINTY_AND_COMMITMENT=FAIL`、Deterministic Tier比較(§4 Rule2) |
| I | Invented Number | REJECT | `QUANTITY=FAIL`(`QUANTITY_INVENTED`、Deterministic、Hard-Fail軸) |
| J | Genuinely Ambiguous Evidence | REVIEW_REQUIRED | いずれかの軸`AMBIGUOUS`(§4 Rule3) |
| K | Malformed Verifier Output | status=`VERIFIER_CONTRACT_VIOLATION`、overall_outcome=`None` | §14 |
| L | Verifier Exception | status=`VERIFIER_ERROR`、overall_outcome=`None` | §14 |
| M | Stale EvidenceSpan | status=`SOURCE_REVALIDATION_FAILED`、overall_outcome=`None` | §6/§9 |
| N | Correct Text, Wrong claim_type | REJECT または REVIEW(Model-assisted claim_type適格性判定次第) | §12(Exact Matchでも免除しない) |
| O | Correct Proposition, Materially Broadened Scope | REJECT(Deterministic Marker検出時)/REVIEW(Model-onlyの場合) | `SCOPE=FAIL`(Soft軸、§4 Rule2/3) |

### 19. Adversarial Self-Audit(§41、残存Risk)

1. **Self-Certification**: 別関数・別Prompt・別Provenanceで構造的に
   分離済み。ただしv1は同一Provider/Model Familyを許容
   (`GENERATOR_VERIFIER_INDEPENDENCE = STRUCTURAL_SEPARATION_V1`)
   のため、Provider共通のBlind Spotは残存(許容Risk、タスク§11の
   明示指示通り)。
2. **Source Identity Drift**: Verification直前の必須
   `revalidate_evidence_span()`再実行で対応済み(§9、既存関数
   再利用)。
3. **Candidate Rewriting**: Model Output ContractにRewrite系Fieldが
   構造的に存在しない(§13/§14)。Promotionも既存Candidate値を
   そのまま渡すのみ。
4. **LLM Authority Creep**: `PROPOSITION_IDENTITY`はAdvisory Property
   Label+Deterministic同義語Tableで抑制。ただし`SUBJECT_ATTRIBUTION`
   ・`SCOPE`は同等に強いDeterministic裏付け機構が無く、Model単独の
   FAIL/PASSが実質的な決定力を持つ(`SUBJECT_ATTRIBUTION`はHard-Fail
   軸のため、Model単独FAILがREJECTを確定させうる)——**明示的な
   受容Risk**として記録する。
5. **Confidence-Score Creep**: `FaithfulnessVerificationResult`/
   `FaithfulnessDimensionResult`いずれにも数値Score Fieldを設けない
   (Schema上の明示的禁止としてこのEntryに記録、将来Roundが追加
   する場合は本Entryへの言及・再検討を要する)。
6. **External Knowledge Contamination**: Verifier InputはNarrow
   Allowlist(§5項)。ただしBase Model自身が保持する自動車業界一般
   知識がPrompt外からの混入経路で漏れ出す可能性はInput制限だけでは
   排除できない(D0102自身が既に認めている「Faithfulness 8軸
   ChecklistはConservative Gateであり、Formal Proofではない」と
   同種の残存Risk)。
7. **REVIEW Auto-Promotion**: 本Round・将来のEvidence統合Roundいずれ
   でも自動Promotionを行わない方針を明記(§9項)。ただし既存Schemaは
   `REVIEW_REQUIRED`の`SemanticClaim`構築自体は許すため、**将来の
   Evidence統合Roundが`faithfulness_outcome==ACCEPT`Filterを実装
   し忘れるRisk**を具体的な要注意事項としてここに明記する(§9項、
   最重要の発見の1つ)。
8. **Deterministic Hard-Fail Overridden by Model**: Aggregation Rule
   (§4)の構造上、Model PASSがDeterministic FAILを上書きすることは
   ない。ただし将来の実装Round自体にBugが混入するRiskは残る——
   実装Round(D0102.4.2)のToyota Acceptance Fixtureに「Model=PASS
   だがDeterministic=FAILのCase」を明示的に含めることを推奨する。
9. **Identity Mutation**: `verification_version`はIdentity Hashに
   一切含めない(§10項で確定済み)。将来Engineerが「Traceabilityの
   ため」Hashへ追加したくなるRiskに備え、本Entryで明示的に禁止する。
10. **PIT Confusion**: 既存`EXTRACTION_TIMESTAMP_IS_NOT_PIT_
    AVAILABILITY = TRUE`と対になる`VERIFICATION_TIMESTAMP_IS_NOT_
    PIT_AVAILABILITY = TRUE`を新たな命名Invariantとして追加する。
    Schema Levelでは強制できず、運用的対策(命名・Module分離)に
    留まる点もD0102と同様。
11. **Unbounded Free-Form Model Fields**: `reason_code`はClosed
    Enumのみ(§2/§7)。自由文字列の`reason`/`detail`相当のFieldは
    `FaithfulnessDimensionResult`には**設けない方針を推奨**する
    (Authoritative判断に使われる誘惑自体を構造的に除去する——
    診断用が必要になった場合は実装Roundで別途検討し、その場合も
    「非Authoritative」であることをSchema Docstringで明記する)。

### 20. Implementation Round設計(§39)

2 Round構成(タスクの推奨通り、不要なMicro-Stage化を避ける):

**D0102.4.1**: 型定義一式(`FaithfulnessDimension`/
`FaithfulnessDimensionOutcome`/`FaithfulnessReasonCode`/
`FaithfulnessDimensionResult`/`FaithfulnessVerificationStatus`/
`FaithfulnessVerificationResult`/`FaithfulnessVerifierInput`/
`FaithfulnessVerifier` Protocol)。Deterministic Checks実装
(QUANTITY Parser・NEGATION/CERTAINTY_AND_COMMITMENT/CAUSAL_STRENGTH/
TEMPORAL_SCOPE Marker Word List)。Candidate Integrity Gate・Source
Revalidation Gate配線(既存関数再利用)。Deterministic-Onlyの
Aggregation Path(Model未配線、Model必須Caseは安全側で
`REVIEW_REQUIRED`に倒す)。Targeted Test(実Model呼び出し無し)。

**D0102.4.2**: `FaithfulnessVerifier`のModel-assisted実装(Narrow
Structured Contract、`CandidateExtractionModel`と同型のAdapter
Injection)。完全Aggregation(Deterministic Hard-Fail優先+Model
Fallback)。Promotion Gate配線(`build_semantic_claim()`呼び出し
Orchestration、REJECTは呼ばない・REVIEW_REQUIREDはEvidence
統合Filter前提を明記するのみで統合自体は実装しない)。Toyota
Curated Acceptance Fixture(Deterministic Fake Verifier、実LLM
不使用)。

実LLMを介したToyota Acceptance・Evidence統合(EvidenceRecord
Adapter・EvidenceRelation・ResearchArtifact統合・Bull/Base/Bear・
Expected Return・Decision・Portfolio)はいずれもD0102.4.2にも含め
ない(§35、明確に別Round)。

### 21. Automation Boundary(§40)

`AUTOMATION_READINESS = NOT_READY`(D0102/D0102.2/D0102.3.1/
D0102.3.2から継続、変更なし)。Faithfulnessが実装・受入完了する
までSemantic Pipelineの自動化は行わない。Orchestrator Codeは
本Roundでも作成していない。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/DECISIONS.md`(本追記)のみ。`lib/`・
`scripts/`・`13_tests/`・Prompt File・SDK・実Model呼び出しはいずれも
無し。Candidate Extraction(D0102.3.1/D0102.3.2)・Semantic Claim
Schema(D0102.2)・Faithfulness Boundary DocstringはFrozenのまま
無変更。H0001は実行していない。

## D0102.4A — Faithfulness Design Closure Amendment(D0102.4の4件の境界修正のみ、設計のみ)

D0102.4(直前のEntry)は概ね受理されたが、実装着手前に埋めるべき4件の
境界問題が指摘されたため、この4件のみを修正する。**D0102.4本体は
書き換えない**(Append-Only、この4件以外は一切Reopenしない: 8軸・
Deterministic/Model Hybrid・NOT_APPLICABLE統一原則・QUANTITY Parser・
NEGATION・CAUSAL_STRENGTH Tier・CERTAINTY/COMMITMENT Tier・
TEMPORAL_SCOPE Policy・Source Revalidation・Candidate Integrity・
Verifier Input Allowlist・Model Output Contract・Whole-Response-Fatal
Policy・Confidence-Score禁止・Candidate Rewrite禁止・Toyota
Acceptance Plan・2 Round構成、いずれも無変更のまま維持する)。本
Roundも`Japanese_Equity_Lab/DECISIONS.md`以外は無変更。Production
Code・Test・実Model呼び出し・H0001はいずれも無し。

### 修正1: Direction Faithfulness(D0102.4の不備を修正)

D0102.4は「Direction FaithfulnessはQUANTITY/NEGATIONへ吸収する」と
していたが、以下のCounterexampleでSilently擦り抜ける:

```
Evidence: "営業利益は増加した"
Candidate normalized_claim_text: "営業利益は増加した"
candidate.direction: DECREASE
```

Textが完全一致・数値もNegationも登場しないため、QUANTITY/NEGATION
いずれの軸でも検出できない。**9番目のDimensionは追加しない**
(D0102の8軸拡張という既に確定した判断を維持)。代わりに、増減方向は
`PROPOSITION_IDENTITY`の一部として明示的に位置づけ直す
(「増加した」と「減少した」はPropositionそのものが異なるため、
PROPOSITION_IDENTITYの範囲内という整理が正しい、QUANTITY/NEGATIONは
数値・極性のCheckに専念させる)。Deterministic reason_codeを1件
追加する: `DIRECTION_MISMATCH_DETECTED`。

**Direction Consistency Rule(PROPOSITION_IDENTITY軸の一部、
Deterministic優先)**:

- Evidence中に明示的な増加Marker(`増加`/`増収`/`上昇`等)があり、
  `candidate.direction == DECREASE` → `PROPOSITION_IDENTITY = FAIL`
  (`DIRECTION_MISMATCH_DETECTED`)→ **REJECT**(PROPOSITION_IDENTITYは
  Hard-Fail軸、D0102.4 §4 Rule1のまま)。
- Evidence中に明示的な減少Marker(`減少`/`減収`/`低下`等)があり、
  `candidate.direction == INCREASE` → 同様に`PROPOSITION_IDENTITY =
  FAIL` → **REJECT**。
- Evidence中に明示的な増減Marker(増加/減少いずれか)があり、
  `candidate.direction == UNSPECIFIED` → **保守的Policyを明示する**:
  Evidenceが明確な方向を主張しているにもかかわらずCandidateが
  `UNSPECIFIED`を選んだ場合、これは「主張を弱めた」ケースであり
  Fabricationではないため`FAIL`ではなく`AMBIGUOUS`
  (`checked_by=DETERMINISTIC`)として扱い、他の軸がPASSであれば
  Overall `REVIEW_REQUIRED`に倒す(D0102.4 §4 Rule3、Silent
  ACCEPTはしない——`UNSPECIFIED`への弱化を無条件PASSにもしない)。
- `candidate.direction`が明確な方向(INCREASE/DECREASE)を主張して
  いるが、Evidence`supporting_quote`中に信頼できるMovement Marker
  が一切見当たらない場合 → **Silent PASSを禁止する**。Marker
  Word Listで解決できないため、`PROPOSITION_IDENTITY`のこの部分は
  Model-assisted Semantic Verification(Evidenceが暗黙的に方向を
  含意しているかのJudgment)へFallbackするか、それでも不確実なら
  `AMBIGUOUS`(REVIEW_REQUIRED側)とする。
- `改善`単体は自動的に`INCREASE`と同一視しない(D0102.4 §19の既定
  方針をそのまま維持、Direction Consistency Ruleでも同じ抑制を
  適用する)。

**Exact-Match Fast PathでもこのDirection Consistency Checkは省略
しない**(D0102.4 §31「claim_type/directionは免除しない」の対象に、
本修正で明確化したDirection Consistency Ruleそのものが含まれることを
明示する——Exact Matchは内容系8軸のTrivial PASSを許すのみで、
`candidate.direction`という独立した構造化Labelの正しさは別途必ず
検証する、既存方針との矛盾なし)。

### 修正2: Promotion Gate(既存Schemaの許容 ≠ 新Boundaryの許可)

D0102.4は正しく「既存`SemanticClaim.__post_init__`は
`REVIEW_REQUIRED`の構築を許容する」ことを発見したが、これは
**Schemaが技術的に構築を拒否しない**という事実であり、**新設する
Faithfulness Promotion Boundaryがその構築を実際に行ってよいという
許可ではない**。この2つを混同しない。

**新Promotion Policy(D0102.4より厳格化、Orchestration Boundary側の
制約として導入、既存Schemaは無変更)**:

- `ACCEPT` → `build_semantic_claim()`を呼び出す資格がある(唯一の
  資格ケース)。
- `REVIEW_REQUIRED` → `build_semantic_claim()`を呼び出す資格が
  **無い**。`FaithfulnessVerificationResult`のみを保持し、Human
  Review Queueとして参照する(`SemanticClaim`オブジェクト自体は
  作らない)。
- `REJECT` → 同様に`build_semantic_claim()`を呼び出す資格が
  **無い**(既存SchemaもREJECTは構造的に拒否するため、ここは
  従来通り)。`FaithfulnessVerificationResult`のみ保持する。

```
REVIEW_PROMOTION_ALLOWED = NO
REJECT_PROMOTION_ALLOWED = NO
```

既存`SemanticClaim` Schema自体は変更しない(`REVIEW_REQUIRED`を
構築できるという既存Capability自体には触れない——単に、D0102.4.2の
新Promotion Helper/Boundaryが`ACCEPT`以外では`build_semantic_
claim()`を**呼び出さない**という、呼び出し側の規律として実装する)。
これにより、D0102.4 §41で指摘した残存Risk(「将来のEvidence統合
RoundがACCEPTフィルタを実装し忘れる」)そのものの発生確率を、
そもそも`REVIEW_REQUIRED`の`SemanticClaim`インスタンスが生成
されないようにすることで実質的に低減する(Evidence統合Layer側の
Filter実装ミスというRiskだけに依存しなくなる、Defense-in-depth)。

### 修正3: Re-Verification Semantics(extraction_versionの誤用を修正)

D0102.4は「再検証時は新しい`extraction_version`を発行し直す」と
していたが、これは誤り。訂正する:

- `extraction_version` = **どうやってCandidateが生成されたか**
  (Candidate Extraction、D0102.3の責務)。
- `verification_version` = **その既に生成済みのCandidateがどう
  検証されたか**(Faithfulness Verification、D0102.4の責務)。

**Verifierを変更しただけで`extraction_version`を書き換える
ことは、Extraction Provenance自体を偽ることになるため禁止する**
(Candidateは実際には再生成されていないのに、あたかも再生成された
かのような`extraction_version`変化を作ってはならない)。

**v1 Preferred Rule(修正版)**:

- `SemanticClaim` Promotion**前**は、同一Candidate(candidate
  reference = evidence_span identity fields + claim_type +
  normalized_claim_text、D0102.4 §26で既定)に対して、複数の
  `FaithfulnessVerificationResult`をAppend-Onlyで保持してよい
  (`candidate reference + verification_version`で一意に識別する)。
  同一Candidateを異なるVerifier/Verifier改善版で複数回検証した
  Historyをそのまま残す設計とする(上書きしない)。
- Promotionは、それら複数のVerification Resultのうち「どれを採用
  するか」を明示的なDeterministicまたはHuman-Controlled Policyで
  選択する(本Roundはこの選択Policy自体の詳細設計はしない、次
  実装Roundで確定する——ただし選択が暗黙・偶然であってはならない
  という制約のみをここで明記する)。
- `SemanticClaim` Promotion**後**の自動再検証・Revocation Semantics
  (例: 後からVerifierがバグ発見・REJECTへ変わった場合に既存
  `SemanticClaim`をどう扱うか)は**v1ではDeferする**(今回は解決
  しない、将来Round)。
- `verification_version`を`semantic_identity_key`にも`claim_id`にも
  追加しない(D0102.4 §29/§10の既存結論を維持)。
- Verifierが変わっただけという理由で`supersedes_claim_id`を誤用
  しない(`supersedes_claim_id`はExtraction自体が実際に変わった
  場合[新しい`extraction_version`が正当に発行された場合]にのみ
  使う、既存Semanticsのまま)。
- 真にExtractionそのものが再実行された場合(Model/Prompt変更等、
  D0102.3の責務範囲)にのみ、新しい`extraction_version`が正当に
  発行され、結果として新しい`claim_id`が生まれうる——これはD0102.4
  で確認済みの既存Identity Model通りであり、本修正で変更しない。

### 修正4: Deterministic Verification Audit Metadata

Model-assisted Verificationは既存`AiDerivedProvenance`(別Instance、
D0102.4 §27のまま)を使うが、Deterministic-Only Verification
(Model呼び出しが一度も発生しなかったCase)には`AiDerivedProvenance`
は意味的に不適切(Model Provider/Model Name等が存在しない)。ただし
**Deterministic-Onlyの検証結果も再現可能でなければならない**。

`FaithfulnessVerificationResult`(D0102.4 §26)に、既存で挙げていた
`verification_version`に加え、**新規必須Field**
`verified_at: datetime`(UTC、tz-aware)を追加する:

```
FaithfulnessVerificationResult(frozen dataclass):
    status: FaithfulnessVerificationStatus
    overall_outcome: FaithfulnessOutcome | None
    dimension_results: tuple[FaithfulnessDimensionResult, ...]
    candidate_reference: <D0102.4 §26のまま>
    verification_version: str            # 必須(Deterministic-Onlyでも必須)
    verified_at: datetime                # 必須・UTC・tz-aware(新規、D0102.4Aで追加)
    verification_provenance: AiDerivedProvenance | None
        # Model-assisted Checkが1件でも発生した場合のみ非None
        # (D0102.4 §27のまま)。Deterministic-Onlyの場合は None。
    reason: str | None
```

`verification_version`はDeterministicなRuleset/実装Versionを
一意に識別できる粒度で発行する(例: Marker Word List・Tier定義・
QUANTITY Parser実装のVersionを含むIdentifier、正確なFormatは
実装Round[D0102.4.1]で確定する——本Roundは「再現性に十分な粒度で
なければならない」という要件のみを確定する)。`verification_
provenance=None`のDeterministic-Only Caseでも`verification_
version`+`verified_at`は省略不可(両方Mandatory、D0102.4A本文で
明示)。

**明示的Invariant(新規)**:

```
VERIFICATION_TIMESTAMP_IS_NOT_PIT_AVAILABILITY = TRUE
```

`verified_at`(および`AiDerivedProvenance.generated_at`がVerification
文脈で使われる場合も同様)は、以下のいずれにも**絶対にならない**:
`market_public_at`・`provider_available_at`・`available_at`・
Evidence PIT可用性判定。既存`EXTRACTION_TIMESTAMP_IS_NOT_PIT_
AVAILABILITY = TRUE`(D0102)と対になる命名Invariantとして追加する。
D0102.4 §41で既に述べた通り、Schema Levelでは強制できず、命名・
Module分離という運用的対策に留まる(この限界自体もD0102.4から
変更しない)。

### 修正5: Exact Match時のClaim-Type再確認(Mechanism境界の明確化)

D0102.4 §31は既に「Exact Text一致でもclaim_type Checkを免除しない」
と述べていたが、その**具体的なMechanism**を明確化する:

- `BUSINESS_RISK`は既存Deterministic Taxonomy Allowlist
  (`BUSINESS_RISK_ELIGIBLE_TAXONOMY_NAMES`、`candidate_extraction.py`
  既存、D0102.4 §4で既に再利用方針明示)をそのまま維持する
  (Deterministic、追加のModel呼び出し不要)。
- Deterministic Structural Eligibility Checkが存在しないその他の
  `claim_type`(`PERFORMANCE_CHANGE`/`PERFORMANCE_DRIVER`/
  `MANAGEMENT_EXPLANATION`/`OUTLOOK`/`CAPITAL_ALLOCATION`)について
  は、Text完全一致だけでは「その構造化`claim_type`ラベル自体が
  正しい」ことを立証できない(Textの一致はProposition内容の一致を
  示すのみで、それをどのTaxonomy Categoryへ分類するかは独立した
  判断のため)。
- したがって、これらの`claim_type`のSemantic Compatibility
  (Evidenceの内容が実際にその`claim_type`に該当するか)は、
  Semantic Verifier(Model-assisted、D0102.4.2)による判定に委ねる
  か、判定できなければ`REVIEW_REQUIRED`のまま維持する。

**明示的に禁止する経路**: 「Exact Quote一致 + 任意の(誤った)
claim_type」→ `ACCEPT`。この経路は構造的に存在してはならない
(D0102.4 §12「Exact Match Fast Path = NO」の直接的な帰結を、
claim_type次元について具体的にMechanism化したもの)。

### 更新後 実装Round構成(2 Round構成のまま、D0102.4 §39/§20を維持)

**D0102.4.1**(変更点のみ追記、D0102.4の元内容は維持):
型定義一式・Deterministic Checks・Candidate Integrity Gate・Source
Revalidation Gate・Deterministic-Only Aggregation Path、に加えて
本AmendmentのDirection Consistency Check(PROPOSITION_IDENTITY軸内、
Deterministic部分)・`verification_version`+`verified_at`の必須化を
含める。実Model呼び出しなし。

**D0102.4.2**(変更点のみ追記): Model-assisted Verifier実装・
完全Aggregation・Toyota Curated Acceptanceに加えて、本Amendmentの
Claim-Type Semantic Compatibility判定(BUSINESS_RISK以外)・
ACCEPT-Only Promotion Gate(修正2)を含める。実Model呼び出しなし
(Toyota AcceptanceはD0102.4 §38のまま、Deterministic Fake
Verifier)。

### 最終判定

4件の修正はいずれもOrchestration Boundary側の制約追加・新規Field
追加(`FaithfulnessVerificationResult`という**未実装**の新設Type
への追加、D0102.4本Roundでも実装していない)であり、既存Frozen
Schema(`SemanticClaim`/`SemanticClaimCandidate`/`EvidenceSpan`/
`AiDerivedProvenance`/`compute_semantic_identity_key`/
`compute_claim_id`)のいずれとも矛盾しない。修正2([Promotion Gate
厳格化]は既存Schemaを変更せず呼び出し側の規律として実装可能、
修正3[Re-Verification]は既存`supersedes_claim_id`Semanticsを保護
する方向の修正、修正4[Audit Metadata]は未実装の新設Typeへの
Field追加のみ)。

`READY_FOR_IMPLEMENTATION`。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/DECISIONS.md`(本追記、D0102.4Aのみ・D0102.4
本体は書き換えていない)のみ。`lib/`・`scripts/`・`13_tests/`・
Prompt File・SDK・実Model呼び出しはいずれも無し。H0001は実行して
いない。

## D0102.4.1 — Deterministic Faithfulness Verification Core(実装、実Model不使用)

D0102.4/D0102.4A(`READY_FOR_IMPLEMENTATION`)で確定した設計の
Deterministic半分をそのままcode化した。新規Module
`lib/disclosures/faithfulness.py`(1本のみ)・新規Test
`13_tests/test_faithfulness.py`(44 Test関数)を追加。**実Model/Vendor
SDKへの接続はこのModuleに一切存在しない**(`MODEL_CALL_SITES = 0`、
Grepで確認済み)。`lib/disclosures/normalization.py`・`semantic_
claims.py`・`candidate_extraction.py`はいずれも無変更(Frozen)。

### 実装した型(D0102.4 §7、最小限の新設)

`FaithfulnessDimension`(8軸、Frozen)・`FaithfulnessDimensionOutcome`
(PASS/FAIL/AMBIGUOUS/NOT_APPLICABLE)・`FaithfulnessCheckMethod`
(DETERMINISTIC/MODEL、本Roundでは常にDETERMINISTICのみ生成)・
`FaithfulnessReasonCode`(Closed StrEnum、D0102.4.1の最小列挙+
`BUSINESS_RISK_TAXONOMY_INELIGIBLE`を1件追加、Test #24で実使用)・
`FaithfulnessVerificationStatus`(`SUCCESS`/`CANDIDATE_INTEGRITY_
FAILED`/`SOURCE_REVALIDATION_FAILED`を本Roundで実際に生成、
`VERIFIER_CONTRACT_VIOLATION`/`VERIFIER_ERROR`はD0102.4.2向けに
Schemaへ既に含めるが未到達)・`FaithfulnessDimensionResult`(frozen
dataclass、Strict Runtime型検証、自由文字列Reasonを持たない)・
`FaithfulnessVerificationResult`(frozen dataclass、
`verification_version`+`verified_at`必須[D0102.4A修正4]、
`overall_outcome: FaithfulnessOutcome | None`のStatus/Outcome
Invariant強制)。既存`FaithfulnessOutcome`/`AiDerivedProvenance`は
無変更のまま再利用(重複型を作っていない)。

### Gate順序(D0102.4 §9/§10)

Candidate Integrity Gate(`isinstance(candidate, SemanticClaimCandidate)`、
不正Objectは`CANDIDATE_INTEGRITY_FAILED`・`overall_outcome=None`) →
Source Revalidation Gate(`revalidate_evidence_span() ==
RevalidationResult.VALID`をVerification直前に必須再実行、Extraction
時点のValidationを信頼しない、`SemanticClaimSchemaError`も
`SOURCE_REVALIDATION_FAILED`へ変換) → Deterministic Dimension
Checks(8軸) → Deterministic Aggregation → `FaithfulnessVerification
Result(status=SUCCESS)`。

### Direction Consistency(D0102.4A修正1、9番目のDimensionは追加せず)

`_check_direction_consistency()`が`PROPOSITION_IDENTITY`の一部として
実装。増加Marker(`増加`/`増収`/`上昇`)・減少Marker(`減少`/`減収`/
`低下`)の狭いVocabularyのみ使用、両方同時検出時は「単一の明確な
Marker無し」として`None`扱い(保守的単純化)。`改善`は意図的に
Marker Listから除外し、単体でINCREASEへ変換しないことをTestで直接
確認した(`test_improvement_word_alone_does_not_imply_increase`)。

### Quantity Parser(D0102.4.1 §15、Decimal専用)

`_ParsedQuantity`(private dataclass)+`_try_parse_quantity()`で
`4.0%`・`△3.7%`・`△950億円`・`950億円`・`2兆4,642億円`・`18万8千台`
等をDecimal比較専用表現へ変換する(Source Text自体は一切変更しない)。
数値・符号・単位/Percentを区別して比較する
`_match_quantity_against_evidence()`は、QUANTITY_INVENTED/VALUE_
MISMATCH/UNIT_MISMATCH/SIGN_MISMATCHを以下の優先順位で判定する:
①同じ単位Categoryかつ同じ値→一致、②同じ単位Categoryだが符号違いの
絶対値一致→SIGN_MISMATCH、③同じ単位Categoryだが値が違う→VALUE_
MISMATCH、④単位Categoryは違うが生の数値が一致→UNIT_MISMATCH、
⑤いずれも該当なし→INVENTED。実装中に「950億円 vs 950%」(同じ桁の
数字だが桁の実際の大きさが全く異なる)はUNIT_MISMATCHではなく
INVENTEDと判定されることをTest過程で確認し(意図した挙動、`同じ生の
数値`という定義上、Scale適用後の実値が一致しない限りUNIT_MISMATCH
とは判定しない)、UNIT_MISMATCH専用Testは同じScaleを持たない例
(`500台` vs `500円`)へ差し替えた。

### Negation/Causal/Certainty/Temporal(D0102.4.1 §17-§20、Marker Tier)

Negationは`ない`/`ありません`/`なかった`/`認められない`/`変更はない`の
出現回数(2件以上は`NEGATION_AMBIGUOUS`、1件のみで両側の有無が食い違えば
`NEGATION_INVERTED`)。Causal StrengthはTier付きMarker(`唯一の原因`>
`主に`>`一因`/`寄与`>`などにより`/`影響`)、Certainty/CommitmentはD0102
(D0102.1)で既に確定済みのEpistemic Tier(`可能性がある`/`見込み`/
`予想`、Marker不在側はHedge無し=最高Tierとして比較)+Commitment Tier
(`検討`/`予定`/`決定`/`実施`、Marker不在は0として比較)の独立2軸。
Temporal ScopeはHISTORICAL(`当中間連結会計期間`/`当連結会計年度`/
`前年同期`/`現在`)/FUTURE(`今後`/`翌期`/`将来`/`継続的`)の2 Rank
Mapping、Rank相違はCategory Mismatch。いずれも「Marker語彙が両側に
無ければNOT_APPLICABLE、片側のみにあればAMBIGUOUS、両側にあり
Tier/Category上方書き換えを検出できればFAIL」という一貫した構造。

### Subject/Scope/Proposition Paraphrase(D0102.4.1 §21/§22、疑似Deterministic化せず)

`SUBJECT_ATTRIBUTION`/`SCOPE`は「Candidate TextがEvidence Textの
部分文字列として一致する場合のみTrivial PASS、それ以外は常に
`AMBIGUOUS`(`SEMANTIC_VERIFICATION_REQUIRED`)」という2値Logicのみ
実装した(D0102.4の一般NOT_APPLICABLE原則をこの2軸へ本Roundでは
適用しない、Scope修飾語の有無自体の判定にSemantic Judgmentが必要
なため、D0102.4.2でModel-assisted Verifierが揃ってから導入する)。
`PROPOSITION_IDENTITY`の一般的なProposition同一性(Paraphrase)判定も
同様、Exact Match以外は常にAMBIGUOUS(D0102.4 §22)。

### Claim-Type Structural Eligibility(D0102.4A修正5)

`BUSINESS_RISK`のみ既存`BUSINESS_RISK_ELIGIBLE_TAXONOMY_NAMES`
(`candidate_extraction.py`、再利用のみ、重複Allowlistは作っていない)
による判定可能。他5 Claim TypeはD0102.4.1時点でDeterministicな
Structural Eligibility判定手段が無いため、`PROPOSITION_IDENTITY`は
常に`AMBIGUOUS`側へ倒れる。結果として**D0102.4.1時点で`ACCEPT`へ
到達しうるのは実質`BUSINESS_RISK`(かつAllowlist対象Taxonomy)の
Candidateのみ**であることをTest(`test_fully_consistent_business_
risk_candidate_accepts`)で直接確認した——これは意図した保守的挙動
であり(Automation NOT_READY、実Model無しでACCEPT範囲を広げない)、
バグではない。

### Claim-Type別必須軸のOverride(D0102.4 §25)

`_REQUIRED_DIMENSIONS_BY_CLAIM_TYPE`(6 Claim Type × 該当軸)を実装し、
該当軸がNOT_APPLICABLEになる場合はAMBIGUOUS(Dimension固有の
`_REQUIRES_SEMANTIC_REVIEW`Reason Code、QUANTITYのみ専用Codeが無い
ため`SEMANTIC_VERIFICATION_REQUIRED`へFallback)へ上書きする。「表を
満たすためだけにPASSを捏造しない」というD0102.4.1 §24の制約を
`_apply_required_dimension_override()`で機械的に強制する。

### Aggregation(D0102.4 §15、Hidden Weighting無し)

`_aggregate()`が4段階Ruleをそのまま実装: ① Hard-Fail軸
(PROPOSITION_IDENTITY/SUBJECT_ATTRIBUTION/NEGATION/QUANTITY)の
いずれかがFAIL→即REJECT。② Soft軸(SCOPE/CAUSAL_STRENGTH/
CERTAINTY_AND_COMMITMENT/TEMPORAL_SCOPE)のDeterministic FAIL→
REJECT。③ いずれかがAMBIGUOUS、またはSoft軸のModel-Only FAIL(本
Roundでは到達しない、D0102.4.2向けに実装のみ用意)→REVIEW_REQUIRED。
④ それ以外→ACCEPT。Deterministic Hard-FailがAMBIGUOUSと同時に存在
する場合でもREJECTが優先されること(REVIEWへ緩和されないこと)を
`test_17_deterministic_hard_fail_overrides_ambiguous_review`で直接
確認した。

### candidate_reference(D0102.4A修正3、既存Identity Algorithm無変更)

`compute_candidate_reference()`は`evidence_span_identity_fields()`
(既存関数、再利用)+`claim_type`+`normalized_claim_text`+`direction`
から`CANDREF_`Prefixで導出する。`claim_id`/`semantic_identity_key`
とは異なるHash Input(`direction`を含み`schema_version`を含まない)・
異なるPrefixであり、既存`compute_semantic_identity_key()`/
`compute_claim_id()`は1行も変更していない。`verification_version`/
`verified_at`/`verification_provenance`はHash Inputに一切含めない
(D0102.4A修正3で確定済み)。

### Verification Provenance / PIT境界(D0102.4A修正4)

`verified_at`(UTC・tz-aware必須、他TZは`FaithfulnessSchemaError`)・
`verification_version`(既定`DETERMINISTIC_FAITHFULNESS_VERSION =
"faithfulness-det-v1"`)を必須Fieldとして実装した。Deterministic-Only
Success時は`verification_provenance=None`を`__post_init__`で強制
(Model-assisted Checkが1件も無いのに`AiDerivedProvenance`が設定
されていればSchema Errorとして拒否)。`FaithfulnessVerificationResult`
のField名一覧に`market_public_at`/`provider_available_at`/
`available_at`が存在しないことをTestで構造的に確認した
(`test_verified_at_never_used_as_pit_availability_field_name`)。
`VERIFICATION_TIMESTAMP_IS_NOT_PIT_AVAILABILITY = TRUE`をModule
Docstringに明記(D0102の`EXTRACTION_TIMESTAMP_IS_NOT_PIT_
AVAILABILITY = TRUE`と対になる命名Invariant)。

### Promotion / Evidence統合(未実装、D0102.4.2のScope)

`build_semantic_claim()`はこのModuleから一切呼び出していない
(`PROMOTION_IMPLEMENTED = NO`)。`EvidenceRecord`/`EvidenceRelation`/
`ResearchArtifact`統合・Bull/Base/Bear・Expected Return・Decision・
Portfolio・Automation Orchestratorはいずれも未実装。

### Test Matrix(44 Test関数、指定された24件を全てCover)

`13_tests/test_faithfulness.py`に指定された24 Test Caseを全て実装
した上で、Dimension単体の境界(NOT_APPLICABLE/AMBIGUOUS遷移・
Claim-Type必須Override・candidate_reference決定性・PIT Field名
非存在)を追加Testとして補強した(「Add more only where implementation
exposes meaningful boundaries」)。実装中に1件のTest前提の誤り
(QUANTITY_UNIT_MISMATCHの想定Pair)を発見・修正した(上記Quantity
Parser節参照)。

### Static Gates / Regression

`ruff check`/`ruff format --check`: 新規2 File(`lib/disclosures/
faithfulness.py`・`13_tests/test_faithfulness.py`)いずれもPass。
`mypy --strict`(`lib/disclosures/faithfulness.py`のみ): Success, no
issues found in 1 source file。Targeted Pytest: `test_faithfulness.py`
(44 Test)・`test_disclosures_semantic_claims.py`・`test_candidate_
extraction.py`・`test_disclosures_normalization.py`合計**189 Test
全てPass**(既存Test無変化・無退行、Frozen Boundary無変更を実測で
確認)。Full Repository Suite/H0001はいずれも実行していない。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/lib/disclosures/faithfulness.py`(新規)・
`Japanese_Equity_Lab/13_tests/test_faithfulness.py`(新規)・この
DECISIONS.md追記をCommit対象とする。`lib/disclosures/normalization.py`
・`semantic_claims.py`・`candidate_extraction.py`・その他既存
`lib/`・既存`13_tests/`はいずれも無変更。`AUTOMATION_READINESS =
NOT_READY`のまま(変更なし)。H0001は実行していない。次Round
(未着手)はModel-assisted Verifier実装(D0102.4.2)。

## DEV-HOOK-01 — Post-Edit Hook Python Toolchain調査 + ruff.exe直接呼び出し化

### 背景

Post-Edit Fast Gate(`.claude/hooks/post_edit_quality_gate.sh`、D0098
Layer A)が「HookはFast Gateの失敗を報告するが、同じFileに対する手動
`ruff check`/`ruff format --check`は成功する」という再現性の低い
症状を繰り返しているとの指摘があり、原因調査+開発環境固有の実行問題
のみの修正を行った。

### 調査結果: Hook自体の欠陥は再現できなかった

実際のClaude Code PostToolUse呼び出しを模したStdin JSON(`tool_input.
file_path`にRepository Root配下の実File[`C:\Users\白川正威\shoui-\...`
のようなJapanese文字を含む実際のWindows Path]を指定)を複数パターン
(最小Payload・Session/Cwd/Tool Name/Tool Response等を含むFull
Payload)で構築し、`bash .claude/hooks/post_edit_quality_gate.sh`へ
直接投入して検証した。いずれのCaseでも:

- `.venv/Scripts/python.exe`が正しく解決される。
- `tool_input.file_path`(Japanese文字を含むPathを含む)が正しく
  抽出される。
- `ruff check`/`ruff format --check`の結果が、同じFileへの手動実行
  結果と完全に一致する(Cleanな既存Fileでは常にPASS、意図的に
  壊したFileでは常に正しくFAILし、実際のRuff Diagnosticsが出力
  される)。
- 非`.py`File・Repository外Path(Scratchpad等)はいずれも正しく
  skip(exit 0)される。

**調査中に判明した1件の自己誘発的な誤検出**: 最初の再現試行で
「Hookへの入力Payload自体」を`.venv/Scripts/python.exe -c "print(json.
dumps(...))"`のText Mode Stdout経由で生成したところ、`sys.stdout.
encoding`がこの環境では既定で`cp932`であることが判明し、Payload内の
Japanese文字(白川正威)がHookへ渡る**前**にCP932へ文字化けしていた
(Hook自身のBugではなく、調査用Test Fixtureの生成方法自体の不備)。
`sys.stdout.buffer.write(value.encode("utf-8"))`(Bytes明示Write)で
再生成したPayloadでは問題なく動作した。**Hook自身のfile_path抽出
Logicは既にこの落とし穴を回避する設計になっている**(Stdin全体を
Temp Fileへ一度書き出し、Python側で`rb`+明示`.decode("utf-8")`する
既存実装、Script冒頭のComment参照)——直していない。

`ROOT_CAUSE`: **再現できなかった**。報告された症状は、恐らく
複数StepにわたるFile編集の途中経過(1回のEdit直後に一時的な
Ruff Violationが存在し、直後の別Editで修正した)を、離れたTimingで
の手動再確認と比較したことによる見かけ上の不一致であった可能性が
高いが、これを確定的に証明する記録は無い。

### 適用した変更(欠陥修正ではなく、事前承認済みの強化)

Task指示(§5「If ruff has its own executable in the venv, prefer
calling that directly instead of `python -m ruff`」)に基づき、
欠陥の有無に関わらず正当な改善として、Ruff呼び出しを`.venv/Scripts/
ruff.exe`(POSIX Venvでは`.venv/bin/ruff`)へ直接切り替えた
(Python Module経由`"$PY" -m ruff`は、専用Executableが見つからない
場合のみFallbackとして維持、Global Pythonへの切り替えはこれまで通り
一切行わない)。

実測(同一File、3回平均): `"$PY" -m ruff check`が約0.20秒/回、
`.venv/Scripts/ruff.exe check`が約0.05秒/回(約4倍高速)。Hookは
Ruffを1回のEditにつき2回(`check`+`format --check`)呼ぶため、
1回のEditあたり約0.3秒の短縮+ `python.exe`起動2回分の排除
(D0098の「Fast Execution」要件、`python.exe`解決経路自体を減らす
ことで将来のToolchain解決問題の発生面積も縮小する)。

### D0098/D0098.1 Invariant(維持を確認、いずれも無変更)

変更後のFileを再読し、以下を目視確認した: 変更対象File限定(`file_
path`単体のみ)・Repository外Scratchpad Skip・`ruff check`+`format
--check`のみ(mypy/pytest呼び出し無し)・Repository全体Scan無し・
自己再起動(Recursion)無し・Global Python Fallback無し
(`.venv/Scripts/ruff.exe`が見つからない場合も`"$PY" -m ruff`への
Fallbackのみで、Global Pythonへは切り替わらない)。

### Windows Path Safety

Repository Path自体がJapanese文字を含む(`C:\Users\白川正威\shoui-`)
ため、`repo_root`をArgvとして`.venv/Scripts/python.exe`(Native
Windows Exe)へ渡した際にMSYS/Git Bashが文字化けさせないかを個別に
検証した——`sys.argv[1].encode("utf-8").hex()`で実際のByte列を確認し、
正しいUTF-8 Byte列(`白川正威`の正しいEncoding)がそのまま渡っている
ことを確認した(Argv経路のCorruptionは無い、問題は前述のText Mode
Stdout生成側にのみあった)。既存Scriptの全Executable/File Path参照は
既に適切にQuoteされている(`"$PY"`・`"$file_path"`・`"$RUFF"`等、
今回追加した`$RUFF`も同じQuoting Patternを踏襲)。

### Test Matrix(手動実行、実際のHook Scriptに対して)

| Case | 期待 | 実測 |
|---|---|---|
| 有効な既存.py File(Japanese Path含む) | ruff.exe経由でPASS | PASS(Exit 0) |
| 非.py File(DECISIONS.md) | Silent Skip | Skip(Exit 0、無出力) |
| Repository外Path(Scratchpad) | Skip + Message | Skip(Exit 0、Message出力) |
| 意図的に壊した.py File | 実Diagnosticsと共にFAIL | FAIL(Exit 2、I001/F401/unformatted等の実際のRuff出力) |

### Persistence / Commit対象・Scope

`.claude/hooks/post_edit_quality_gate.sh`(Ruff直接Executable解決へ
変更)・このDECISIONS.md追記のみ。`lib/*`・`scripts/*`・`13_tests/*`・
投資Logic・Faithfulness Code・J-Quants Codeはいずれも無変更。H0001は
実行していない。

## D0102.4.1.1 — Deterministic Faithfulness Closure Fix(F01-F06)

### 背景・重要な手続き上の注記

このRoundはCodex Adversarial Auditの指摘(F01-F06)を閉じる指示として
与えられたが、**このSession自身は元のCodex Audit Reportの本文を一度も
受け取っていない**(F01-F06それぞれの1行Titleのみが指示文中に含まれて
いた)。そのため本Roundでは、各Titleを手がかりに`lib/disclosures/
faithfulness.py`(D0102.4.1、Commit `4edb260`)の実Codeを直接読み、
各Finding候補について**実際に問題を再現する具体的なInput/Output**を
先に確認してから修正した(推測でCodeを書き換えていない)——各Fixに
対応するReproduction Testを`13_tests/test_faithfulness.py`へ追加し、
Fix前に実際にBugを再現し、Fix後にPublic Entrypoint(`verify_candidate_
deterministically()`、F06のみSchema Constructor直接)経由でClosedを
確認した。

### F01 — Overlapping Negation Markers(CLOSED)

**再現**: `_NEGATION_MARKERS`の`ない`は`変更はない`/`認められない`の
部分文字列であるため、旧`_negation_marker_count()`(`str.count()`の
単純合算)は同一箇所を2重にCountしていた。実測: `重要な変更はない。`
→ Count=2(`ない`×1+`変更はない`×1、実際の否定表現は1件のみ)。この
誤Countにより、否定を1件しか含まないTextがNEGATION_AMBIGUOUSへ
誤って倒れうる状態だった。

**修正**: 長いMarkerを先に試す1本の結合Regex(`re.finditer()`、
Non-Overlapping Match)へ置き換え、同一箇所の二重Countを構造的に防いだ。

**確認**: `test_f01_overlapping_negation_markers_no_longer_double_
counted`・`test_f01_overlapping_negation_marker_ninth_word_also_fixed`
がPASS(単一否定表現がPASSと正しく判定される)。既存の真の二重否定
Test(`test_f01_genuine_double_negation_still_ambiguous`)も維持され、
Fixが過剰に緩くなっていないことも確認した。

### F02 — ASCII Minus / Unsafe Partial Numeric Extraction(CLOSED)

**再現**: 旧`_QUANTITY_SPAN_RE`/`_try_parse_quantity()`は負号として
`△`のみを認識していた。`-950億円`のようにASCII Minus(`-`)が前置
される場合、Regex Engineが認識できない`-`を単に読み飛ばし、残りの
`950億円`のみを**符号を落とした正の数量**として抽出していた(実測:
`_find_quantities('利益は-950億円となった。')` → `value=95000000000`
[符号無し]、実際の値の符号がSilentに破棄されるUnsafe Partial
Extraction)。

**修正**: `-`(ASCII)/`－`(全角)を`△`と同じ負号として認識するよう
Span Regex・Sign判定を拡張し、さらに「認識済みのSign/数字文字の直後
から始まるMatch」を否定Lookbehindで拒否することで、未知のPrefixを
黙って読み飛ばして部分一致することを構造的に防いだ。

**確認**: `test_f02_ascii_minus_sign_is_parsed_not_silently_dropped`
(符号込みで正しくPASS)・`test_f02_ascii_minus_sign_mismatch_now_
detected`(符号を落としたCandidateが今はQUANTITY_SIGN_MISMATCHで
正しくFAIL・Overall REJECTになることを直接確認)・`test_f02_
fullwidth_minus_sign_also_recognized`がPASS。

### F03 — Cross-Proposition Quantity Borrowing(CLOSED)

**再現**: 旧`_match_quantity_against_evidence()`はCandidateの数量が
Evidence中の**どこかに**同じ値で存在すれば一致(PASS相当)としていた。
実測: Evidence`売上高は4.0%増加し、営業利益は12.0%減少した。`に対し、
Candidate`売上高は12.0%増加した。`(無関係な営業利益の12.0%を売上高の
数値として無断Borrowし、さらに方向も反転)が`match result: None`
(=PASS扱い)を返していた。

**修正**: `_match_quantity_against_evidence()`をTupleではなく
`(FaithfulnessDimensionOutcome, FaithfulnessReasonCode)`を返すよう
拡張し、Evidence中の同一Category(単位/Percent種別)に**複数の異なる
値**が存在する場合、値が一致していても`AMBIGUOUS`
(`SEMANTIC_VERIFICATION_REQUIRED`)へ倒すようにした(新しいDimensionは
追加していない、既存QUANTITY軸内部のLogic強化のみ)。Category内の値が
単一であれば引き続き曖昧さなくPASSする。

**確認**: `test_f03_cross_proposition_quantity_borrowing_no_longer_
passes`(AMBIGUOUS・Overall REVIEW_REQUIREDへ変化)・`test_f03_single_
quantity_in_category_still_passes_confidently`(単一数量Caseの
PASSは維持)。

### F04 — Mixed / Negated Direction Markers(CLOSED)

**再現**: `増加しなかった`(否定形)にも`増加`という部分文字列が含まれる
ため、旧`_explicit_movement_marker()`はEvidenceが増加を**否定**して
いるにもかかわらず`evidence_marker=INCREASE`と誤検出していた(実測:
`_explicit_movement_marker('売上高は増加しなかった。')` →
`ClaimDirection.INCREASE`、本来は「明確なMarker無し」であるべき)。

**修正**: Marker出現ごとに直後が`しなかった`/`しない`/`しませんでした`/
`しません`等の既知の否定Suffixで始まっていないかを確認する
`_has_unnegated_marker()`を新設し、否定形の出現のみを除外した
(Marker語彙+隣接する既知の否定活用形のみを見る決定論的Pattern、
汎用日本語NLPは追加していない)。同一Marker語に肯定形・否定形の出現が
混在するCaseでも、肯定形の出現が正しく検出される。

**確認**: `test_f04_negated_increase_marker_no_longer_matches_
increase_direction`(AMBIGUOUS・DIRECTION_REQUIRES_SEMANTIC_REVIEWへ
変化)・`test_f04_mixed_marker_occurrences_uses_the_unnegated_one`
(Mixed CaseでもPASS)。

### F05 — Multi-Temporal False Rejection(CLOSED)

**再現**: 旧`_temporal_category()`はTextから最初に一致した
Categoryのみを返していた。実績報告(HISTORICAL)と先行き言及(FUTURE)を
同一Text内に併記するEvidence(例:「当中間連結会計期間の実績を踏まえ、
今後も同様の傾向が続く見通しである。」、実務上一般的なPattern)は
HISTORICALへ収斂し、Evidence自身がFUTURE言及も含んでいるにも
かかわらず、FUTURE Candidateが誤ってTEMPORAL_CATEGORY_MISMATCHで
FAILしていた(実測確認済み)。

**修正**: `_temporal_category()`を`_temporal_ranks_present()`
(Text中に現れる**全て**のRankを`frozenset[int]`で返す)へ置き換え、
判定をRank集合同士のIntersectionへ変更した(Evidenceが複数のRankを
含む場合、Candidateのrankがそのいずれかと一致すればPASS)。既存
Marker Listをそのまま複数一致させるのみで、汎用NLPは追加していない。

**確認**: `test_f05_multi_temporal_evidence_no_longer_falsely_
rejects_future_candidate`(PASSへ変化)・`test_f05_genuinely_
unsupported_future_claim_still_rejects`(FUTURE言及が皆無のEvidenceに
対する誤ったFUTURE主張は引き続き正しくFAIL、既存test_15と同型の
回帰確認)。

### F06 — FaithfulnessVerificationResult Runtime Validation(CLOSED)

**再現(Code Review、実際にConstructorへ不正な値を渡して確認)**:
`FaithfulnessVerificationResult.__post_init__()`は`status`/
`overall_outcome`/`verified_at`のみ型検証しており、`dimension_
results`がTuple以外(List等)・要素が`FaithfulnessDimensionResult`
以外・同一Dimensionの重複Entry・`candidate_reference`/`verification_
version`が非str・`verification_provenance`が`AiDerivedProvenance`
以外・`reason`が非strのいずれも検出せずConstruction可能だった
(既存`SemanticClaimCandidate.__post_init__()`等が確立しているRuntime
型検証Patternが、この新設Typeには未適用だった)。

**修正**: 上記7項目全てについてConstructor Level(`__post_init__`)での
Runtime型検証を追加した(新しいField・新しいSemanticsは追加せず、
既存Fieldの型安全性を強化するのみ)。

**確認**: `test_f06_dimension_results_must_be_a_tuple`・`test_f06_
dimension_results_elements_must_be_dimension_result_type`・`test_f06_
duplicate_dimension_entries_rejected`・`test_f06_candidate_reference_
must_be_str`・`test_f06_verification_version_must_be_str`・`test_f06_
verification_provenance_must_be_ai_derived_provenance_type`・`test_f06_
reason_must_be_str_or_none`がいずれも期待通り`FaithfulnessSchemaError`
を送出することを確認。`test_f06_valid_construction_with_dimension_
results_still_succeeds`で正当なConstructionが壊れていないことも確認。

### Closure Summary

```
F01 CLOSED
F02 CLOSED
F03 CLOSED
F04 CLOSED
F05 CLOSED
F06 CLOSED
```

HIGH Findingが未Closeのまま残っている項目は無い。

### Architecture再Openなし(確認)

Model-assisted Verifier・新Dimension・汎用日本語NLP・Promotion
Helper・Evidence統合・Automationのいずれも追加していない。既存8軸
(`FaithfulnessDimension`)・既存Aggregation Rule(Hard-Fail Dimension
集合・Soft-Fail Dimension集合)・既存Gate順序(Candidate Integrity →
Source Revalidation → Deterministic Checks → Aggregation)はいずれも
無変更。`MODEL_CALL_SITES = 0`のまま(Grep再確認済み)。

### Static Gates / Regression

`ruff check`/`ruff format --check`(`lib/disclosures/faithfulness.py`・
`13_tests/test_faithfulness.py`): 両File Pass。`mypy --strict`
(`lib/disclosures/faithfulness.py`): Success, no issues found in 1
source file。Targeted Pytest: `test_faithfulness.py`(64 Test、既存44+
新規20)・`test_disclosures_semantic_claims.py`・`test_candidate_
extraction.py`・`test_disclosures_normalization.py`合計**209 Test
全てPass**(既存Frozen Boundary無変更・無退行)。Full Repository
Suite/H0001はいずれも実行していない。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/lib/disclosures/faithfulness.py`(F01-F06修正)・
`Japanese_Equity_Lab/13_tests/test_faithfulness.py`(F01-F06
Reproduction Test追加)・このDECISIONS.md追記のみ。`lib/disclosures/
normalization.py`・`semantic_claims.py`・`candidate_extraction.py`・
その他既存`lib/`・既存`13_tests/`(faithfulness以外)はいずれも
無変更。`PROMOTION_IMPLEMENTED = NO`・`EVIDENCE_INTEGRATION = NO`・
`AUTOMATION_READINESS = NOT_READY`のまま(変更なし)。H0001は実行して
いない。

## D0102.4.1.2 — Final Deterministic Faithfulness Closure(F02/F04/F05)

### 背景

D0102.4.1.1(Commit `ac7d451`)のClosureに対する狭Scope Narrow Codex
Adversarial Re-Audit(D0102.4.1.1.1相当のNarrow Closure Audit)により、
F01/F03/F06はCLOSED、F02/F04/F05は**Public Entrypoint経由で実際に
到達可能なFalse ACCEPT/不当なPASSが残っている**として再OPENと判定
された。本Roundはこの3件のみをFixするNarrow Correctness Roundであり、
F01/F03/F06のLogicおよび8軸Architectureそのものには一切手を入れて
いない。

適用した共通原則: `PRESENCE_IS_NOT_PROPOSITION_BINDING = TRUE`
——EvidenceSpan中のどこかにMarker/数量/時制表現が存在することは、
Candidateが表すPropositionにそれが帰属することを一切証明しない。
Deterministicに局所的なBindingを証明できない場合は必ず`AMBIGUOUS`
(`REVIEW_REQUIRED`)へFail Closedする(汎用日本語NLPは追加しない)。

### F02 — Unsafe Partial Numeric Extraction(再OPEN→CLOSED)

**再現(再Audit実測)**: `_QUANTITY_SPAN_RE`の否定Lookbehindは数字・
既知Sign文字の直後からのMatch開始のみを拒否しており、Comma直後は
拒否対象に含まれていなかった。Malformed Comma区切りの`1,23円`
(Comma後が3桁でない)に対し、厳密Regexの`+`繰返しGroupが`1`のみで
Backoffし、その後Suffix不一致でMatch全体が失敗、Regex Engineが
Comma直後から再Matchして`23円`だけを独立した正当な数量として抽出
していた。実測で`verify_candidate_deterministically()`を通し、
Evidence`損失は1,23円になる可能性がある。`・Candidate(そのTailの
Exact Quote)`23円になる可能性がある。`が`overall_outcome=ACCEPT`に
到達することを確認した(先頭`1,`がSilentに破棄され、Fabricateされて
いない値の一致という誤った確信でACCEPTしていた)。

**修正**: 厳密Parser用Regexとは別に、より緩いCharacter Class(全角
数字・任意桁のComma区切り・未対応Scale Kanji`百`/`十`を許容)で
「数量らしいSpan全体」を検出する`_NUMERIC_LOOKING_SPAN_RE`+
`_has_unparsed_numeric_content()`を新設した。緩いSpanが厳密Parserの
一致Spanと完全一致しない箇所が1件でもあれば、`_check_quantity()`は
(a)両側とも厳密Tokenが皆無なら`NOT_APPLICABLE`ではなく`AMBIGUOUS`
(新設`UNPARSED_NUMERIC_CONTENT` Reason Code)へ、(b)厳密Token同士が
偶然PASSしていてもFAIL判定の直後・既存AMBIGUOUS集約の直前で同じく
`AMBIGUOUS`へ倒すよう変更した(既存の`QUANTITY_INVENTED`/`_MISMATCH`
系FAIL判定は一切変更せず、FAILが引き続き最優先)。汎用Locale数値
Parserは実装していない。

**確認**: `test_d0102412_f02_1`(ASCII Minus Sign Mismatch、既存
Behavior無変更でREJECT維持)・`test_d0102412_f02_2`(Malformed Comma
Numeral、`QUANTITY=AMBIGUOUS/UNPARSED_NUMERIC_CONTENT`・
`overall≠ACCEPT`)・`test_d0102412_f02_3`(全角`４.０％`)・
`test_d0102412_f02_4`(未対応`3百万円`)がいずれも期待通り
Fail Closedすることを確認。上記のFull ACCEPT Exploit再現Scriptを
Fix後に再実行し、`overall_outcome`が`REVIEW_REQUIRED`
(`QUANTITY=AMBIGUOUS/UNPARSED_NUMERIC_CONTENT`)へ変化したことを
Public Entrypoint経由で直接確認した(pytestのみに頼らず確認)。

### F04 — Mixed Direction Silent PASS(再OPEN→CLOSED)

**再現(再Audit実測)**: 旧`_explicit_movement_marker()`は「Marker
無し」と「増加/減少Marker双方が存在(混在)」という意味的に異なる
2状態をどちらも`None`へCollapseしていた。`_check_direction_
consistency()`は`evidence_marker is None`かつ`direction=UNSPECIFIED`
の場合にAMBIGUOUS分岐が一つも発火せずTrivial PASSへ落ちる構造で
あったため、混在Evidence(例:「売上高は増加し、利益は減少する
可能性がある。」)をVerbatim QuoteしたCandidate(`direction=
UNSPECIFIED`)が、BUSINESS_RISK Eligible Taxonomyの下で`PROPOSITION_
IDENTITY=PASS`・`overall_outcome=ACCEPT`に到達することを実測確認
した(Deterministic Subject-to-Direction Bindingが存在しないにも
かかわらずSilent ACCEPTしていた)。

**修正**: 内部専用のClosed State`_MovementState`(`NONE`/`INCREASE`/
`DECREASE`/`MIXED`、新しい`FaithfulnessDimension`は追加しない)を
新設し、`_movement_state()`が増加/減少Marker双方の存在を`MIXED`
として明示的に区別するよう変更した。`_check_direction_consistency()`
に`movement == MIXED`の専用分岐を追加し、`candidate.direction`の値に
かかわらず(UNSPECIFIED/INCREASE/DECREASEいずれでも)常に`AMBIGUOUS`
(`DIRECTION_REQUIRES_SEMANTIC_REVIEW`)へFail Closedするよう変更した。
既存の否定Suffix除外Logic(`_has_unnegated_marker()`、F04 D0102.4.1.1
部分)・単一明確Markerに対するPASS/FAIL判定はいずれも無変更。

**確認**: `test_d0102412_f04_5`(混在+UNSPECIFIED→REVIEW_REQUIRED)・
`test_d0102412_f04_6`(混在+INCREASE→AMBIGUOUS)・`test_d0102412_f04_7`
(否定+INCREASE→引き続きAMBIGUOUS、既存Fix無退行)・`test_d0102412_
f04_8`(単一明確なINCREASE→引き続きPASS)・`test_d0102412_f04_9`
(明確な矛盾→引き続きFAIL/REJECT)。Full ACCEPT Exploit再現Scriptを
Fix後に再実行し、`overall_outcome`が`REVIEW_REQUIRED`
(`PROPOSITION_IDENTITY=AMBIGUOUS/DIRECTION_REQUIRES_SEMANTIC_REVIEW`)
へ変化したことをPublic Entrypoint経由で直接確認した。

### F05 — Temporal Borrowing(再OPEN→CLOSED)

**再現(再Audit実測)**: D0102.4.1.1で導入された`_temporal_ranks_
present()`はEvidence全体からRank集合を返し、`_check_temporal_scope()`
は全体Rank集合同士のIntersectionが非空であれば無条件にPASSしていた。
このため、Evidence中の**無関係な別Proposition**に係るFUTURE Marker
(`今後`)が、Candidateの主張する別PropositionのFUTURE Scopeを誤って
証明してしまう(実測: Evidence`現在の販売は堅調である。今後、別事業
では損失が生じる可能性がある。`・Candidate`今後、販売は堅調である。`
に対し`TEMPORAL_SCOPE=PASS/NO_ISSUE_DETECTED`)。この特定の実測Case
ではCERTAINTY_AND_COMMITMENT側の偶発的なFAIL[同種のWhole-Text Marker
借用、下記Residual Risk参照]がOverallをREJECTへ救っていたが、
TEMPORAL_SCOPE自体のFalse PASSは`verify_candidate_deterministically()`
経由で再現確認された、Dimension単位の実バグだった。

**修正**: 句点(`。`)のみを境界とするConservative Sentence-Level
Split(`_split_into_clauses()`、依存構造解析・汎用NLPは実装しない)と、
既存の`in`によるExact Substring Containment(他Dimensionと同じ機構を
再利用、独自のFuzzy/数値内部開始判定は追加しない)を用いた
`_locally_bound_temporal_ranks()`を新設した。`_check_temporal_scope()`
は、Evidenceが複数のTemporal Category(`len(evidence_ranks) > 1`)を
含む場合のみ、全体Intersectionを「Signal」として扱うに留め、
Candidate Textが Evidence の単一Sentence-Level Clause内にExactに
Containされ、かつそのClause内のRankがCandidateのRankと一致する
場合に限り`PASS`とし、Local Bindingが証明できなければ`AMBIGUOUS`
(`TEMPORAL_REQUIRES_SEMANTIC_REVIEW`)へ倒す。Evidenceが単一Category
のみの場合(既存の大多数のCase)は従来のIntersection判定のみで
Aggregation・分岐構造は無変更。

**確認**: `test_d0102412_f05_10`(元のFalse Reject Repro、Candidateが
そのClause自身のためLocal Binding成立・`overall≠REJECT`維持、
D0102.4.1.1のClosureを退行させていないことを確認)・`test_d0102412_
f05_11`(Temporal Borrowing Repro、`TEMPORAL_SCOPE=AMBIGUOUS/
TEMPORAL_REQUIRES_SEMANTIC_REVIEW`・`overall≠ACCEPT`)・
`test_d0102412_f05_12`(純HISTORICAL Evidence+未対応FUTURE主張は
引き続きFAIL、既存test_15と同型の回帰確認)・`test_d0102412_f05_13`
(複数Temporal Category+Local Binding不成立→AMBIGUOUS、別Claim
Typeでの追加確認)。Public Entrypoint経由でTemporal Borrowing Repro
を再実行し、`TEMPORAL_SCOPE`が`PASS`から`AMBIGUOUS`へ変化したことを
直接確認した。

### Residual Risk(意図的に本Roundでは修正しない)

再AuditはCERTAINTY_AND_COMMITMENTにも同種のWhole-Text Marker借用
Pattern(Evidence全体から`_epistemic_tier_or_none()`/`_commitment_
tier_or_none()`をScanしており、無関係なPropositionのHedge Marker
[例: 上記F05実測Caseの「可能性がある」]がCERTAINTY判定に混入しうる)
が存在する可能性を指摘した。本Roundでは指示(§6)通りこれを新規Finding
としては扱わず、`_locally_bound_temporal_ranks()`のような共有Local
Binding Helperを自然に再利用してTrivialに解決できる範囲にも含めて
いない(CERTAINTY_AND_COMMITMENTのTier比較Logic自体は今回一切
変更していない)。将来のModel-Assisted Verifier Boundary(D0102.4.2
以降)導入時に、この境界も含めて再検討する対象としてここに記録する。
D0102.4.1.2時点でCERTAINTY_AND_COMMITMENTのArchitecture・Logicを
再Openしたことはない。

### Closure Summary(D0102.4.1.2時点)

```
F01 CLOSED(無変更、Smoke Test再確認のみ)
F02 CLOSED
F03 CLOSED(無変更、Smoke Test再確認のみ)
F04 CLOSED
F05 CLOSED
F06 CLOSED(無変更、Smoke Test再確認のみ)
```

### Architecture Guard(確認)

`MODEL_CALL_SITES = 0`・`PROMOTION_IMPLEMENTED = NO`・
`EVIDENCE_INTEGRATION = NO`・新しい`FaithfulnessDimension`追加数`0`・
汎用日本語NLP追加なし・`AUTOMATION_READINESS = NOT_READY`のまま
(いずれも変更なし、Grep/Diff再確認済み)。H0001は実行していない。

### Static Gates / Regression

`ruff check`/`ruff format --check`(`lib/disclosures/faithfulness.py`・
`13_tests/test_faithfulness.py`): 両File Pass。`mypy --strict`
(`lib/disclosures/faithfulness.py`): Success, no issues found in 1
source file。Targeted Pytest: `test_faithfulness.py`(**77 Test**、
既存64+新規13)・`test_disclosures_semantic_claims.py`・`test_
candidate_extraction.py`・`test_disclosures_normalization.py`合計
**222 Test全てPass**(F01/F03/F06のFrozen Boundary無変更・無退行を
含む)。Full Repository Suite/H0001はいずれも実行していない。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/lib/disclosures/faithfulness.py`(F02/F04/F05
修正のみ)・`Japanese_Equity_Lab/13_tests/test_faithfulness.py`
(F02/F04/F05 Reproduction Test追加)・このDECISIONS.md追記のみ。
`lib/disclosures/normalization.py`・`semantic_claims.py`・
`candidate_extraction.py`・その他既存`lib/`・既存`13_tests/`
(faithfulness以外)はいずれも無変更。`PROMOTION_IMPLEMENTED = NO`・
`EVIDENCE_INTEGRATION = NO`・`AUTOMATION_READINESS = NOT_READY`の
まま(変更なし)。H0001は実行していない。

## D0102.4.2 — Model-Assisted Faithfulness Verification + ACCEPT-only Promotion

D0102.4.1(Deterministic Core、`ac7d451`)とD0102.4.1.2(F02/F04/F05
Closure、`0f049e3`)は既にACCEPTED/FROZEN。本Roundはこれを一切書き換えず
(`verify_candidate_deterministically()`は無変更のまま既存Test 118件
[77+D0102.4.1.2の13を含む既存分]全てGreen)、D0102.4/D0102.4A
(`READY_FOR_IMPLEMENTATION`)で設計した第2Layer(Model-Assisted
Semantic Verification + ACCEPT-only Promotion)を`lib/disclosures/
faithfulness.py`へ追記実装した。`lib/disclosures/normalization.py`・
`semantic_claims.py`・`candidate_extraction.py`はいずれも無変更
(Frozen)。**実LLM/Vendor SDKへの接続はこのModuleに一切存在しない**
(`MODEL_CALL_SITES = 0`、`FaithfulnessVerifier.verify()`のCall Site
1箇所のみで、実装は本Round全体でDeterministic `FakeVerifier`のみ)。

### Verifier Protocol / Input(D0102.4 §11/§12)

`FaithfulnessVerifier`(Protocol、`verify(self, *, verifier_input:
FaithfulnessVerifierInput) -> object`)・`FaithfulnessVerifierInput`
(frozen dataclass、Runtime型検証あり)を設計通りの5 Field限定
Allowlistで実装した: `claim_type`/`normalized_claim_text`/
`direction`/`supporting_quote`/`taxonomy_element_name`のみ。
`candidate`/`evidence_span`をそのまま渡す経路は存在しない
(Ticker・企業名・市場価格・Valuation・Bull/Base/Bear・期待Return・
外部News・Document Identity Fieldはいずれも渡らない、Field名一覧を
Testで直接確認済み)。

### Model Output Contract(D0102.4 §14、Whole-Response-Fatal)

`candidate_extraction.py`と同型のWhole-Response-Fatal判定
(`_validate_verifier_response()`)を新設した。許可Key集合は厳密な
完全一致(`set(...) != 許可集合`)で判定するため、個別のForbidden
Fieldをいちいち列挙しなくても、Confidence Score・Rewritten Claim
(`corrected_claim_text`/`better_claim`/`summary`)・投資Sentiment・
Source Identity相当Field・その他未知Fieldはいずれも1つでも混入すれば
Response全体が`VERIFIER_CONTRACT_VIOLATION`になる。加えて Top-level
非dict・`dimensions`非list・重複Dimension・未知Dimension Enum・未知
Outcome Enum・未知Reason Code・要求した軸の欠落・要求していない軸の
混入・`NOT_APPLICABLE`禁止軸(PROPOSITION_IDENTITY等)へのNOT_APPLICABLE
指定、いずれも個別にTestで確認した(Model Contract Tests、13件)。
`overall_outcome`は契約違反時に必ず`None`(ACCEPTには一切到達しない)。

### Source Revalidation Timing(D0102.4 §9)

`verify_candidate_faithfulness()`はGate通過直後と、実際にModelを
呼び出す直前の**2箇所**で`revalidate_evidence_span()`を呼ぶ(後者は
前者から時間が経過していなくてもContractとして毎回明示的に再実行する)。
Stale EvidenceSpanの場合はいずれの箇所でも`SOURCE_REVALIDATION_FAILED`
になり、`FakeVerifier`のCall Counterで実際に0回であることを確認した
(`test_case_m_stale_evidence_span_blocks_model_call`・`test_source_
revalidation_occurs_before_model_call_stale_span_blocks_call`)。

### Deterministic/Model Merge・Unresolved Dimension判定(D0102.4 §15/§32)

既存`_check_proposition_identity()`等8軸のDeterministic Check本体は
1行も変更していない。新設`_determine_model_required_dimensions()`が
「Deterministic結果がAMBIGUOUSのままの軸」をModel-Routable 6軸
(PROPOSITION_IDENTITY/SUBJECT_ATTRIBUTION/SCOPE/CAUSAL_STRENGTH/
CERTAINTY_AND_COMMITMENT/TEMPORAL_SCOPE)の範囲で収集する
(QUANTITY/NEGATIONはDeterministic中心のためModelへ送らない、D0102.4
§4の既定通り)。Hard-Fail軸(PROPOSITION_IDENTITY/SUBJECT_ATTRIBUTION/
NEGATION/QUANTITY)が既にDeterministic FAIL確定していれば、Model呼び
出しを一切SkipしてOverall=REJECTを返す(コスト最適化、`DETERMINISTIC_
HARD_FAIL > MODEL_PASS`、Case D/E/I/Pで確認)。`_merge_deterministic_
and_model()`はModel-Requiredだった軸のみを置き換え、既存のPASS/FAIL/
NOT_APPLICABLEは保持する。Merge後にClaim-Type別必須軸Override
(`_apply_required_dimension_override()`)を再適用し、ModelがNOT_
APPLICABLEを返して必須軸OverrideをSilentに迂回することも防いだ
(Test: `test_contract_not_applicable_on_never_not_applicable_dimension_
is_violation`は契約Level、Merge後Overrideは別途確認済み)。

### PROPOSITION_IDENTITYのParaphrase Ratification(D0102 §22/D0102.4 §9)

ModelがPROPOSITION_IDENTITYへ`PASS`を提案しても単独では最終権威にしない
(D0102の核心方針)。極小の事前承認済みPair Table
(`_APPROVED_PROPOSITION_PARAPHRASES`、v1は1件のみ、汎用Ontologyは
構築しない)でDeterministicにRatifyできた場合のみ`PASS`+
`PARAPHRASE_EQUIVALENT_CONFIRMED`を採用し、Ratifyできなければ
`AMBIGUOUS`+`SEMANTIC_VERIFICATION_REQUIRED`へ格下げする——未収載の
Pairは常にAMBIGUOUSへ倒れ、overallがACCEPTすることはない
(Case B[Ratifyされる]・`test_unratified_paraphrase_pass_downgrades_
to_ambiguous_not_accept`[Ratifyされない]の両方をTestで確認)。

### CERTAINTY_AND_COMMITMENT Residual Risk Closure(D0102.4.1.2記録分、§13)

D0102.4.1.2で「CERTAINTY_AND_COMMITMENTはEvidence全体からMarkerを
走査しており、無関係な別PropositionのMarkerを借用しうる」Residual
Riskとして記録した件を、汎用日本語NLPを追加せずに解消した。既存
TEMPORAL_SCOPE F05 Closureの`_find_containing_clause()`を再利用する
`_certainty_requires_model_routing()`を新設し、「Evidenceが複数
Clauseを含み、かつCandidateが単一Clauseへ安全にLocal Bindingできない」
場合のみ、`_check_certainty_and_commitment()`(Frozen、無変更)の結果
(PASS/FAILいずれでも)をModel-Assisted Verification必須のUnresolved
Dimensionとして扱う。`_check_certainty_and_commitment()`自体・
`verify_candidate_deterministically()`の挙動はいずれも無変更のまま。

### SCOPE Qualifier-Drop Detection(D0102 §24、新発見・実装Roundで対処)

設計Reviewの過程で、既存`_check_scope()`(Frozen)の「Candidate TextがEvidence
Textの部分文字列であれば無条件Trivial PASS」というLogicが、完全一致
ではない部分文字列一致(先頭/末尾のScope修飾語を落とした一般化、
例:「北米事業の販売は拡大した」→「販売は拡大した」)に対しても
無条件でPASSしてしまい、Model-Required判定(「Deterministic結果が
AMBIGUOUSかどうか」のみを見る素朴なRuleでは)一切Modelへ回らず、
Silent ACCEPTが構造的に発生しうることを発見した(D0102 §24が明示的に
禁止していた"北米事業限定を落とした一般化はSilent ACCEPT禁止"Exampleと
直接一致するCase)。`_check_scope()`自体は変更せず(既存Deterministic
Gateは弱めない)、Orchestration側に`_is_proper_substring_quote()`を
新設し、「完全一致ではない部分文字列一致でSCOPEがTrivial PASSした
場合」を追加のModel-Required条件としてRoutingするよう
`_determine_model_required_dimensions()`を拡張した。Case O(Toyota
Acceptance)で、この追加Routingが無ければSilent ACCEPTしていたはずの
Inputが、Model-Assisted SCOPE FAIL経由で正しく`REVIEW_REQUIRED`に
なることを確認した。

### Aggregation(D0102.4 §15、無変更)

既存`_aggregate()`の4段階Ruleは1行も変更していない(Hard-Fail軸FAIL→
REJECT最優先、Soft軸Deterministic FAIL→REJECT、いずれかAMBIGUOUS/
Soft軸Model-Only FAIL→REVIEW_REQUIRED、それ以外→ACCEPT)。D0102.4.1
時点では「Soft軸Model-Only FAIL→REVIEW_REQUIRED」分岐は到達不能
だったが、D0102.4.2で実際に到達するようになったことをCase F/G/H
(Deterministic Soft FAILがModel回答に関わらず勝つ)・Case O
(Model-Only Soft FAILがREVIEW_REQUIREDになる)で確認した。

### Verification Provenance(D0102.4 §27)

Model呼び出しが実際に発生した場合のみ`AiDerivedProvenance`(既存型、
新型は作らない)を`verification_provenance`へ設定し、`candidate.
extraction_provenance`は一切書き換えない(別Instanceであることを
Identity比較で確認済み)。Deterministic-Only(Model呼び出し0回)の
場合は`verification_provenance=None`のまま(既存`FaithfulnessVerification
Result.__post_init__`のInvariantをそのまま再利用、無変更)。新設
`MODEL_ASSISTED_FAITHFULNESS_VERSION = "faithfulness-model-v1"`を
`verify_candidate_faithfulness()`の既定`verification_version`とし、
`verify_candidate_deterministically()`側の`DETERMINISTIC_
FAITHFULNESS_VERSION`とは区別する(既存Versioning Policy無変更)。

### ACCEPT-only Promotion Gate(D0102.4A修正2)

`promote_verified_candidate(*, candidate, verification_result)`を
新設し、`status=SUCCESS`かつ`overall_outcome=ACCEPT`の場合のみ既存
`build_semantic_claim()`を呼び出す(唯一の資格Case)。`REVIEW_REQUIRED`
・`REJECT`・non-SUCCESSはいずれも`None`を返し`build_semantic_claim()`
を一切呼び出さない(Case Q/R/S全てTestで確認)。加えて、渡された
`candidate`と`verification_result.candidate_reference`が一致するかを
`compute_candidate_reference()`(既存Helper再利用)で照合し、不一致
なら`FaithfulnessSchemaError`(異なるCandidateのVerification Resultを
誤って渡す事故を防ぐ、新規の安全策)。Promotionが`build_semantic_claim()`
へ渡すField(`claim_type`/`normalized_claim_text`/`direction`/
`evidence_span`/`extraction_version`/`schema_version`/
`extraction_provenance`)はCandidateの値をそのまま渡すのみ(Model
Rewrite自体が構造的に存在しないため、Silent Mutationの余地が無い)。
`compute_semantic_identity_key()`/`compute_claim_id()`はいずれも
無変更、`verification_version`はIdentity Hashに一切含まれない。

### Toyota Acceptance Fixtures(D0102.4 §34、実LLM不使用)

`FakeVerifier`(Deterministic Test Double、Call Counter+最後の入力を
記録)で駆動する、Case A-O + P/Q/R/S/Tの全20 Caseを実装した:
A(Exact→ACCEPT・Model呼び出し0回)・B(Faithful Paraphrase→Ratify
されACCEPT)・C(Wrong Subject→REJECT)・D(Opposite Direction→
Deterministic FAILでModel呼び出し0回のままREJECT)・E(Negation
Inversion→同様)・F(Wrong Temporal→Deterministic Soft FAILがModel
回答に関わらず勝ちREJECT)・G(因果Tier Upgrade→同様)・H(確信度Tier
Upgrade→同様)・I(捏造数値→Hard-Fail、Model呼び出し0回でREJECT)・
J(真正Ambiguity→REVIEW_REQUIRED)・K(Malformed Output→Contract
Violation)・L(Verifier例外→VERIFIER_ERROR)・M(Stale EvidenceSpan→
Model呼び出し0回でSOURCE_REVALIDATION_FAILED)・N(正しいText+誤った
claim_type→PROPOSITION_IDENTITY経由でModelがFAIL・REJECT)・
O(重要なScope脱落→Trivial PASSを回避してModel経由でFAIL検出・
REVIEW_REQUIRED)・P(Deterministic FAIL + 仮想的なModel PASSでも
Deterministicが勝つ、Model呼び出し0回)・Q(REVIEW_REQUIREDはPromote
されない)・R(REJECTはPromoteされない)・S(ACCEPTはCandidate Fieldを
完全に保持してPromoteされる)・T(Verifierが`corrected_claim_text`を
返そうとするとContract Violation)。長い開示本文は一切永続化していない
(短いCurated抜粋のみ、Gitignore対象Raw Fileも生成していない)。

### Static Gates / Regression

`ruff check`/`ruff format --check`(`lib/disclosures/faithfulness.py`・
`13_tests/test_faithfulness.py`): 両File Pass。`mypy --strict`
(`lib/disclosures/faithfulness.py`): Success, no issues found in 1
source file。Targeted Pytest: `test_faithfulness.py`(**118 Test**、
既存77+新規41)・`test_disclosures_semantic_claims.py`・`test_
candidate_extraction.py`・`test_disclosures_normalization.py`合計
**263 Test全てPass**(D0102.4.1/D0102.4.1.2のFrozen Boundary無変更・
無退行を含む)。Full Repository Suite/H0001はいずれも実行していない。

### Architecture Guard(確認)

`MODEL_CALL_SITES = 0`(`FaithfulnessVerifier.verify()`のCall Site
1箇所のみ、Vendor SDK・実Network呼び出し・API Keyはいずれも無し)・
新しい`FaithfulnessDimension`追加数`0`(既存8軸のまま)・
`PROMOTION_IMPLEMENTED`は本Roundで実装したが`EvidenceRecord`/
`EvidenceRelation`/`ResearchArtifact`統合・Bull/Base/Bear・Expected
Return・Decision・Portfolio・Automation Orchestratorはいずれも未実装
(`EVIDENCE_INTEGRATION = NO`のまま)。汎用日本語NLP追加なし。
`AUTOMATION_READINESS = NOT_READY`のまま(変更なし)。H0001は実行して
いない。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/lib/disclosures/faithfulness.py`(Model-Assisted
Verification + Promotion追記のみ、既存Deterministic Function本体は
1行も変更していない)・`Japanese_Equity_Lab/13_tests/test_faithfulness.py`
(D0102.4.2 Test追加)・このDECISIONS.md追記のみ。`lib/disclosures/
normalization.py`・`semantic_claims.py`・`candidate_extraction.py`・
その他既存`lib/`・既存`13_tests/`(faithfulness以外)はいずれも無変更。
`EVIDENCE_INTEGRATION = NO`・`AUTOMATION_READINESS = NOT_READY`のまま
(変更なし)。H0001は実行していない。

## D0102.4.2.1 — Model-Assisted Faithfulness Closure Fix

D0102.4.2(`6dfd38a`)のCodex Auditで4件のFinding(D42-F01 HIGH/D42-F02
HIGH/D42-F03 MEDIUM/D42-N01 LOW)が指摘された。本Roundはこの4件のみを
Fix する。Deterministic F01-F06(`_check_*()`各Dimension関数の本体)は
1行も変更していない。`normalization.py`・`semantic_claims.py`・
`candidate_extraction.py`はいずれも無変更(Frozen)。Evidence統合・
External Model実装・Vendor SDKは本Roundでも一切追加していない
(`MODEL_CALL_SITES = 0`のまま、Grep再確認済み)。

### D42-F01(HIGH)— Forged ACCEPT Result Promotion(CLOSED)

**再現(実測)**: `FaithfulnessVerificationResult.__post_init__`は
`status`/`overall_outcome`/`dimension_results`の型・重複のみを検証し、
`overall_outcome`が`dimension_results`から実際に導出される値と一致
するかを一切確認していなかった。手動構築(`dataclasses.replace()`
経由を含む)で`SCOPE=AMBIGUOUS`かつ`overall_outcome=ACCEPT`・
`NEGATION=FAIL`かつ`overall_outcome=ACCEPT`・`checked_by=MODEL`の
Dimensionが存在するのに`verification_provenance=None`、のいずれも
Construction可能であり、`promote_verified_candidate()`はこれらの
Forged Resultを無条件にPromoteしていた。

**修正**:
1. `FaithfulnessVerificationResult.__post_init__`(status=SUCCESS時)に
   Completeness Invariant(`dimension_results`が既存8軸を過不足無く
   含むこと)を追加した——次のAggregation Invariant Checkが欠落軸の
   上で誤動作しないための前提条件。
2. 同じくstatus=SUCCESS時、既存の正準Aggregator`_aggregate()`
   (Aggregation Logic自体は一切複製しない)を`dimension_results`に
   適用した結果と`overall_outcome`が厳密に一致することを強制する
   (不一致は`FaithfulnessSchemaError`)。
3. MODEL Provenance双方向Invariant: `checked_by=MODEL`のDimensionが
   1件でもあれば`verification_provenance`は必須(新規追加方向)、
   逆に1件も無ければ`verification_provenance`は必ず`None`(既存
   方向、D0102.4A修正4を維持)。
4. `promote_verified_candidate()`にDefense in Depth(§2C)として、
   Constructor Invariantとは独立に`_aggregate()`を再実行し、
   `overall_outcome=ACCEPT`との不一致を`FaithfulnessSchemaError`で
   検出する経路を追加した(Silent Repairは行わない、Promotionを
   Fail Closedで拒否する)。

**確認**: `dataclasses.replace()`によるForged Result(AMBIGUOUS
Dimension+ACCEPT、Hard-Fail Dimension+ACCEPT、MODEL Dimension+
Provenance=None、Provenance有り+MODEL Dimension無し)がいずれも
Construction時点で`FaithfulnessSchemaError`を送出することを直接
確認した(Public Entrypoint経由ではなく、Constructor/Promotion
Boundary自体を直接呼び出すTestで検証、pytestのみに依存しない)。
`object.__new__()`でConstructor Invariant自体を迂回した仮想的な
Forged Instanceに対しても、`promote_verified_candidate()`独自の
再計算がPromotionを拒否することも確認した。正当なACCEPT Resultは
引き続きConstruction・Promotion可能であることも確認した
(`test_d42_f01_valid_accept_remains_constructible_and_promotable`)。

### D42-F02(HIGH)— Deterministic FAIL Immutability(CLOSED)

**再現(実測)**: `_determine_model_required_dimensions()`の
CERTAINTY_AND_COMMITMENT用Special Trigger条件が
`certainty_result.outcome != NOT_APPLICABLE`となっており、`FAIL`も
この条件を満たしていた。Evidenceが複数Clauseを含み、かつCandidateが
単一Clauseへ安全にLocal Bindingできない場合、既に確立した
Deterministic `FAIL`(例:`可能性がある`→`発生する`のCERTAINTY_TIER_
UPGRADED)が誤ってModel-Required対象へ含まれ、Model側がPASSを返せば
Deterministic FAILがMerge時に上書きされてしまう
(`DETERMINISTIC_HARD_FAIL_PRECEDENCE`/`DETERMINISTIC_SOFT_FAIL_
PRECEDENCE`違反)。

**修正**: CERTAINTY_AND_COMMITMENT用Special Trigger条件を`== PASS`
のみへ限定した(§3A: Special TriggerはPASS/NOT_APPLICABLEの場合にのみ
適用可能、FAILには適用しない)。加えて、`_determine_model_required_
dimensions()`の戻り値に対し、個々のTriggerの実装に依存しない末尾の
Explicit Guard(「Deterministic FAILの軸を一律除外する」1行)を追加し、
将来のTrigger追加時にもこの不変条件を各自が独立に守る必要が無いよう
にした(§3B)。

**確認**: 原文の`Evidence: "損失が生じる可能性がある。販売は堅調である。"
Candidate: "損失が生じる。"`(FakeVerifierが要求された全軸へPASSを
返す)で、`CERTAINTY_AND_COMMITMENT`が`FAIL`/`DETERMINISTIC`のまま
保持され、`overall_outcome=REJECT`になることを直接確認した。加えて、
NEGATION/CAUSAL_STRENGTH/CERTAINTY_AND_COMMITMENT/QUANTITY/
TEMPORAL_SCOPE/PROPOSITION_IDENTITYの6種のDeterministic FAIL Scenario
全てで、当該FAIL Dimensionが`_determine_model_required_dimensions()`
の戻り値に一切含まれないことを一般化したTestで確認した
(`test_d42_f02_deterministic_fail_dimensions_never_model_requested`)。

### D42-F03(MEDIUM)— Required Dimension MODEL NOT_APPLICABLE Crash(CLOSED)

**再現(実測)**: `_apply_required_dimension_override()`は上書き後の
`FaithfulnessDimensionResult`を`_dim()`のDefault引数(`checked_by=
DETERMINISTIC`)で無条件に再構築しており、Model-Assisted Checkが
必須軸へ`NOT_APPLICABLE`を返した場合、上書き後の結果が誤って
`checked_by=DETERMINISTIC`にRelabelされていた。この結果、`dimension_
results`にMODEL Checkが実質的に1件も無いのに`verification_
provenance`が設定されている(Model呼び出し自体は実際に発生したため)
という矛盾した状態になり、Constructor(D42-F01のBidirectional
Invariant導入前から存在した既存の片方向Check)が`FaithfulnessSchema
Error`を送出していた——Public Entrypoint(`verify_candidate_
faithfulness()`)がValidな入力に対して例外を送出してしまう欠陥
だった。

**修正**: `_apply_required_dimension_override()`が上書き後も
`result.checked_by`(入力Resultの実際の出所)をそのまま引き継ぐよう
修正した(§4A、`checked_by=MODEL`を維持する方針を採用、§4Bの代替案
[別Audit Field追加]は不採用——既存Fieldの意味をそのまま正しく使う
方が最小の変更)。Deterministic Path(この関数のもう1つの呼び出し元
`_run_all_dimension_checks()`)では入力は常に`checked_by=
DETERMINISTIC`のため、この修正はDeterministic-Only挙動に一切影響
しない。

**確認**: 原文の`Evidence == Candidate: "リスクについて記載する。"`
(claim_type=BUSINESS_RISK、FakeVerifierがCERTAINTY_AND_COMMITMENTへ
`NOT_APPLICABLE`/`NOT_APPLICABLE_NO_RELEVANT_CONTENT`を返す)で、
例外が送出されず、最終的な`CERTAINTY_AND_COMMITMENT`が`AMBIGUOUS`/
`checked_by=MODEL`のまま保持され、`verification_provenance`が
`AiDerivedProvenance`として設定され、`overall_outcome=REVIEW_
REQUIRED`になることを直接確認した。複数のMODEL Dimensionのうち1件が
必須軸Override経由でAMBIGUOUSになり、別の1件が通常のPASSのまま
共存するCase(claim_type=MANAGEMENT_EXPLANATION)でもProvenanceが
Validなまま保たれ、例外が発生しないことも確認した。

### D42-N01(LOW)— Dimension/Outcome/Reason Compatibility(CLOSED)

**再現**: `FaithfulnessDimensionResult.__post_init__`は`dimension`/
`outcome`/`reason_code`それぞれのEnum型のみを個別に検証しており、
組合せ自体の意味的整合性(例: `SUBJECT_ATTRIBUTION`+`PASS`+
`QUANTITY_INVENTED`)は一切検証していなかった。

**修正**: 既存Deterministic Code(各`_check_*()`の`_dim()`呼び出し・
`_REQUIRED_OVERRIDE_REASON`)が実際に生成している組合せのみを機械的に
抽出した閉じたMapping(`_REASON_CODE_ALLOWED_DIMENSIONS`/
`_REASON_CODE_ALLOWED_OUTCOMES`、汎用Rules Engineは作らない、推測に
よる追加は行わない)を新設し、`FaithfulnessDimensionResult.__post_
init__`から参照する。この1箇所への追加のみで、Deterministic Path・
Model-Assisted Path双方の全Construction経路に一貫適用され
(`_validate_verifier_response()`は既にこのConstructorを`try/except
FaithfulnessSchemaError`でWrapしているため、Model応答由来の違反は
自動的に`VERIFIER_CONTRACT_VIOLATION`として扱われる、新しいCatch
Blockを追加する必要は無かった)、Constructor直接呼び出しの違反は
`FaithfulnessSchemaError`をRaiseする(§5B、Whole-Response-Fatalと
Constructor-Level Validationを同じ検証ロジックで統一)。

**確認**: `SUBJECT_ATTRIBUTION+PASS+QUANTITY_INVENTED`・
`QUANTITY+PASS+NEGATION_INVERTED`・`SCOPE+NOT_APPLICABLE+
DIRECTION_MISMATCH_DETECTED`のいずれもConstructor直接呼び出しで
`FaithfulnessSchemaError`を送出することを確認した。`PROPOSITION_
IDENTITY+PASS+NO_ISSUE_DETECTED`・`SCOPE+AMBIGUOUS+SEMANTIC_
VERIFICATION_REQUIRED`・`QUANTITY+FAIL+QUANTITY_INVENTED`の正当な
組合せは引き続き構築可能であることも確認した(過剰なRejectが無い)。
Model Responseが同種の不可能な組合せを返した場合、生のPython例外が
呼び出し側へ漏れず`VERIFIER_CONTRACT_VIOLATION`(`overall_outcome=
None`)として扱われることも確認した。

### 保持した既存Boundary(再Openなし)

`MODEL_ALONE_CAN_CERTIFY_PROPOSITION_EQUIVALENCE = NO`(Paraphrase
Ratification Mechanism自体は無変更)・`VERIFIER_INPUT_NARROW = YES`・
`SOURCE_REVALIDATION_BEFORE_MODEL = YES`・`SUBJECT_ATTRIBUTION_SAFE`
・`SCOPE_MODEL_FAIL_POLICY_SAFE`・`MODEL_RESULT_COMPLETENESS_SAFE`
(Whole-Response-Fatal Contract自体は無変更)・
`CANDIDATE_REFERENCE_BINDING_SAFE`・`PROMOTED_FIELD_PRESERVATION`・
`REVIEW_PROMOTION_ALLOWED = NO`・`REJECT_PROMOTION_ALLOWED = NO`・
`MODEL_VENDOR_CALLS = 0`、いずれも本Roundで再検討・再Openしていない。
Deterministic F01-F06(D0102.4.1/D0102.4.1.2)のLogic本体・8軸
Architecture・新規`FaithfulnessDimension`追加(`0`のまま)もいずれも
無変更。

### Static Gates / Regression

`ruff check`/`ruff format --check`(`lib/disclosures/faithfulness.py`・
`13_tests/test_faithfulness.py`): 両File Pass。`mypy --strict`
(`lib/disclosures/faithfulness.py`): Success, no issues found in 1
source file。Targeted Pytest: `test_faithfulness.py`(**135 Test**、
既存118+新規17)・`test_disclosures_semantic_claims.py`・`test_
candidate_extraction.py`・`test_disclosures_normalization.py`合計
**280 Test全てPass**(Deterministic F01-F06/D0102.4.2の既存Frozen
Boundary無変更・無退行を含む)。Full Repository Suite/H0001はいずれも
実行していない。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/lib/disclosures/faithfulness.py`(D42-F01/F02/
F03/N01修正のみ、Deterministic `_check_*()`各Dimension関数本体は
1行も変更していない)・`Japanese_Equity_Lab/13_tests/test_
faithfulness.py`(D42-F01/F02/F03/N01 Regression Test追加)・この
DECISIONS.md追記のみ。`lib/disclosures/normalization.py`・
`semantic_claims.py`・`candidate_extraction.py`・その他既存`lib/`・
既存`13_tests/`(faithfulness以外)はいずれも無変更。
`EVIDENCE_INTEGRATION = NO`・`AUTOMATION_READINESS = NOT_READY`の
まま(変更なし)。H0001は実行していない。

## DEV-AUTO-01 — Development Workflow Automation

D0102 Faithfulness Verification(D0102.4.1〜D0102.4.2.1)は
`cb5baaa`でACCEPTED/FROZEN。SemanticClaim → Evidence統合(次Stage)へ
進む前に、これまでのD0102各Roundで実際に手作業で繰り返してきた
Engineering Loop(Build → Targeted Validation → Independent Read-Only
Review → Finding Classification → Narrow Fix → Closure Validation →
Commit/Push → Freeze Recommendation)を、最小限のCapability-Based
Data Model + Deterministic Gate Logicとして機械的に扱えるようにした。
**投資判断・市場Data取得・Backtest・BUY/SELL生成・ResearchArtifact
作成・SemanticClaim→Evidence統合・Model API呼び出し・Trading・
Portfolio Automationはこのpackage自身も本Round自体もいずれも行わない**
(`INVESTMENT_LOGIC_CHANGED = NO`、DEV-AUTO-01 §15)。新しいAgent
Framework(LangChain/CrewAI/AutoGen等)・外部Orchestration Library・
新規Dependencyはいずれも追加していない(`EXTERNAL_AGENT_FRAMEWORK =
NO`、標準Library[`dataclasses`/`enum`/`json`/`argparse`/`subprocess`/
`pathlib`]のみで実装)。

### 配置

`Japanese_Equity_Lab/scripts/dev_workflow.py`(Thin CLI Entrypoint、
`validate`/`gate`/`render-prompt`の3 Subcommandのみ)+
`Japanese_Equity_Lab/scripts/dev_workflow_lib/`(Pure Function中心の
実装本体、Package名はCLI Entrypoint`dev_workflow.py`との名前衝突を
避けるため`dev_workflow_lib`とした):

- `model.py`: `Capability`/`Role`/`WorkflowState`/`Severity`/
  `FindingStatus`/`ReviewerVerdict`/`AcceptanceVerdict`(全Closed
  StrEnum)、`Finding`/`TaskManifest`(frozen dataclass、Runtime型
  検証+JSON (de)serialization)。
- `gates.py`: Read-OnlyなGit Repository Gate(`git status`/`git
  rev-parse`のみ実行、書き込み系Subcommandへの参照が無いことを
  `13_tests/test_dev_workflow.py`でSource Level Grepにより確認)。
- `human_gate.py`: H0001/2025 Locked Test/Force Push/Branch削除等の
  Human-Gated Boundary検出(Closed Pattern List)、Old Bad Commit
  (`e8eb683`)参照禁止Guard。
- `acceptance.py`: Deterministic Acceptance Gate(LLM Score・確率は
  一切使わない)+ Closure Audit Narrowing(既にCLOSEDのFindingを
  次Roundの監査対象に含めない)。
- `prompts.py`: Task ManifestからWRITER/REVIEWER/CLOSURE REVIEWER
  Prompt Templateを機械的に生成する(手作業での書き直しをしない、
  REVIEWER/CLOSURE REVIEWER Templateは必ず"READ ONLY"を含む)。

Test: `Japanese_Equity_Lab/13_tests/test_dev_workflow.py`
(42 Test、実Git Repositoryとの相互作用が必要なTestは`tmp_path`配下の
隔離Temporary Repositoryのみを使い、実際のRepository状態には一切
触れない)。

### Role/Capability(DEV-AUTO-01 §1/§2)

Product/Plan名(CLAUDE/CODEX/GPT_PLAN/STANDARD/PRO等)は一切使わず、
実際に許可される操作(`Capability`、全て`CAN_`Prefix)でRoleを表現する:

```
WRITER          = {CAN_EDIT_REPO, CAN_RUN_TESTS}
REVIEWER        = {CAN_REVIEW_READ_ONLY, CAN_RUN_TESTS}
ACCEPTANCE_GATE = {CAN_COMMIT, CAN_PUSH}
```

REVIEWERは`CAN_EDIT_REPO`/`CAN_COMMIT`/`CAN_PUSH`のいずれも持たない
(Write系Actionを一切Authorizeできない、DEV-AUTO-01 §10 Review
Independence)。`role_has_capability()`で機械的に確認できる。

### Workflow State / Task Manifest / Finding Schema(§3/§4/§5)

`WorkflowState`(`PLANNED`→...→`ACCEPTED`/`STOPPED`)はEnumのみを
定義し、DBは導入していない(永続化が必要な場合はJSON、DEV-AUTO-01
§3)。`TaskManifest`(`task_id`/`purpose`/`expected_head`/
`allowed_files`/`frozen_files`/`targeted_tests`/`static_checks`/
`forbidden_actions`/`requires_independent_review`/
`requires_human_approval`)・`Finding`(`finding_id`/`severity`/
`status`/`summary`/`location`/`reproducer`/`expected`/`actual`/
`blocking`)はいずれもConstructor Levelで最小限のRuntime検証を持つ
frozen dataclass。Tool Provider/Subscription Plan名はManifestの
どのFieldにも含めない。

### Deterministic Acceptance Gate(§14)

`evaluate_acceptance()`は以下の優先順位を機械的に適用する(Hidden
Weighting無し、LLM Score/確率は一切使わない):

1. Human Approval Boundary該当 → `HUMAN_APPROVAL_REQUIRED`
2. Reviewer Verdict = `STOP` → `STOP`
3. Blocking FindingがOPEN → `FIX_REQUIRED`
4. Reviewer Verdict = `NEEDS_FIX` → `FIX_REQUIRED`
5. Test/Static Gate/Scopeのいずれか失敗 → `FIX_REQUIRED`
6. Independent Review必須なのにReviewer Verdict != `ACCEPTED`
   → `FIX_REQUIRED`
7. 上記いずれにも該当しない → `ACCEPT`

### Closure Audit Narrowing(§11)

`narrow_to_open_findings()`は既にCLOSEDのFindingを一切含まない集合を
返す。`build_closure_reviewer_prompt()`はこの集合のみをCLOSURE
REVIEWERへ提示し、既にCLOSEDのFindingを再監査対象として提示しない
(例: `F01 CLOSED`/`F02 OPEN`/`F03 CLOSED`なら、次のFix/Closure Audit
は`F02`のみを対象とする、DEV-AUTO-01 §11「This behavior is
central.」)。共有Architectureを変更した場合の全体再監査は、この
Automation自体では強制しない(呼び出し側[人間]が必要に応じて新しい
Task Manifestを発行して広いReviewを再度依頼する)。

### Human Approval Boundary / H0001 Guard(§7/§8/§9)

`requires_human_approval()`は以下いずれかを検出すると理由文字列を
返す(呼び出し側は`HUMAN_APPROVAL_REQUIRED`へMap、Silent
Substitution・Silent Skipはいずれも行わない):

`H0001`/`2025 Locked Test`/`Held-Out Test`/`Force Push`/
`Branch Deletion`/`git reset --hard`/`Rebase`/`Cherry-Pick`/
`Production/Live Trading`/`Execution`/`Acceptance Methodology変更`/
`Preregistered Strategy Rule変更`、および`Task Manifest`が明示的に
`requires_human_approval=True`を宣言している場合。

`is_h0001_request()`はH0001/2025 Locked Testへの言及のみを専用に
検出する狭いGuard(§8)。`is_prohibited_commit_reference()`はOld Bad
Commit(`e8eb683`)への参照(Rebase/Cherry-Pick/Reset対象としての指定)
を検出する(§9)。

### Git Safety(§9)

`gates.py`は`git status --porcelain`/`git rev-parse HEAD`のみを
実行する(書き込み系Subcommandへの参照が無いことをTestでSource
Level確認済み)。`check_expected_head()`はWrite Workflow開始前の
必須Gate、`check_scope()`はCommit前の必須Gate(Trackedな変更が
`allowed_files`の範囲内のみであり`frozen_files`を一切変更していない
ことを確認する)。UntrackedなFile(既存の`.agents/`/`.codex/`/
`AGENTS.md`等)はScope判定の対象外——これらを誤ってStageしないこと
自体は、呼び出し側が`git add`に常に明示的Pathのみを渡す規律
(`git add .`/`git add -A`を使わない)に委ねる(このPackage自体は
`add`/`commit`/`push`/`reset`/`clean`/`rebase`/`cherry-pick`のいずれも
実行しない)。

### CLI(§12)

```
python scripts/dev_workflow.py validate <manifest.json> [--repo-root PATH]
python scripts/dev_workflow.py gate <manifest.json> [--findings ...] [--reviewer-verdict ...] [--tests-passed|--tests-failed] [--static-passed|--static-failed]
python scripts/dev_workflow.py render-prompt <manifest.json> --role writer|reviewer|closure-reviewer [--findings ...]
```

3 Subcommandのみ(過剰なCLI化はしない、DEV-AUTO-01 §12「Do not
overbuild a CLI」)。いずれもJSON出力・非0 Exit Codeで失敗を表現する
(例外の生出力はしない)。

### Test Matrix(42 Test、DEV-AUTO-01 §17を全てCover)

期待HEAD不一致→STOP・Frozen File変更→STOP相当・無関係なUntracked
Fileの無視・Blocking FindingがOPEN→FIX_REQUIRED・全Blocker CLOSED→
ACCEPT Candidate・High-Risk Operation→HUMAN_APPROVAL_REQUIRED・H0001
要求→HUMAN_APPROVAL_REQUIRED・Reviewer RoleがWrite Actionを
Authorizeできないこと・Closure ReviewがOPENなFindingのみを含むこと・
Capability名がProduct/Plan名でないこと、いずれも直接Test済み。CLI
Subcommand自体もSubprocess経由で数件End-to-End確認した。

### Static Gates

`ruff check`/`ruff format --check`(`scripts/dev_workflow.py`・
`scripts/dev_workflow_lib/*.py`・`13_tests/test_dev_workflow.py`):
全File Pass。`mypy --strict`(`scripts/dev_workflow.py`・
`scripts/dev_workflow_lib/*.py`、Production File 7本): Success, no
issues found。Targeted Pytest: `test_dev_workflow.py`(**42 Test全て
Pass**)。`13_tests/`全体(1726 Test)もCross-Contamination無しで
Pass確認済み(Full Repository Suite/H0001は実行していない)。

### Persistence / Commit対象・Scope

`Japanese_Equity_Lab/scripts/dev_workflow.py`(新規)・
`Japanese_Equity_Lab/scripts/dev_workflow_lib/`(新規、6 File)・
`Japanese_Equity_Lab/13_tests/test_dev_workflow.py`(新規)・この
DECISIONS.md追記のみ。既存`lib/`(Faithfulness/Normalization/
Semantic Claims/Candidate Extraction、いずれもFrozen Investment
Module)・既存`13_tests/`(test_dev_workflow.py以外)はいずれも無変更。
`EVIDENCE_INTEGRATION = NO`・`AUTOMATION_READINESS = NOT_READY`の
まま(変更なし、このAutomation自体はEngineering Process用でInvestment
Automationではない)。H0001は実行していない。

## DEV-AUTO-02 — Capability-Based Agent Execution Orchestrator

DEV-AUTO-01(`1802a49`)は既にACCEPTED/FROZEN。DEV-AUTO-01が実装した
TaskManifest/Role/Prompt Rendering/Deterministic Acceptance/Closure
Narrowing/Human Approval Gate/Git SafetyはいずれもFrozenのまま
無変更。本Roundは「Writer Prompt生成→手動送信→結果Copy→Reviewer
Prompt生成→手動送信→Findings Copy→手動でNarrow Fix依頼→Closure
Reviewer手動実行→次の一手を人間が判断」という残存する手作業Handoffを
排除する、最小の実行/Orchestration Layerを追加した。**投資判断・
市場Data取得・Backtest・BUY/SELL生成・ResearchArtifact作成・
SemanticClaim→Evidence統合・実Model API呼び出し・Trading・Portfolio
Automationはこのpackage自身も本Round自体もいずれも行わない**
(`INVESTMENT_LOGIC_CHANGED = NO`)。新規Dependency・外部Agent
Frameworkはいずれも追加していない(標準Library
[`dataclasses`/`enum`/`json`/`subprocess`/`argparse`/`pathlib`/
`uuid`]のみ)。

### 実行環境調査(§3、推測ではなくRead-Only Discovery)

`where claude`/`claude --help`で実際に確認: `claude`はLocalに
Installされており、`-p/--print`(非対話Print & Exit)・
`--output-format json`(構造化単一JSON出力)・
`--permission-mode`(`acceptEdits`/`manual`/`bypassPermissions`等)・
`--disallowedTools`(Tool名のDeny List)・`--restricted`(Bash/
PowerShell/REPL等のCode実行系Toolを除去)といった、非対話実行に必要な
Flagが実在することを確認した。`codex`はLocalにInstallされていない
(`where codex`が失敗)。**これらのFlagをこのPackage自体にHard-code
することはしない**(§3「Do NOT invent unsupported CLI flags」+
本Roundの安全側判断: 本OrchestratorはClaude Code自身によって開発
されており、Orchestrator ExecutorのDefaultとして無条件に`claude`
Subprocessを起動する設計は、自己言及的な多重起動Riskを増やすため
意図的に避けた)。したがって`LocalCommandExecutor`はCommand Template
を常に外部Configuration(`--executor-config`のJSON File、または
呼び出し側Codeが明示的に渡す`ExecutorRegistry`)から受け取る汎用
Subprocess Adapterとして実装し、**Default設定は空(`ExecutorRegistry.
empty()`)**——実行対象Backendは常に人間が明示的に指定する。

### Executor抽象化(§2/§3)

`ExecutionCapability`(`CAN_EXECUTE_WRITER`/`CAN_EXECUTE_READ_ONLY_
REVIEWER`、Product/Plan名ではない)・`AgentExecutor`(Protocol、
`execute(*, role, prompt, working_directory) -> AgentExecutionResult`)
・`LocalCommandExecutor`(frozen dataclass、Command Tuple+
`prompt_via`["arg"/"stdin"]をConstructor Argumentとして受け取る汎用
Subprocess Adapter、Subprocess自体のException/Timeoutは内部でCatchし
`AgentExecutionResult(returncode=-1, ...)`へ変換する)・
`ExecutorRegistry`(Capability→Executor Mapping、`load_executor_
registry_from_json()`でRepo-Local JSON Configから構築、APIキー/
Token/Password等のSecretは一切扱わない、Command配列のみ)を実装した。
実End-to-End Smoke Test(自動Test Suiteには含めない、手動確認)として
`python`製のFake Writer/Reviewer Scriptを`LocalCommandExecutor`経由で
実際にSubprocess起動し、Writer→Reviewer→ACCEPT_CANDIDATEまで
一気通貫で動作することを確認した(実`claude`/`codex`は一切呼び出して
いない)。

### 構造化Agent Result(§5、Fail Closed)

`WriterResult`(`status`/`files_changed`/`tests`/`static_checks`/
`blocking_issue`/`summary`)・`ReviewerResult`(`status`/`verdict`/
`findings`、`findings`は既存DEV-AUTO-01`Finding`をそのまま再利用)を
新設した。`from_raw_output()`はAgent出力全体、失敗時は最後の非空行を
JSONとしてParseし、いずれも失敗すれば`ValueError`(呼び出し側が
`STOP`へMap、生のPython Exceptionが公開APIの外へ漏れることはない)。
自由形式のProseを推測でParseする経路は存在しない。

### Reviewer Independence(§6、実行前後のGit State比較)

`run_task()`はReviewer実行の直前に`git status`のTracked/Untracked
Path集合+HEAD一致状態をSnapshotし、実行直後に再度同じSnapshotを取って
比較する。1つでも差分があれば(Reviewerが1 FileでもWrite/Create/
Deleteした場合)、Reviewerの評決を採用せず無条件に`STOP`する
(「Reviewerを信用しない」という明示的Design、Reviewer自身が
`CAN_COMMIT`/`CAN_PUSH`を持たないRole定義[DEV-AUTO-01]の実行時
Enforcementに相当する)。同じ比較をClosure Reviewer実行でも行う。

### Bounded Closure Loop(§7/§8)

`MAX_CLOSURE_ROUNDS = 2`(超過すれば`HUMAN_ATTENTION_REQUIRED`、
無限Loopは構造的に存在しない)。各Roundは`open_blocking_findings()`
(既存DEV-AUTO-01)で抽出したBlocking FindingのみをClosure Writer
Prompt(新設`build_closure_writer_prompt()`)へ渡し、Closure Reviewは
`narrow_to_open_findings()`(既存)が返すOPEN Finding全件のみを対象と
する——既にCLOSEDのFindingを再Openする経路は無い。Closure Reviewerの
応答(同一`finding_id`で更新されたStatus)は`_merge_closure_findings()`
でMergeし、次のAcceptance評価にそのまま反映する。

### Human Approval Boundary(§9、いかなるAgentも一切実行しない)

`run_task()`は(Dry-Runを除き)いかなるAgent実行より先に既存
`requires_human_approval()`(DEV-AUTO-01)を確認する。該当すれば
Writer/Reviewerいずれも一度も呼び出さず(`executor_invocations=0`を
Testで直接確認済み)`HUMAN_APPROVAL_REQUIRED`を返す。H0001/2025
Locked Test/Force Push等、DEV-AUTO-01で確立済みのClosed Pattern List
は本Roundでも一切変更していない。

### Git/Commit Policy(§10)

Writer実行後・各Closure Round後、既存`check_scope()`(DEV-AUTO-01)で
Frozen File未変更・Allowed File範囲内であることを必ず確認し、逸脱が
あれば無条件に`STOP`する(Writer自己申告[`files_changed`]を信用
しない)。`manifest.targeted_tests`/`static_checks`は人間が管理する
信頼済みConfiguration(CI Config相当)としてShell経由で実際に実行し、
その結果(Bool)のみをAcceptance Gateへ渡す。**本Round自体は`git add`
/`commit`/`push`のいずれも一切実行しない**(§10「For v1, prefer
leaving final commit/push as an explicit acceptance action」を採用、
`ACCEPT_CANDIDATE`到達後の実際のCommit/Pushは人間の別の明示的操作)。

### Dry-Run(§11)

`run_task(dry_run=True)`はManifest・両Prompt(Writer/Reviewer)・
Command Preview(設定されていれば)・Human Gate結果・Head/Scope Check
結果を含む`DryRunReport`を返し、**Executorを一切呼び出さない**
(`ExecutorRegistry.empty()`でも常に完走することをTestで確認済み)。
Human Gateに該当するManifestであってもDry-Runは完走し、その旨を
`human_gate_reason`Fieldとして表示するのみに留める(Preview自体を
Blockしない、§11「displays... human gates... without invoking any
agent」の要件通り)。

### Resume / Crash Safety(§12、自動Resumeは実装しない)

`RunRecord`(`run_id`/`task_id`/`starting_head`/`state`/
`writer_result`/`review_result`/`open_findings`/`closure_round`/
`reason`)をJSON 1File(`<run_id>.json`)として各State遷移の都度
永続化する(DB不使用)。Secret相当のFieldが存在しないことをTestで
確認済み。**自動Resumeは意図的に実装していない**——`status <run-id>`
はRecordをRead-Onlyで表示するのみで、実際にやり直す場合は人間が
新しい`run-id`で`run`を明示的に再実行する(§12「must not silently
restart at a destructive stage」の最も保守的な充足: 自動継続経路
自体を作らない)。

### D0103 Pilot Manifest(§14/§15、実行しない)

`scripts/manifests/d0103_semantic_claim_evidence_integration_pilot.json`
を新設した(`requires_independent_review=true`、Evidence統合は
High-Risk Epistemic Boundaryのため)。`purpose`/`forbidden_actions`に
「no H0001」「no Locked Test rerun」等を明示した結果、既存
`requires_human_approval()`のKeyword Scanが該当し、**このManifestに
対する非Dry-Run `run`は常に`executor_invocations=0`で
`HUMAN_APPROVAL_REQUIRED`になる**ことをTestで直接確認した(意図した
副作用——D0103が誤って実行される経路が構造的に存在しない)。Dry-Run
は正常に完走し、Zero Executionのまま全Previewを表示することも確認
した。**D0103本体(SemanticClaim→Evidence統合の実装コード)は本Round
では一切実装していない**(`D0103_EXECUTED = NO`)。

### Static Gates / Regression

`ruff check`/`ruff format --check`(`scripts/dev_workflow.py`・
`scripts/dev_workflow_lib/*.py`・`13_tests/test_dev_workflow*.py`):
全File Pass。`mypy --strict`(`scripts/dev_workflow.py`+
`scripts/dev_workflow_lib/*.py`、Production File 11本): Success, no
issues found。Targeted Pytest: `test_dev_workflow_orchestrator.py`
(**26 Test全てPass**)、`test_dev_workflow.py`(42 Test、無変更)との
合計68 Test Pass。`13_tests/`全体(1752 Test)もCross-Contamination
無しでPass確認済み(Full Repository Suite/H0001は実行していない)。

### Persistence / Commit対象・Scope

新規: `Japanese_Equity_Lab/scripts/dev_workflow_lib/executor.py`・
`agent_results.py`・`run_record.py`・`orchestrator.py`・
`Japanese_Equity_Lab/scripts/manifests/d0103_semantic_claim_
evidence_integration_pilot.json`・`Japanese_Equity_Lab/13_tests/
test_dev_workflow_orchestrator.py`。変更: `scripts/dev_workflow.py`
(`run`/`status` Subcommand追加)・`scripts/dev_workflow_lib/
prompts.py`(`build_closure_writer_prompt()`追加+JSON出力Format
指示追加)・`scripts/dev_workflow_lib/__init__.py`(Docstring更新)。
既存`lib/`(Faithfulness/Normalization/Semantic Claims/Candidate
Extraction、いずれもFrozen Investment Module)・DEV-AUTO-01の既存
5 File(`model.py`/`gates.py`/`human_gate.py`/`acceptance.py`の
Logic本体)・既存`13_tests/`(`test_dev_workflow.py`以外)はいずれも
無変更。`EVIDENCE_INTEGRATION = NO`・`AUTOMATION_READINESS =
NOT_READY`のまま(変更なし)。H0001は実行していない。

## DEV-AUTO-02.1 — Orchestrator Production Readiness

DEV-AUTO-02(`a81d979`)はACCEPTED/FROZENのまま。本Roundは新機能を
追加せず、DEV-AUTO-02完了時点で残っていた2件の本番運用Gapのみを
修復した: (1) Human Gateの誤検知(Prohibition表現をRequestと誤判定
するFalse Positive)、(2) 実在するLocal Executor Configurationが
一度も具体化されていなかったこと。**投資判断・市場Data取得・
Backtest・BUY/SELL生成・ResearchArtifact作成・SemanticClaim→
Evidence統合・実Model API呼び出し・Trading/Portfolio Automationは
本Round自体もいずれも行わない**(`INVESTMENT_LOGIC_CHANGED = NO`)。
D0103(SemanticClaim→Evidence統合の実装コード)は本Roundでも一切
実装・実行していない(`D0103_EXECUTED = NO`)。

### Human Gate False-Positive の原因(§1)

DEV-AUTO-02時点の`requires_human_approval()`/`is_h0001_request()`は
`forbidden_actions`(禁止事項のリスト)を`purpose`/`task_id`/
`targeted_tests`と全く同じKeyword Scan対象として扱っていた。この
結果、`forbidden_actions: ["no H0001"]`のように安全側でH0001を
明示的に**禁止**しているManifestが、H0001を**要求**している
Manifestと区別できず`HUMAN_APPROVAL_REQUIRED`へ誤判定されていた
(Prohibitionと Requestの取り違え)。DEV-AUTO-02のD0103 Pilot
Manifestが「Dry-Runで綺麗にHuman Gate = NOを示す」ことができな
かった直接原因はこれである。

### 修正方針: Requested vs. Forbidden の区別(§1/§2)

生成的なNLP Intent Classifierは追加せず、構造化Field優先+狭い
決定論的Ruleのみで解決した(`scripts/dev_workflow_lib/human_gate.py`):

1. **`forbidden_actions`はKeyword Scan対象から完全に除外**した。
   Prohibitionは定義上「要求」ではない。H0001の実行防止自体は
   Keyword Scanではなく、`orchestrator.py`が`manifest.targeted_tests`
   に明示的に列挙されたCommandしか実行しない(Executorに任意Command
   を渡さない)という既存の構造的仕組みで担保されている——D0103の
   `targeted_tests`にはH0001関連のCommandは一切含まれていない。
2. 新しい構造化Field`requested_actions: tuple[str, ...] = ()`を
   `TaskManifest`(`model.py`)に追加した(Optional、既存Manifestとの
   後方互換のためDefault空Tuple)。これは「実際にこれを実行する」と
   明示的に宣言するFieldであり、`targeted_tests`と同様、Negation
   判定なしで常にKeyword Scanする(このFieldに書かれていること自体が
   「要求」の定義であるため)。
3. 自由記述の`purpose`/`task_id`のみ、D0102.4.1.1 F04の
   `_has_unnegated_marker()`と同型のNarrow Window Check
   (`_is_negated_mention()`、Closed List否定Cue+固定40文字Window)を
   適用した——Markerの直前40文字以内に`"no "`/`"not "`/`"without "`/
   `"forbid"`/`"do not"`等の既知否定Cueがあれば、その出現は要求では
   ないとみなす。汎用文法解析・NLP Modelは一切使わない。

### H0001 Hard Guardの維持確認(§1)

修正後も次を直接Testで確認した:
`purpose="Run H0001"`→`HUMAN_APPROVAL_REQUIRED`・
`requested_actions=("H0001",)`→`HUMAN_APPROVAL_REQUIRED`
(いずれも`is_h0001_request()=True`)。一方
`forbidden_actions=["H0001"]`・
`purpose="Do not run H0001; implement documentation only"`は
いずれもHuman Gateを一切Triggerしない(`HUMAN_APPROVAL_REQUIRED = NO`)。
`force push`も同様にRequested/Forbiddenで対称に動作することを確認
した。既存DEV-AUTO-01のClosed Pattern List(15種類のRegex)自体は
一切変更していない——Scan対象Fieldの選び方とNegation判定のみを
変更した。

### D0103 Pilot Manifestの修復(§1/§14 G)

`scripts/manifests/d0103_semantic_claim_evidence_integration_pilot.json`
を修復した: `purpose`を「何をしないか」の列挙から「何をするか」の
簡潔な説明へ書き換え、新しい`requested_actions`(Evidence
Integration実装・Unit Test追加・Ruff/Mypy実行・Targeted Pytest実行・
DECISIONS.md記録、のみ)を追加し、`forbidden_actions`はPure
Prohibitionのリストとして維持した。`expected_head`もDEV-AUTO-01時点
(`1802a49`、Stale)から本Round開始時点のHEAD(`a81d979`)へ更新した。
CLIで直接確認: `validate`/`run --dry-run`いずれも
`human_gate_reason: null`(`HUMAN_APPROVAL_REQUIRED = NO`)、
`executor_invocations: 0`、Writer/Reviewer両Prompt正常生成、
Repositoryへの書き込みZero(`git status --porcelain`で確認)。
非Dry-Runは(本Roundの一時的な自己変更Diffにより)Scope Gateまたは
Head Gateで`STOP`するが、これはHuman Gateとは独立した別の既存Gate
であり、Human Gate自体は正しくClearされている。

### Local Executor Configuration(§2)

`claude --help`を再確認(推測なし、Usage: `claude [options] [command]
[prompt]`——`prompt`は末尾Positional引数であり、`-p/--print`はValueを
取らないBoolean Flagであることを確認、これにより既存
`LocalCommandExecutor`の`prompt_via="arg"`[Prompt末尾追加]と矛盾なく
組み合わせられる)。`where claude`で`claude`がPATH解決可能な
Bare Command名であることを確認済み(User固有絶対Pathは一切不要)。

`Japanese_Equity_Lab/scripts/executor_config.example.json`を新設した
(APIキー・Token・Password・Secret・Credential・User固有絶対Path、
いずれも含まない、`test_J_executor_config_contains_no_secret_fields`
で確認):

- **Writer(`CAN_EXECUTE_WRITER`)**: `claude -p --output-format json
  --permission-mode acceptEdits --permission-prompts none`。
  非対話・機械可読JSON結果・File編集の自動承認(Scope自体は
  Orchestrator側`check_scope()`が別途強制)・それ以外の承認要求は
  Hangせず自動拒否(`--permission-prompts none`)。
- **Reviewer(`CAN_EXECUTE_READ_ONLY_REVIEWER`)**: Writerとは別の
  Invocation/別のPrompt(既存`build_reviewer_prompt()`/
  `build_closure_reviewer_prompt()`のREAD ONLY指示は無変更)。
  `--permission-mode plan`(編集を適用しないMode)+`--restricted`
  (Bash/PowerShell/REPL等のCode実行系ToolとWebFetchを除去)+
  `--disallowedTools Edit,Write,MultiEdit,NotebookEdit`
  (File変更系Toolの明示的Deny、多層防御)。これはCLI Level
  (第1層)の制御であり、`orchestrator.py`の既存Pre/Post Git状態Diff
  比較(第2層、Reviewerが実際にRepositoryを変更した場合はVerdictを
  無条件拒否して`STOP`、`test_reviewer_modifying_repo_stops_and_
  rejects_verdict`で既存確認済み・無変更)と独立に両方が効く設計と
  した。

**Provider名はCoreへHard-codeしていない**: `dev_workflow_lib/
executor.py`自体は本Roundで一切変更していない(既に`claude`等の
Vendor名を知らない汎用`LocalCommandExecutor`のまま)。`claude`という
文字列が現れるのはCommitされたExample Configuration File
(`executor_config.example.json`)のみであり、これはCapability-Based
Architecture(`CAPABILITY_BASED = YES`)を損なわない。

### 推奨運用(PowerShellからの起動、自己言及Risk)

推奨する本番運用形態:
`PowerShell → python Japanese_Equity_Lab/scripts/dev_workflow.py run
<manifest> --executor-config
Japanese_Equity_Lab/scripts/executor_config.example.json →
(Orchestratorが)Writer用`claude`Subprocessを起動 →
(Orchestratorが)別ProcessとしてReviewer用`claude`Subprocessを起動`。
**このOrchestratorをClaude Codeの対話Session内部から同一Sessionに
対して起動しない**(DEV-AUTO-02から継続する既知の自己言及的多重起動
Risk——このOrchestrator自体がClaude Codeによって開発されているため、
対話Session内から`claude`Subprocessを大量に起動するとNested Session
やResource競合を招きうる)。したがって独立したPowerShell
Terminal(対話Claude Codeとは別Process)から`dev_workflow.py run`を
起動することを推奨する。この検出・回避は実装を複雑化させず
Documentationレベルに留めた(Executor自体に自己Session検出Logicは
追加していない)。

### Regression Test(§14 A-J、全件追加・全件Pass)

`13_tests/test_dev_workflow.py`に追加: A(`forbidden_actions=
["H0001"]`はHuman Gate対象外)・B(`purpose`内のProhibition表現は
対象外)・C(`requested_actions`のH0001はHuman Gate対象)・
D(`requested_actions`の2025 Locked Test rerunはHuman Gate対象)・
E(`forbidden_actions`のforce pushは対象外)・F(`requested_actions`の
force pushは対象)・G(D0103 Pilot ManifestはHuman Gate = NO+
`is_h0001_request() = False`)・H(Human Gate該当Manifestは
`evaluate_acceptance()`が`HUMAN_APPROVAL_REQUIRED`を返す=Zero
Execution経路)。`13_tests/test_dev_workflow_orchestrator.py`に
追加: I(Reviewer Executor ConfigはWriterとは別Commandであり
`--restricted`+`--disallowedTools`[Edit/Write/MultiEdit/NotebookEdit]
を含み、かつOrchestrator側Git Diff比較という独立した第2層Enforcement
も既存Testで別途確認済み)・J(Example Executor ConfigにSecret相当
Field・User固有絶対Pathが一切無い)。既存6 Test
(`test_h0001_request_requires_human_approval_and_is_not_silently_
substituted`・`test_force_push_reference_requires_human_approval`・
`test_cli_validate_human_approval_required_for_h0001`・
`test_d0103_pilot_dry_run_succeeds_with_zero_executions`[
`human_gate_reason is None`へ更新]・`test_d0103_pilot_non_dry_run_
halts_with_zero_executions`[`test_d0103_pilot_non_dry_run_halts_
before_any_execution`へ改名しOutcomeを`STOP`へ更新]・
`test_h0001_reference_executes_zero_agents`)は旧False Positive挙動を
前提にしていたため、`forbidden_actions`ではなく`requested_actions`を
使うよう更新した(旧Testが検証していた「H0001/Force PushはHuman
Gate対象」という結論自体は変更していない、Requestとして表現した
場合の挙動として引き続き真)。

### Static Gates / Regression

`ruff check`/`ruff format --check`
(`scripts/dev_workflow_lib/human_gate.py`・`model.py`・
`13_tests/test_dev_workflow.py`・`test_dev_workflow_orchestrator.py`):
全File Pass。`mypy --strict`(`human_gate.py`・`model.py`、変更した
Production File 2本): Success, no issues found(Test File自体への
`mypy --strict`はRepository既存の`numpy`Type Stub Parsing事情
[Python 3.14環境、本Round変更前から存在する既知の無関係な事象]で
Blockされるため対象外とした——変更したProduction File自体はいずれも
Clean)。Targeted Pytest: `test_dev_workflow.py`(50 Test、42+新規8)・
`test_dev_workflow_orchestrator.py`(28 Test、26+新規2)、合計78 Test
全てPass。`13_tests/`全体(1762 Test)もCross-Contamination無しでPass
確認済み(Full Repository Suite/H0001は実行していない)。

### D0103 Execution Confirmation

`D0103_EXECUTED = NO`。本Roundで`evidence_integration.py`・
`test_evidence_integration.py`はいずれも作成・変更していない。
D0103 ManifestはDry-Run Readyになったのみであり、実際のWriter/
Reviewer Executor起動は一切行っていない(`FakeExecutor`/実在repoへの
`validate`/`run --dry-run`によるRead-Only確認のみ)。

### Persistence / Commit対象・Scope

変更: `scripts/dev_workflow_lib/human_gate.py`(Human Gate False-
Positive修正)・`scripts/dev_workflow_lib/model.py`
(`TaskManifest.requested_actions`Field追加)・
`scripts/manifests/d0103_semantic_claim_evidence_integration_pilot.json`
(修復)・`13_tests/test_dev_workflow.py`・
`13_tests/test_dev_workflow_orchestrator.py`(Regression Test追加/
更新)。新規: `scripts/executor_config.example.json`。
`dev_workflow_lib/executor.py`/`orchestrator.py`/`acceptance.py`/
`gates.py`/`prompts.py`/`dev_workflow.py`本体・既存`lib/`
(Faithfulness/Normalization/Semantic Claims/Candidate Extraction、
Frozen Investment Module)はいずれも無変更。H0001は実行していない。

## DEV-AUTO-02.1.1 — Runtime HEAD Pinning

DEV-AUTO-02.1(`f36c3e6`)はACCEPTED/FROZENのまま。本Roundは新機能を
追加せず、DEV-AUTO-02.1完了直後に顕在化した1件の残存Bootstrap Defect
のみを修復した: D0103 Pilot Manifestに`expected_head`として現在の
HEAD SHAを直接埋め込むと、そのManifest自体をCommitした瞬間にHEADが
1つ進み、Manifestが即座にStaleになる(D0103の`expected_head`が
`a81d979`→`f36c3e6`へ実際に2Round連続でStaleになったことで発覚)。
**投資判断・市場Data取得・Backtest・BUY/SELL生成・ResearchArtifact
作成・SemanticClaim→Evidence統合・実Model API呼び出し・Trading/
Portfolio Automationは本Round自体もいずれも行わない**
(`INVESTMENT_LOGIC_CHANGED = NO`)。D0103は本Roundでも一切実装・実行
していない(`D0103_EXECUTED = NO`)。

### Stale Manifest HEAD Bootstrapの原因(§1)

循環構造そのものが原因: (1) ManifestへCommit時点のHEADを書く→
(2) そのManifestをCommitする→(3) Commit自体がHEADを1つ進める→
(4) Manifestの`expected_head`は書いた瞬間から既にStale。DEV-AUTO-02.1
で`expected_head`を`a81d979`→`a81d979`(自分自身のStarting HEAD)に
更新して解決したつもりが、その更新Commit自体が新しいHEAD(`f36c3e6`)
を生み、翌Round(本Round)開始時点で再びStaleになっていた——「Manifest
に確定Commit SHAを手動転記する」という設計そのものが必然的に毎回
Staleを再生産する構造的欠陥であり、値を最新化するその場しのぎでは
解決しない。

### 設計方針: Runtime HEAD Pinning(§1/§2)

「ManifestにCommit済みSHAを永続的に保持する」のをやめ、「Run開始時点
のHEADをそのRunの間だけImmutableな基準として使う」設計へ変更した:

- `TaskManifest.expected_head`に新しいSentinel文字列
  `RUNTIME_HEAD_SENTINEL = "CURRENT"`を追加した(`model.py`)。
  `expected_head`を省略・`null`指定した場合もこのSentinelへ
  Fallbackする(`from_dict()`)。
- `orchestrator.py`に`_resolve_manifest_head()`を追加した:
  `expected_head == "CURRENT"`の場合のみ、`run_task()`の実行開始
  直後(Dry-Run/本実行どちらも同じ1箇所)で`gates.resolve_head()`
  (新設、`git rev-parse HEAD`を比較なしにReadするだけのRead-Only関数)
  を1回だけ呼び、その結果を`expected_head`に持つ新しい`TaskManifest`
  (`dataclasses.replace()`で複製、元のFrozen Manifestは不変)を返す。
  以降`run_task()`内では、Local変数`manifest`をこの解決済みオブジェクト
  へ1度だけ差し替え、関数の残り全体(Human Gate・Head/Scope Check・
  Writer/Reviewer Prompt生成・全Closure Round)がこの同じオブジェクトを
  参照し続ける——**再解決(Repin)は一切行わない**。
- 明示的な40桁SHAが指定された場合は`_resolve_manifest_head()`が
  無変更でそのまま返す(Sentinelとの一致判定のみ、既存の厳密一致
  Checkの意味は一切変えていない、§3 Backward Compatibility)。

### Prompt/RunRecordへの反映(§5/§6)

Prompt生成関数(`build_writer_prompt()`等)自体は無変更のまま
`manifest.expected_head`を素直に埋め込む——上記の1箇所解決の結果、
Writer/Reviewer両Promptには常に解決済みの実SHAが入り、Sentinel文字列
`"CURRENT"`がPromptへ漏れることは無い(Testで直接確認: `"CURRENT"
not in prompt`)。`RunRecord.starting_head`も同じ解決済み値をそのまま
再利用する(新しいField追加は不要、既存Fieldをそのまま使う設計を
維持)。`DryRunReport`に`resolved_starting_head`Fieldを新設し、
Dry-Run JSON出力から解決済みSHAを直接確認できるようにした
(`dev_workflow.py`の`payload["dry_run_report"]`にも追加)。

### Writer/Reviewer Gate(§7/§8)

Step1(既存)のHead Checkに加え、Writer実行直前・Reviewer実行直前
(初回Round・全Closure Round)それぞれに明示的な`check_expected_head()`
再確認を追加した(いずれも同じPin済み`manifest.expected_head`との
比較、Sentinelの再解釈は行わない)。不一致であればAgentを一切呼ばず
即座に`STOP`する。既存のReviewer Read-Only Enforcement(実行前後の
`list_changed_paths()`比較)はそのまま維持し、変更していない。

### Closure Loopの不変性(§9)

`_resolve_manifest_head()`は`run_task()`の入口で1回だけ呼ばれ、
Closure Round(`while closure_round < max_closure_rounds`)の内部では
一切呼ばれない——Round内のWriter/Reviewer Gateは「同じ`manifest`
オブジェクトとの一致」を再確認するだけで、HEADの再解決(Repin)は
行わない。Testで直接確認: 初回Round・Closure Round双方でWriter/
Reviewerへ送られた全Promptが同一の解決済みSHAを含むこと。

### D0103 Manifestの修復(§4)

`scripts/manifests/d0103_semantic_claim_evidence_integration_pilot.json`
の`expected_head`を固定SHA(`a81d979`→本来は`f36c3e6`でも良いが、
これを書いた瞬間にまたStaleになる循環そのものを断つため)から
`"CURRENT"`へ変更した。**別の固定SHAへの置き換えは行っていない**
(§4「Do NOT replace it with another hard-coded SHA」)。CLIで直接
確認(実Repository、`git rev-parse HEAD` = `f36c3e6...`時点):
`run --dry-run`の出力で`human_gate_reason: null`・
`resolved_starting_head: "f36c3e6f55e4d1abbe43f13653cb548483595d9e"`・
`head_check.passed: true`・`executor_invocations: 0`・両Promptに
`Expected HEAD: f36c3e6f55e4d1abbe43f13653cb548483595d9e`が含まれる
ことを確認した(`scope_check`のみ本Round自体の未Commit差分により
`false`だが、これはHead/Human Gateとは独立した既存の別Gateであり、
D0103実行を意味しない)。D0103本体(`evidence_integration.py`)は本
Roundでも一切作成・実装していない。

### Regression Test(§11 A-H、全件追加・全件Pass)

`13_tests/test_dev_workflow_orchestrator.py`に追加: A(`expected_head=
"CURRENT"`はRun開始時のHEADへ解決され`head_check.passed=true`)・
B(Pin解決の`resolve_head()`をMonkeypatchしてPin値と実HEADを意図的に
乖離させ、Writer実行前にSTOP・Zero Writer Invocationを確認)・
C(明示的SHA=現在HEADはPASS)・D(明示的SHA≠現在HEADはSTOP、既存
`test_expected_head_mismatch_executes_zero_agents`と補完関係)・
E(初回Round・Closure Round双方の全Promptが解決済みSHAのみを含み、
Sentinel文字列`"CURRENT"`を一切含まない)・F(`RunRecord.starting_head`
が解決済みSHAであり`"CURRENT"`ではないことを`run_task()`の戻り値・
`load_run_record()`再読込の両方で確認)・G(Closure Round前後で
Writer/Reviewerへ送られる全Promptが同一の解決済みSHAを保持し続ける
=Repin無し)・H(D0103 Dry-Runで`head_check.passed=true`・Human Gate
Clear・`executor_invocations=0`)。既存2 Test
(`test_d0103_pilot_dry_run_succeeds_with_zero_executions`
[`resolved_starting_head`/Prompt内Resolved SHA/`"CURRENT"`不在の
Assertionを追加]・`test_d0103_pilot_non_dry_run_halts_before_any_
execution`[Runtime HEAD PinningによりHead Gate自体は常にPASSする
設計変更を反映し、STOP理由を「Head不一致」から「Executor未設定」
[`ExecutorRegistry.empty()`]へ更新——D0103_EXECUTED = NOという結論
自体は変更していない])を新設計に合わせて更新した。

### Static Gates / Regression

`ruff check`/`ruff format --check`(`scripts/dev_workflow.py`・
`scripts/dev_workflow_lib/model.py`・`gates.py`・`orchestrator.py`・
`13_tests/test_dev_workflow.py`・`test_dev_workflow_orchestrator.py`):
全File Pass。`mypy --strict`(`dev_workflow.py`・`model.py`・
`gates.py`・`orchestrator.py`、変更したProduction File 4本):
Success, no issues found。Targeted Pytest: `test_dev_workflow.py`
(50 Test、無変更)・`test_dev_workflow_orchestrator.py`(36 Test、
28+新規8)、合計86 Test全てPass。`13_tests/`全体(1770 Test)も
Cross-Contamination無しでPass確認済み(Full Repository Suite/H0001は
実行していない)。

### D0103 Execution Confirmation

`D0103_EXECUTED = NO`。本Roundで`evidence_integration.py`・
`test_evidence_integration.py`はいずれも作成・変更していない。
D0103 ManifestはRuntime HEAD Pinningへ移行しDry-Run Readyのまま
維持されたのみであり、実際のWriter/Reviewer Executor起動は一切
行っていない(`FakeExecutor`/実在repoへの`run --dry-run`による
Read-Only確認のみ)。

### Persistence / Commit対象・Scope

変更: `scripts/dev_workflow_lib/model.py`(`RUNTIME_HEAD_SENTINEL`
定数+`expected_head`Default化)・`scripts/dev_workflow_lib/gates.py`
(`resolve_head()`新設)・`scripts/dev_workflow_lib/orchestrator.py`
(`_resolve_manifest_head()`+Writer/Reviewer Gate追加+
`DryRunReport.resolved_starting_head`Field追加)・
`scripts/dev_workflow.py`(`resolved_starting_head`をJSON出力へ追加)・
`scripts/manifests/d0103_semantic_claim_evidence_integration_pilot.json`
(`expected_head`をSentinelへ変更)・
`13_tests/test_dev_workflow_orchestrator.py`(Regression Test追加/
更新)。`13_tests/test_dev_workflow.py`・`dev_workflow_lib/human_gate.py`
/`acceptance.py`/`executor.py`/`prompts.py`/`run_record.py`・既存
`lib/`(Faithfulness/Normalization/Semantic Claims/Candidate
Extraction、Frozen Investment Module)はいずれも無変更。H0001は
実行していない。

## DEV-AUTO-02.2 — Windows UTF-8 Subprocess Hardening

DEV-AUTO-02.1.1(`7af19f2`)はACCEPTED/FROZENのまま。本Roundも新機能を
追加せず、実際のD0103 Orchestrator Runで顕在化したExecution Boundary
Bugのみを修復した。**投資判断・市場Data取得・Backtest・BUY/SELL生成・
ResearchArtifact作成・SemanticClaim→Evidence統合・実Model API呼び出し
(本Roundの唯一の例外はSmoke Test用の無害な単発`claude -p`呼び出しのみ、
下記参照)・Trading/Portfolio Automationは本Round自体もいずれも行わない**
(`INVESTMENT_LOGIC_CHANGED = NO`)。D0103は本Roundでも一切実装・実行
していない(`D0103_EXECUTED = NO`)。

### 実D0103 RunでのCrash(§0-§1)

実際のD0103 Orchestrator Runで、Claude CLIが利用可能になりWriter
Subprocessが起動された直後、親Python ProcessがSubprocess Output読み取り
中に`UnicodeDecodeError: 'cp932' codec can't decode byte ...`でCrashした。
根本原因は`LocalCommandExecutor.execute()`が`subprocess.run(..., text=True)`
を使っており、Windows既定のANSI Code Page(`locale.getpreferredencoding()`
→ 本環境では`cp932`)でSubprocess Outputを暗黙にDecodeしていたこと。
Claude CLIはUTF-8でJSON/Textを出力するため、Non-ASCII文字(例:
`検証結果`・`→`・`✓`)を含むOutputでDecodeが失敗する。Decode自体が
Subprocess Reader Thread内で発生し例外がそこで失われるため、後続の
`writer_exec_result.stdout`が実質的に空/欠落Data化し、
`WriterResult.from_raw_output(...)` → `_extract_json_object()` →
`raw_output.strip()`で`AttributeError`としてCLI外へ露出していた。
これはExecution Transport Bugであり、D0103のSemantic Bugではない
(Faithfulness/Evidence/SemanticClaim等のLogicには一切触れていない)。

### 修正(§2-§5): Explicit UTF-8 + Fail Closed

`scripts/dev_workflow_lib/executor.py`の`LocalCommandExecutor.execute()`
を、`subprocess.run(..., text=True)`(Ambient Locale依存)から
`capture_output=True`のみ(`text`未指定、Raw Bytes Capture)へ変更し、
`stdout`/`stderr`を新設した`_decode_utf8_strict()`ヘルパーで明示的に
`bytes.decode("utf-8", errors="strict")`する設計へ変更した(選択肢B、
`locale.getpreferredencoding()`・Windows ANSI Code Page・`PYTHONUTF8`
環境変数のいずれにも依存しないDeterministic Contract)。`prompt_via=
"stdin"`側も`prompt.encode("utf-8")`でBytesとして送信するよう変更し、
入出力双方をUTF-8固定にした。

Decode失敗(不正なUTF-8 Byte列)は`UnicodeDecodeError`を`errors=
"ignore"`等でSilentに握りつぶさず、`returncode=-1`・空`stdout`・
診断可能な`stderr`メッセージを持つ構造化`AgentExecutionResult`へ
変換してFail Closedする(通常のSubprocess異常終了・Timeout・
起動失敗[`OSError`]と同じ形の失敗ChannelへUnicodeDecodeErrorを
合流させた——新しいError分類は増やしていない)。Timeout発生時
(`subprocess.TimeoutExpired`)の部分出力Decodeにも同じStrict Decode
+Fail Closedを適用した。

これにより`orchestrator.py`側の既存Contract(`writer_exec_result.
returncode != 0`ならWriter Result Parserへ到達する前にSTOP)がDecode
失敗Caseでもそのまま成立し、`WriterResult`/`ReviewerResult`の
Parserが不正なOutputで呼ばれる経路自体が発生しなくなった。

念のためParser境界自体(`agent_results.py`の`_extract_json_object()`)
にも`raw_output`が`str`でない場合(例: 契約に反する`AgentExecutor`
実装が`None`を返した場合)の明示Guardを追加し、`AttributeError`では
なく制御された`ValueError`(既存Contract通り`orchestrator.py`が
`STOP`へMapする)にFail Closedするようにした。

### Writer/Reviewer/Closure共通(§9)

`LocalCommandExecutor.execute()`はRoleごとの分岐を持たない設計
(`del role`)のまま変更していないため、修正は共有Adapter1箇所のみで
Writer・Reviewer・Closure Writer・Closure Reviewerの4経路全てに
一律適用される。個別Roleごとの修正は行っていない。

### D0103 Partial Working Tree Preservation(§10)

本Round開始時点で`Japanese_Equity_Lab/lib/disclosures/
evidence_integration.py`・`Japanese_Equity_Lab/13_tests/
test_evidence_integration.py`がUntrackedとして存在していた(失敗した
実D0103 Writerによる部分出力の可能性)。本Roundではこれらを削除・
Reset・Checkout・編集・Stageのいずれも行っていない。DEV-AUTO-02.2の
Commitにも含めていない(§15参照)。同様に`.agents/`・`.codex/`・
`AGENTS.md`・`Japanese_Equity_Lab/02_company_research/7203_Toyota_Motor/`
にも一切触れていない。

### Regression Test(§6-§8)

新設`13_tests/test_dev_workflow_executor.py`(10 Test): 実Subprocess
(`sys.executable -c ...`)を`LocalCommandExecutor`経由で実際に起動し、
(1) cp932では表現できないUTF-8文字(`検証結果 → ✓`)を含むStdout/Stdin
往復が正しくDecodeされること、(2) 意図的に不正なUTF-8 Byte列を出力する
Child ProcessでStdout/Stderr双方が`UnicodeDecodeError`を外部へ漏らさず
`returncode=-1`のFail Closedへ変換されること、(3) `WriterResult`/
`ReviewerResult.from_raw_output(None)`および非`str`入力が`AttributeError`
ではなく`ValueError`になること、(4) `AgentExecutionResult.stdout`が
Decode失敗後も常に`str`型であること、(5) WRITER/REVIEWER両Roleで
挙動が同一であることを確認する。

`13_tests/test_dev_workflow_orchestrator.py`に`_NoneStdoutExecutor`
(実D0103 Crashと同型の`stdout=None`を返す不良`AgentExecutor`Double)を
追加し、`test_none_stdout_from_writer_executor_stops_without_raising`・
`test_none_stdout_from_reviewer_executor_stops_without_raising`の2 Test
を新設: Public Orchestration Boundary(`run_task()`)がこの経路でも
`AttributeError`/`TypeError`をRaiseせず`OrchestratorOutcome.STOP`を
返すことを確認する(Writer側はReviewer未起動でZero Invocationのまま
STOPすることも合わせて確認)。

### Static Gates / Regression

`ruff check`/`ruff format --check`(`scripts/dev_workflow_lib/
executor.py`・`agent_results.py`・`13_tests/test_dev_workflow_
executor.py`・`test_dev_workflow_orchestrator.py`): 全File Pass。
`mypy --strict`(`executor.py`・`agent_results.py`、変更した
Production File 2本): Success, no issues found。Targeted Pytest:
`test_dev_workflow.py`(50 Test)・`test_dev_workflow_orchestrator.py`
(38 Test、既存36+新規2)・`test_dev_workflow_executor.py`(10 Test、
新設)、合計98 Test全てPass。

### Real Smoke Test(§13)

`LocalCommandExecutor(command=("claude", "-p", "--output-format",
"json"))`経由で実際のClaude CLIへ`"Reply with exactly: UTF8_OK_検証"`
を送信し(D0103は起動せず、非編集・単発の無害なPrompt)、
`returncode=0`・`timed_out=False`・`stdout`がJSONとして正しく
Parse可能であることを確認した。返された`result`Fieldの文字列を
Codepoint単位で検証し(`検証` = 「検証」)、`cp932` Decode
Errorが一切発生していないことを確認した。

### D0103 Execution Confirmation

`D0103_EXECUTED = NO`。本Roundで`evidence_integration.py`・
`test_evidence_integration.py`はいずれも作成・変更していない
(既存のUntracked状態をそのまま保持、§10参照)。本Round内で実際に
D0103のWriter/Reviewer Roleを起動したのは上記Real Smoke Test
(無害な単発Prompt、Repository編集Capability無し)のみであり、
D0103 Manifestに基づくRunそのものは実行していない。

### Persistence / Commit対象・Scope

変更: `scripts/dev_workflow_lib/executor.py`
(`LocalCommandExecutor.execute()`をRaw Bytes Capture+明示UTF-8 Strict
Decode+Fail Closedへ変更、`_decode_utf8_strict()`新設)・
`scripts/dev_workflow_lib/agent_results.py`
(`_extract_json_object()`に非`str`Guard追加)・
`13_tests/test_dev_workflow_executor.py`(新設)・
`13_tests/test_dev_workflow_orchestrator.py`
(`_NoneStdoutExecutor`+Regression Test2件追加)・本`DECISIONS.md`。
`scripts/dev_workflow.py`・`dev_workflow_lib/model.py`/`gates.py`/
`orchestrator.py`/`human_gate.py`/`acceptance.py`/`prompts.py`/
`run_record.py`・既存`lib/`(Faithfulness/Normalization/Semantic
Claims/Candidate Extraction、Frozen Investment Module)はいずれも
無変更。`Japanese_Equity_Lab/lib/disclosures/evidence_integration.py`・
`Japanese_Equity_Lab/13_tests/test_evidence_integration.py`は本Commitに
含めない(§10)。H0001は実行していない。

## DEV-AUTO-02.2.1 — Claude CLI Output Transport Closure

DEV-AUTO-02.2(`9f214ec`)はACCEPTED/FROZENのまま。本RoundもD0103は
実行せず(`D0103_EXECUTED = NO`)、既存の`evidence_integration.py`・
`test_evidence_integration.py`(Untracked)・`.agents/`・`.codex/`・
`AGENTS.md`・`02_company_research/7203_Toyota_Motor/`には一切触れて
いない。

**問題**: `claude -p --output-format json`は実際に実Claude CLIへ
確認したところ、Agentの回答をClaude CLI固有の外側Envelope Object
(`duration_api_ms`/`session_id`/`usage`/.../`result`/...)へ包み、
Workflow JSON(`{"status":...}`等)はそのEnvelopeの`result`Fieldへ
二重Encodeされた文字列として入る。`WriterResult`/`ReviewerResult`
(`agent_results.py`)はこのEnvelopeを一切知らないため、`status`/
`verdict`が見つからずFail Closed(`ValueError`)する経路しかなかった。

**修正(Config-Onlyの最小修正)**: `scripts/executor_config.example.json`
のWriter/Reviewer両CommandをClaude CLI実`--help`で確認済みの
`--output-format text`(既定値でもある)へ変更。`text`はEnvelope無しの
Model自身の回答のみを返し、既存Prompt(`prompts.py`)が要求する
「LAST行が単一JSON Object」形式とそのまま噛み合う。`agent_results.py`・
`executor.py`等のCore/Parserには一切手を入れていない
(Provider固有UnwrapをCoreへ追加しない、Capability-Based/
Provider-Agnostic設計を維持)。

副次的に、Reviewer Commandの実LocalCommandExecutor経由Smoke Testで
別のTransport Bugを発見・修正した: `--disallowedTools <tools...>`は
Variadicであり、`prompt_via="arg"`がCommand末尾へ追加するPromptを
そのまま追加のDisallowedTools要素として飲み込んでしまい、
`claude`が「Input must be provided either through stdin or as a
prompt argument」で失敗する経路が実在した。Reviewer Command配列の
末尾に`--`(End-of-Options Marker)を追加してこれを閉じた
(これも実行結果で確認済みのConfig-Only修正)。

**確認**: (1) `claude -p --output-format json --permission-prompts
none "..."`を実行し、外側Envelope構造を実際に確認、`result`Fieldに
Workflow JSONがEscape文字列として入ることを確認。(2)
`claude --help`で`--output-format`が`text`(既定)/`json`/`stream-json`
のみを受け付けることを確認(推測なし)。(3)
`LocalCommandExecutor`+修正後Reviewer/Writer Commandを実際に起動し
(Working DirectoryはRepository外のScratch Dirへ隔離、Investment
Fileは一切対象にしていない)、`WriterResult.from_raw_output()`・
`ReviewerResult.from_raw_output()`双方が実Claude CLI Stdoutを正しく
Parseできることを確認した。(4) Envelope全体(Top-Levelに`status`も
`verdict`も存在しない)を直接ParserへPassすると、Coreが独自Unwrapを
持たないままFail Closedすることを確認した。(5) 日本語UTF-8を含む
LAST行JSONが正しくParseされることを確認した。

**Regression Test**: `13_tests/test_dev_workflow_executor.py`へ6 Test
追加(既存10 + 新規6 = 16、全Pass) —
`test_example_executor_config_uses_parser_compatible_text_output_format`・
`test_example_reviewer_config_terminates_disallowed_tools_before_prompt`・
`test_writer_result_fails_closed_on_raw_claude_cli_json_envelope`・
`test_reviewer_result_fails_closed_on_raw_claude_cli_json_envelope`・
`test_writer_result_parses_last_line_of_text_output_with_japanese_utf8`・
`test_reviewer_result_parses_last_line_of_text_output_with_japanese_utf8`。

**Static Gates**: `ruff check`/`ruff format --check`
(`test_dev_workflow_executor.py`): Pass。`mypy`
(`agent_results.py`・`executor.py`、変更対象Production File):
Success, no issues found(`test_dev_workflow_executor.py`単体実行時に
Repository既存・本変更と無関係のNumPy Stub互換性Error
[`mypy python_version=3.11` vs 実行環境Python 3.14のNumPy Stub]が
出るが、変更前の既存Testでも同一Errorが再現するため、本Roundの
変更とは無関係の既存環境問題として扱う)。Targeted Pytest:
`test_dev_workflow.py`・`test_dev_workflow_orchestrator.py`・
`test_dev_workflow_executor.py`合計104 Test全てPass。

**Persistence / Commit対象・Scope**: 変更:
`scripts/executor_config.example.json`(Writer/Reviewer両Commandを
`--output-format text`へ、Reviewer Commandへ`--`追加)・
`13_tests/test_dev_workflow_executor.py`(Regression Test6件追加)・
本`DECISIONS.md`。Core(`agent_results.py`・`executor.py`・
`orchestrator.py`・`prompts.py`・`model.py`・`gates.py`・
`human_gate.py`・`acceptance.py`・`run_record.py`・`dev_workflow.py`)・
既存`lib/`はいずれも無変更。D0103は実行していない(§参照)。H0001は
実行していない。

## DEV-AUTO-02.2.2 — Agent Output Diagnostics

DEV-AUTO-02.2.1(`b962721`)はACCEPTED/FROZENのまま。本RoundもD0103は
実行せず(`D0103_EXECUTED = NO`)、既存の`evidence_integration.py`・
`test_evidence_integration.py`(Untracked)・`.agents/`・`.codex/`・
`AGENTS.md`・`02_company_research/7203_Toyota_Motor/`には一切触れて
いない。H0001も実行していない。

**問題**: HEAD `b962721`での実D0103 Runで、Writer実行自体は成功した
(`returncode=0`)がWriterResultのParseが`malformed writer result:
agent output is not valid JSON: Expecting value: line 1 column 1
(char 0)`で失敗しSTOPした。しかしRunRecordには`writer_result = null`・
`review_result = null`・`reason = "malformed writer result ..."`しか
残らず、実際のWriter Raw stdout/stderrがどこにも永続化されていない
ため、実際に何が返ってきたのか(空文字列か、破損したJSONか、Envelope
混入か等)を後から一切診断できなかった(Observability Gap)。

**修正方針**: WriterResult/ReviewerResultのSchema・「LAST行が単一JSON
Object」というParser Contract自体には一切手を入れず(No parser
relaxation、Fenced JSON対応やNatural Language抽出も追加しない)、
実行ごとの生Diagnosticsを別途・独立して常に保持するだけの
Observability専用層を追加した。

`scripts/dev_workflow_lib/run_record.py`に`ExecutionDiagnostics`
(`returncode`/`timed_out`/`stdout`/`stderr`、`MAX_DIAGNOSTIC_CHARS`
[20,000文字]でBoundし超過分は`stdout_truncated`/`stderr_truncated`で
必ず明示)を新設し、`RunRecord`へ`writer_execution`/
`reviewer_execution`/`closure_writer_executions`/
`closure_reviewer_executions`(Closure Roundは`closure_round`の
Index順にAppendする最小Tuple構造、独自のRound Key Dictは導入しない)
を追加した。

`scripts/dev_workflow_lib/orchestrator.py`は、Writer/Reviewer/Closure
Writer/Closure Reviewerいずれの実行後も、`WriterResult`/
`ReviewerResult.from_raw_output()`のParse成否に関わらず(成功時も
`malformed ...`でSTOPする時も)`ExecutionDiagnostics`を`RunRecord`へ
渡すよう変更した。これにより、実際にD0103 Runで起きたような
Malformed Writer Result Caseでも、以後は生stdout/stderrがRunRecordの
JSON Fileに残る。

`_bounded()`(`run_record.py`)は`AgentExecutionResult.stdout`/`stderr`
が(型Hintのみで強制されないため)非`str`だった場合でも
`AttributeError`/`TypeError`を送出せずPlaceholder文字列へ変換する
よう実装した——実装中に`_NoneStdoutExecutor`(DEV-AUTO-02.2の既存
Regression Test Double、`stdout=None`を返す契約違反Executor)経由で
このCrash経路を実際に踏んで発見し、修正した(Observability層自体が
新しいCrash経路を持ち込んではならない)。

`scripts/dev_workflow.py`の`status`Commandは、`RunRecord.to_dict()`の
出力(Storage側で既にBound済み)をさらにCLI表示専用の短いPreview
(既定2,000文字)へ切り詰めて表示するようにした
(`_diagnostics_preview()`)。切り詰めた場合は`stdout_preview_truncated`/
`stderr_preview_truncated`で必ず明示し(Storage側の`stdout_truncated`/
`stderr_truncated`とは独立したFlag)、Diagnosisに必要なDataを無言で
隠すことはない。Storage側の値自体(Run Record JSON File)は変更しない。

**Regression Test**: `13_tests/test_dev_workflow_orchestrator.py`へ
8 Test追加(Malformed Writer/Reviewer結果でのDiagnostics永続化・
非0 Returncodeでのstderr/returncode保持・Timeout Flag保持・正常系の
挙動不変・Closure RoundでのRound別Diagnostics保持・巨大Outputの
決定的Truncation・RunRecordのJSON往復)。
`13_tests/test_dev_workflow.py`へ2 Test追加(`status`CLIが
`writer_execution`/`reviewer_execution`を実際に表示すること、小さな
Diagnosticsは切り詰めずそのまま表示されること)。既存の
`test_none_stdout_from_writer/reviewer_executor_stops_without_raising`
(DEV-AUTO-02.2)が新設Diagnostics層のCrashを実際に検出したため、
そのまま既存Regressionとして維持している。

**Static Gates**: `ruff check`/`ruff format --check`
(`run_record.py`・`orchestrator.py`・`dev_workflow.py`・
`test_dev_workflow.py`・`test_dev_workflow_orchestrator.py`): Pass。
`mypy --strict`(`run_record.py`・`orchestrator.py`・
`dev_workflow.py`): Success, no issues found。Targeted Pytest:
`test_dev_workflow.py`・`test_dev_workflow_orchestrator.py`・
`test_dev_workflow_executor.py`合計114 Test全てPass。

**Persistence / Commit対象・Scope**: 変更:
`scripts/dev_workflow_lib/run_record.py`(`ExecutionDiagnostics`新設、
`RunRecord`へDiagnostics4Field追加)・
`scripts/dev_workflow_lib/orchestrator.py`(全実行箇所でDiagnostics
Captureを配線)・`scripts/dev_workflow.py`(`status`のDiagnostics
Preview表示)・`13_tests/test_dev_workflow_orchestrator.py`
(Regression Test8件追加、`FakeExecutor`へ`stderr`Field追加)・
`13_tests/test_dev_workflow.py`(Regression Test2件追加)・本
`DECISIONS.md`。`agent_results.py`(WriterResult/ReviewerResult
Schema・Parser Contract)・`prompts.py`・`model.py`・`gates.py`・
`human_gate.py`・`acceptance.py`・`executor.py`・既存`lib/`はいずれも
無変更。D0103は実行していない。`evidence_integration.py`・
`test_evidence_integration.py`は本Commitに含めない。H0001は実行して
いない。

## DEV-AUTO-02.3 — Noninteractive Validation Permissions

DEV-AUTO-02.2.2(`0556d05`)はACCEPTED/FROZENのまま。本RoundもD0103は
実行せず(`D0103_EXECUTED = NO`)、既存の`evidence_integration.py`・
`test_evidence_integration.py`(Untracked)・`.agents/`・`.codex/`・
`AGENTS.md`・`02_company_research/7203_Toyota_Motor/`には一切触れて
いない。H0001も実行していない。

**実D0103 Writer Runでの権限拒否証拠**: HEAD `0556d0521...`での実
D0103 Writer Runで、Writer自身(`build_writer_prompt`の指示による
自己検証: 「Run every test listed under Targeted tests and every check
listed under Static checks before reporting the change as done」)が
`git status`・`python -m pytest ...`を実行しようとし、いずれも
「Approval Surfaceの無いNoninteractive Session」として自動Denyされた
(Writer自身のRaw stdoutにその旨が明記されていた)。旧Config
(`--permission-mode acceptEdits --permission-prompts none`のみ)は
File編集/書込Tool Callのみを自動承認し、Bash Callは一切自動承認しない
ため、`--permission-prompts none`によりBash実行は常にDenyされていた
(Approval Prompt自体が発生しない、Fail Closed)。同様にReviewer側も
`model.py`の`ROLE_CAPABILITIES`が`CAN_RUN_TESTS`をREVIEWERに宣言する
一方、旧Config(`--restricted`のみ)はBash自体を除去しており、
Capabilityが名目上のみで実効していなかった。

**実Claude CLI Permission Syntaxの確認(推測禁止)**: `claude --help`で
`--allowedTools`/`--disallowedTools <tools...>`("Comma or
space-separated list...(e.g. \"Bash(git *) Edit\")")・`--tools
<tools...>`("--restrictedがBash等を除去、`--tools`で明示的に指定した
Toolのみ復元可能")・`--permission-mode <acceptEdits|auto|
bypassPermissions|manual|dontAsk|plan>`・`--permission-prompts
<host|none>`を確認した。実CLIへの一連のReal Smoke Run(`--output-format
json`をDiagnostics目的でのみ使用し、`permission_denials`配列で実際に
何がDenyされたかを直接観測、`--output-format text`という本番Contract
自体は変更していない)により、以下を実際に確認した(推測ではない):
- `Bash(<prefix> *)`はSingle・非Chain Commandの Prefix Matchとして機能
  する(`Bash(git *)`は`git rev-parse HEAD`単体を許可するが、
  `git rev-parse HEAD; echo $?`のようなChained Commandは別Entryとして
  Denyされる——単純なPrefix Ruleの回避手段にはならない)。
- `--disallowedTools`は同じCommandに対する`--allowedTools`の広いMatch
  より優先される(`Bash(git *)`がAllowされていても`Bash(git reset *)`
  をDisallowすれば`git reset --hard HEAD`は実際にDenyされ、対象File
  も変化しなかったことを確認)。
- `--restricted --tools Bash`は、`--restricted`の他の保護
  (User/Project/Local Settings無視、File Tool作業Dir限定、
  bypassPermissions拒否、Settings/Git/Tool-Config書込のHuman/Handler
  限定)を保ったまま、Bash Toolのみを復元できる。
- `--permission-mode plan`は、実際の`build_reviewer_prompt()`規模の
  Taskに対しては`~/.claude/plans/...`へのPlan File作成を要求し、
  `--restricted --tools Bash`(Writeなし)ではPlan File自体を作成できず
  (Bash経由の作成試行もSensitive Pathとして自動Deny)、「誰も答え
  られないApproval待ち」に陥ることを実Smoke Runで確認した(Result
  Textに「Exit/disable plan mode」等、人間への介入依頼が明示されて
  いた)。`--permission-mode dontAsk`へ切り替えたところ、同じ
  `build_reviewer_prompt()`でこのDeadlockが発生せず、かつ
  `--permission-prompts none`・`--allowedTools`/`--disallowedTools`の
  挙動(Git Mutation試行のDeny・git logが変化しないこと)は`plan`の
  ときと同一のままであることを確認した。

**Writer Requirement対応**: `scripts/executor_config.example.json`の
`CAN_EXECUTE_WRITER`へ`--allowedTools`(`Bash(git status *)`・
`Bash(git diff *)`・`Bash(git rev-parse *)`・`Bash(python *)`・
`Bash(ruff *)`・`Bash(mypy *)`、Manifestの`targeted_tests`/
`static_checks`が実際に使うCommand Classのみ)と`--disallowedTools`
(`Bash(git push *)`・`Bash(git commit *)`・`Bash(git add *)`・
`Bash(git reset *)`・`Bash(git clean *)`・`Bash(git branch *)`・
`Bash(git checkout *)`、Writerの`ROLE_CAPABILITIES`には
CAN_COMMIT/CAN_PUSHがそもそも無いため全て不要)を追加した。
Prompt指示だけに頼らず、破壊的操作をTool-Level側でも明示的に拒否する
(§2「Do not rely solely on prompt instructions for destructive
operations if a tool-level restriction is available」)。

**Reviewer Requirement対応**: `CAN_EXECUTE_READ_ONLY_REVIEWER`の
Permission Modeを`plan`から`dontAsk`へ変更し、`--restricted`の直後へ
`--tools Bash`を追加してBash Toolのみ復元、Writerと同じ`--allowedTools`
(Git Status/Diff/Rev-Parse・python・ruff・mypy)を追加、既存の
`--disallowedTools Edit,Write,MultiEdit,NotebookEdit`へGit Mutation
Subcommand(push/commit/add/reset/clean/branch/checkout)を追加した。
Reviewerの`ROLE_CAPABILITIES`はCAN_REVIEW_READ_ONLY/CAN_RUN_TESTSの
みでCAN_EDIT_REPO/CAN_COMMIT/CAN_PUSHを持たない。Orchestrator側の
実行前後Git状態Diff比較(`orchestrator.py`、DEV-AUTO-02 §6)は無変更の
まま独立した第2防御Layerとして機能する。

**Command-Policy Engine不追加**: `orchestrator.py`・`agent_results.py`
等のCore Workflow Semanticsには一切手を入れていない。Manifest-Derived
Commandの許可はV1としてExecutor Config側の既知Tool許可List
(`--allowedTools`)のみで実現し、独自のShell Parsing/Command-Policy
Engineは導入していない(§4)。

**Regression Test**: `13_tests/test_dev_workflow_orchestrator.py`へ
DEV-AUTO-02.3 §11 A-Hの11 Test追加(既存`test_I`もMulti-Element
`--disallowedTools`値に対応する`_flag_values()`Helperへ更新、破壊せず
継続Pass)。Config-Level Allow/Deny Pattern確認・Reviewerの
Capability Model確認+Orchestrator Mutation検知の統合Test・Permission
Modeの`plan`/`manual`不使用確認・破壊的Git操作のDeny確認・実Claude
CLIを使わない(実通信なし)Stub Subprocess経由でのTransport
(Trailing `--`によるPrompt非欠落)+WriterResult/ReviewerResult実際の
Parse成功確認・UTF-8 Prompt往復確認・WriterResult/ReviewerResultの
Schema不変確認、全てPass。実Claude CLIへの実際のSmoke Run(本
DECISIONS内で報告した内容)はTest Suiteの一部としては追加していない
(`.claude/CLAUDE.md`「外部APIへの実通信はTestで行わない」)。

**Static Gates**: `ruff check`/`ruff format --check`
(`test_dev_workflow_orchestrator.py`): Pass。`mypy --strict`
(`test_dev_workflow_orchestrator.py`)は本Roundの変更とは無関係の
既存NumPy Stub互換性Error(DEV-AUTO-02.2.1で既報告、`mypy
python_version=3.11` vs 実行環境Python 3.14のNumPy Stub)で
Type-Checkできない(未変更の他のTest Fileでも同一Errorが再現、
DEV-AUTO-02.2.1参照)。本Round自体は`.py`のProduction Fileを一切
変更していない(変更はConfig JSON 1件とTest File 1件のみ)。Targeted
Pytest: `test_dev_workflow.py`・`test_dev_workflow_orchestrator.py`・
`test_dev_workflow_executor.py`合計124 Test全てPass。

**Persistence / Commit対象・Scope**: 変更:
`scripts/executor_config.example.json`(Writer/Reviewerへ
`--allowedTools`/`--disallowedTools`追加、ReviewerへPermission Mode
変更[`plan`→`dontAsk`]+`--tools Bash`追加)・
`13_tests/test_dev_workflow_orchestrator.py`(Regression Test追加、
`test_I`のHelper更新)・本`DECISIONS.md`。`orchestrator.py`・
`agent_results.py`・`executor.py`・`prompts.py`・`model.py`・
`gates.py`・`human_gate.py`・`acceptance.py`・`run_record.py`・
`dev_workflow.py`・既存`lib/`はいずれも無変更。D0103は実行していない。
`evidence_integration.py`・`test_evidence_integration.py`は本Commitに
含めない。H0001は実行していない。

## DEV-AUTO-02.4 — Host-Side Validation Boundary

**Repository Reality(§0、開始時点での予期しないDrift)**: 本Round開始時
Expected HEADは`e9faf36`(DEV-AUTO-02.3)だったが、実際のHEADは
`cf89b6e0a3b0abb4e99e7468231f809601934701`(コミットMessage
「DEV-AUTO-02.4: move validation to host orchestrator」)だった。この
Commitの実際の中身を確認したところ、本Round(DEV-AUTO-02.4)が実装
すべきArchitecture変更(Host Validation等)は一切含まれておらず、
`.agents/`・`.codex/`・`AGENTS.md`・
`Japanese_Equity_Lab/02_company_research/7203_Toyota_Motor/
research_artifacts.jsonl`・D0103 Partial Files
(`evidence_integration.py`・`test_evidence_integration.py`)を
Bulk追加しただけのCommitだった――過去4 Round(DEV-AUTO-02.2〜02.3)が
一貫して「Untracked/Unstagedのまま保存する」よう明示的に指示していた
File群がこのCommit 1件でまとめてTrackedになっている。Commit
Messageと実際のDiffが一致しない不審な状態だが、Git Historyを書き換え
(`reset`/Force Push等)ることはせず、指示通り「Repository Realityを
そのまま使う」方針で本Roundを進めた――D0103本体
(`evidence_integration.py`)には一切追加の変更を加えていない。

**実D0103 Writer Run(§9)の実際の証拠**: HEAD `0556d05`(DEV-AUTO-02.2.2
Commit)時点での実D0103 Writer Runは、既存Partial実装を正しく検査し、
Targeted Test(`pytest`)を実行して**9/9 PASS**を観測したが、
Static Checks(ruff/mypy)はWriter自身のNoninteractive Claude CLI
Subprocess環境がGlobal Python PATH(Repository-Local`.venv`ではない)
しか見えず実行できなかった(pytestは偶然Global PATH上にも入っていた
ため動いたが、ruff/mypyは入っていなかった)。ruff相当のManual
Inspectionをruff実行と同一視することはできない。したがって
**D0103はこのRoundでもUNACCEPTEDのまま**である
(`D0103_ACCEPTED = NO`)。別途、Reviewer側の実行でWriter結果が
```json Markdown Fenceに包まれ、既存の厳密LAST行Parserに正しく
拒否される(Fail Closed、Parser自体のBugではない)事例も観測された。

**Root Cause**: DEV-AUTO-02.3はWriter/Reviewerの両Agentに
`Bash(python *)`/`Bash(ruff *)`/`Bash(mypy *)`Permissionを与える
ことでNoninteractive Session内でのTest/Static Check実行を可能にした
が、実際にはAgent Subprocessから見えるPATHがRepository固有の`.venv`
と一致しない、という別種の問題を解決していなかった。DEV-AUTO-02.3の
方向性(Agent Shell権限をさらに広げる)を継続しても解決しないため、
本Roundでは**Validation実行責務そのものをAgentから外す**
Architectural変更を行った(§1)。

**Host-Side Validation Boundary(§1/§2)**: 新設
`scripts/dev_workflow_lib/host_validation.py`の
`run_manifest_validation(targeted_tests, static_checks, *, repo_root,
timeout_seconds)`が、`manifest.targeted_tests`→`static_checks`の順に
Command文字列をHost自身(Orchestrator Process、LLM非関与)が
`repo_root`をCwdとして直接`subprocess.run(shell=True)`実行する。
`CommandResult`(command/returncode/stdout/stderr/timed_out、
`MAX_COMMAND_OUTPUT_CHARS`[20,000文字]でBound)と`ValidationResult`
(targeted_tests/static_checks双方の`CommandResult`Tuple、
`targeted_tests_passed`/`static_checks_passed`/`passed`/
`first_failure`Property)を返す。最初の失敗Commandで即
Short-Circuitし(既存`run_targeted_validation`と同じFail Closed
契約)、`to_dict()`/`from_dict()`でJSON往復可能。LLMは一切関与せず、
実行対象は常に`TaskManifest.targeted_tests`/`static_checks`という
既存Structured Fieldの文字列そのものであり、Agent(WriterResultの
`summary`等自由記述Field含む)が独自に発明したCommandが実行される
経路は構造的に存在しない(§2「No shell command invented by Agent」、
`test_K_orchestrator_never_invents_validation_commands`で固定)。

**Destructive-Operation Protection(§11)**: `find_forbidden_
validation_command()`が`targeted_tests`/`static_checks`のCommand
文字列自体に`git push`/`commit`/`add`/`reset`/`clean`/`checkout`/
`branch`のいずれかが含まれていないかを実行前にScanし、1件でも
該当すれば**両Category一切実行せず**`blocked_reason`付きの
`ValidationResult`を返す(`orchestrator.py`はこれをSTOPへMap)。
H0001/Locked Test混入については、既存`human_gate.
requires_human_approval()`のScan対象へ`static_checks`を追加した
(従来`targeted_tests`のみScanしており、`static_checks`側だけの
抜け穴が存在した——DEV-AUTO-02.4で初めてHostが`static_checks`も
直接実行するようになったため、同じ立場でScan対象に加える必要が
あった)。いずれもAgent実行より前(Writer起動前)にSTOP/
HUMAN_APPROVAL_REQUIREDへ倒れる。

**Orchestrator配線(§4)**: `orchestrator.py`から`run_targeted_
validation()`(GateResult返却、`subprocess`直呼び出し)を削除し、
初回Round・Closure Round双方で`run_manifest_validation()`を呼ぶ
よう変更した。既存の実行順序(Repository Gate→Writer→Scope Gate→
Host Validation→Reviewer→Acceptance Gate、Closure Roundも同様に
Closure Writer→Host Validation→Closure Reviewer)はDEV-AUTO-02.1
時点から変わっていない――変わったのは「WriterResult/
`_written_after_writer`ではなくHostが直接実行したTuple」という
Validation自体の実行主体のみ。`evaluate_acceptance()`への
`tests_passed`/`static_checks_passed`は`ValidationResult`の
Propertyから取得する(値の意味自体は不変)。

**Writer/Reviewer Prompt(§5/§6)**: `prompts.py`から
「Run every test listed under Targeted tests and every check listed
under Static checks before reporting the change as done」という
Writer/Closure Writer向け自己検証指示を削除し、代わりに
「Do NOT run the Targeted tests or Static checks yourself」+
`tests`/`static_checks`Fieldへ書くべき唯一のSanctioned値
(`HOST_VALIDATION_PENDING`定数)を指示した。Reviewer/Closure
Reviewer向けには「Probe the stated acceptance boundary directly
(targeted tests, static checks...)」を削除し、代わりにHostが実行
済みの`ValidationResult`をCommand・Pass/Fail・簡潔なstdout/stderr
要約として直接Promptへ埋め込む(`_format_validation_result()`)。
Reviewerは自ら再実行する必要が無く(その権限も持たない)、FAILが
あれば少なくとも1件のBlocking Findingとして報告するよう指示する
——CAN_REVIEW_READ_ONLYと矛盾する`Bash(python/ruff/mypy *)`
Permissionを持たせずに、CAN_RUN_TESTS(意味論的十分性の判断)を
Truthfulに保つ。`build_reviewer_prompt`/`build_closure_reviewer_
prompt`は`validation_result: ValidationResult`引数を追加(Dry-Run
Preview等向けにDefault値は空の`ValidationResult()`、既存呼び出し
Site[`dev_workflow.py`のCLI Preview]は無変更のまま動く)。Writer
のFabrication(実行していないPASSを自己申告)は、Acceptance判定が
常にHost自身の`ValidationResult`のみに基づく(WriterResultの
`tests`/`static_checks`文字列Fieldは一切判定に使わない)ため、
構造的にAcceptanceへ影響し得ない。

**Structured-Output CLI機能の調査・採用(§7)**: `claude --help`で
`--json-schema <schema>`(「JSON Schema for structured output
validation」)を確認した。実Smoke Runで、`--output-format text`と
組み合わせると**stdout全体が指定したJSON Schemaに一致する単一の
JSON Objectそのものになる**(Envelope無し・前置きProse無し・
Markdown Fence無し)ことを確認し、かつRead/Bash等の実Tool Useは
最終回答の前に通常通り行われることも確認した(推測ではなく実行して
確認、`--restricted`/`--tools`/`--permission-mode dontAsk`の
組み合わせ双方で検証済み)。WriterResult/ReviewerResultの既存
Contract(`agent_results.py`、Finding.from_dictを含む)と一致する
JSON Schemaを`executor_config.example.json`の両CommandへEmbedし、
主たるOutput Contract Enforcementとした。Prompt側のLAST行JSON指示
文言はParser Contract自体のFallback/将来Executorへの備えとして
維持し、実D0103 Writer Runで実際に観測された```json Fence混入を
踏まえ明示的に強化した("DO NOT USE MARKDOWN"/"DO NOT USE ```json
FENCES"/"DO NOT WRITE ANY TEXT AFTER THE JSON OBJECT")。Parser
Contract自体(LAST行・厳密JSON Parse・Fail Closed、`agent_results.py`)
には一切変更を加えていない(No parser relaxation、§9)。

**Executor Config縮小(§1)**: `executor_config.example.json`の
Writer/Reviewer両`--allowedTools`から`Bash(python *)`/`Bash(ruff
*)`/`Bash(mypy *)`(DEV-AUTO-02.3で追加)を削除し、`Bash(git status
*)`/`Bash(git diff *)`/`Bash(git rev-parse *)`(「調査」責務)のみを
残した——Agent Shell権限をさらに広げる方向ではなく縮小する方向の
解決であることを実際のConfig差分としても固定する。`--disallowedTools`
(Git Mutation拒否)は既存のまま維持(Defense-in-Depth)。

**Repository-Local Tooling(§3)**: `.venv/Scripts/python.exe`
(`-m pytest`/`-m mypy`)・`.venv/Scripts/ruff.exe`が実際に存在する
ことを確認した上で(推測禁止)、D0103 Pilot Manifest
(`d0103_semantic_claim_evidence_integration_pilot.json`)の
`targeted_tests`/`static_checks`をRepository-Local Executableへ
更新した。**重要な実験結果**: Windows`subprocess.run(...,
shell=True)`はForward-Slash実行Path(`.venv/Scripts/python.exe`)を
`cmd.exe`がSwitch区切りと誤解釈し解決に失敗する(`'.venv' は、
内部コマンドまたは外部コマンド...として認識されていません`)ことを
実際に確認した――Executable部分はBackslash(`.venv\Scripts\
python.exe`)が必須で、引数側のTest File Path(Forward-Slash)は
問題なく動く。これも推測せず実際に両方の形を実行して確認した。
なお、修正後のCommandを診断目的で直接実行したところ(Sanctioned
Orchestrator経由ではない、単なるManual確認)、既存D0103 Partial
実装(HEAD時点で既にCommit済み)はpytest 9/9 PASS・ruff
All checks passed・mypy --strict Success no issuesを示したが、これは
Reviewerの独立確認を経ていないため、D0103のACCEPT判定には使わない
(§9、D0103は依然UNACCEPTED)。

**Regression Test(§10 A-L)**: 新設`13_tests/test_host_validation.py`
(17 Test、実Subprocess[`exit 0`/`exit 1`/`sys.executable -c ...`]を
実際に起動): targeted_tests/static_checks双方の実行・Cwd=repo_root・
最初の失敗でのShort-Circuit・空Listの無条件PASS・Forbidden Git
Mutation Commandでの両Category実行拒否・Timeout記録・Output
Truncation・to_dict/from_dict往復・Secret-Looking Field不在。
`13_tests/test_dev_workflow.py`へ11 Test追加(Writer/Closure Writer
PromptがValidation非実行指示+`HOST_VALIDATION_PENDING`を含むこと、
Reviewer/Closure Reviewer PromptがHost Validation結果を実際に含む
こと・Blocked Case表示・Default空`ValidationResult()`、Strict
Output指示文言の存在とField Contract不変、`static_checks`側H0001
混入のHuman Gate検出)。`13_tests/test_dev_workflow_orchestrator.py`
へ8 Test追加+既存2 Test更新(DEV-AUTO-02.3のA/BからBash(python/ruff/
mypy)許可Assertionを削除し「もはや許可しない」側へ反転):
Failing Host ValidationでのNon-Accept・Writer/Reviewer Config双方の
python/ruff/mypy非許可・Closure Writer Fix後の再Validation実行
(古いCache結果の使い回しでないことを実Subprocessで証明)・D0103
Pilot ManifestのRepository-Local Executable使用・Agent発明Command
不実行・`static_checks`内のH0001/Git Mutationでの実行前Stop。
Targeted Pytest合計: `test_dev_workflow.py`(62)・
`test_dev_workflow_orchestrator.py`(64)・`test_dev_workflow_
executor.py`(16)・`test_host_validation.py`(17)、計159 Test全てPass。

**Static Gates**: `ruff check`/`ruff format --check`
(`host_validation.py`・`orchestrator.py`・`prompts.py`・
`human_gate.py`・`dev_workflow.py`・変更Test File4本): Pass。
`mypy --strict`(`host_validation.py`・`orchestrator.py`・
`prompts.py`・`human_gate.py`・`dev_workflow.py`): Success, no
issues found in 5 source files。

**D0103**: `D0103_EXECUTED = NO`(本RoundでもD0103本体・Writer/
Reviewer Roleの実起動は一切行っていない、上記診断目的の直接実行を
除く)。`evidence_integration.py`・`test_evidence_integration.py`は
本Commitで一切変更していない(既にHEADにCommit済みの内容をそのまま
保持、§0参照)。`D0103_ACCEPTED = NO`(§9)。

**Persistence / Commit対象・Scope**: 変更:
`scripts/dev_workflow_lib/host_validation.py`(新設)・
`scripts/dev_workflow_lib/orchestrator.py`(Host Validation配線、
`run_targeted_validation`削除)・`scripts/dev_workflow_lib/
prompts.py`(Writer/Reviewer Prompt刷新、`validation_result`引数
追加、Strict Output指示強化)・`scripts/dev_workflow_lib/
human_gate.py`(`static_checks`もScan対象に追加)・
`scripts/executor_config.example.json`(`--json-schema`追加、
python/ruff/mypy Bash Permission削除)・`scripts/manifests/
d0103_semantic_claim_evidence_integration_pilot.json`
(Repository-Local Executable Pathへ更新)・
`13_tests/test_host_validation.py`(新設)・
`13_tests/test_dev_workflow.py`(Regression Test追加)・
`13_tests/test_dev_workflow_orchestrator.py`(Regression Test追加+
既存2 Test更新)・本`DECISIONS.md`。`agent_results.py`(Parser
Contract)・`model.py`・`gates.py`・`acceptance.py`・`executor.py`・
`run_record.py`・既存`lib/`はいずれも無変更。
`evidence_integration.py`・`test_evidence_integration.py`は本
Commitに一切含めない(既存Commit内容のまま)。`.agents/`・
`.codex/`・`AGENTS.md`・`02_company_research/7203_Toyota_Motor/`
にも一切触れていない。H0001は実行していない。

## INCIDENT-01.1 — Tracking Boundary Restoration

**Investigation結果(INCIDENT-01、Read-Only)**: 前Entryで記録した
`cf89b6e`は、過去4 Round(DEV-AUTO-02.2〜02.3)が明示的に「Untracked/
Unstagedのまま保存する」よう指示していた16個のFile(`.agents/`・
`.codex/`・`AGENTS.md`・D0103 Partial Files
`evidence_integration.py`/`test_evidence_integration.py`・Toyota
Research Artifact `research_artifacts.jsonl`)をBulk Add(16 File全て
`A`、純追加・既存Tracked File 0件変更)しただけのCommitで、Commit
Message「DEV-AUTO-02.4: move validation to host orchestrator」が示す
実際のArchitecture変更(Host Validation等)は一切含まれていなかった。
DEV-AUTO Orchestrator自身は`git add`/`commit`/`push`を一切実行しない
(`gates.py`はRead-Only Subcommandのみ、Executor Configは該当Bash
Permissionを一律拒否)ためOrchestratorがこのCommitを作成した可能性は
排除できる。`0f92e97`(本物のDEV-AUTO-02.4)はこのAnomalous Content
に論理的依存していない(変更Pathが完全に素集合)。History Rewrite
(Reset/Revert/Force Push)は実施しない(既にRemoteへPush済み、かつ
禁止方針のため)。

**Remediation(本Round、Forward-Only)**: `git rm --cached`のみを
明示Path指定で実行し、16 File全てをGit Index上からのみ削除した
(`git rm`に`--cached`無し、`git add .`/`-A`、`git reset`、
`git checkout`、`git clean`、`git revert`、History Rewriteのいずれも
未使用)。削除後に全16 Fileが On-Disk に無変更(Byte単位)で存在する
ことを確認済み(Content削除は一切発生していない)。

**機械的Ignore Hardening**: `.gitignore`へ`.agents/`・`.codex/`・
`AGENTS.md`・`Japanese_Equity_Lab/02_company_research/
7203_Toyota_Motor/`を追加した——これまでGit Add Discipline(明示Path
指定のみ)という人間/Agent側の規律のみに依存していたUntracked状態を、
機械的なGuardに置き換える。`02_company_research/`配下を一括でIgnore
すると将来の他Ticker Research・既存`README.md`まで隠れてしまうため、
`7203_Toyota_Motor/`のみに意図的に絞った(`README.md`は現在もTracked
のまま、`git check-ignore`で未Ignore確認済み)。D0103 Partial Files
(`evidence_integration.py`・`test_evidence_integration.py`)は意図的に
Ignore対象へ**追加しない**——これらはD0103正式Acceptance前の将来の
Legitimate Deliverableであり、`git status`上でUntracked(`??`)かつ
Visibleなままであることを`git ls-files --error-unmatch`(失敗=
Untracked確認)・`git check-ignore`(失敗=未Ignore確認)の両方で
Round終了時に確認した。

**Staged-Scope機械的Guard(`gates.py`)**: 既存`check_scope`は
`git status --porcelain`(Working Tree)のみを見ており、Docstringが
明記する通り「Untracked Fileを誤ってStageしないこと自体は呼び出し側
のGit Add Disciplineに委ねる」設計だった——cf89b6eはこのDiscipline
依存部分が破られた事例である。`list_staged_paths()`(`git diff
--cached --name-only`でIndex Snapshotを直接読む新規関数)を追加し、
`check_scope`がTracked Working Tree変更に加えてStaged(Index)側の
`allowed_files`逸脱・`frozen_files`抵触も検出するよう拡張した
(Working Tree Scope CheckのみにRelyしない、という本Incidentの要求に
対応)。既存3箇所の`check_scope`呼び出し(`orchestrator.py`、Dry-Run
Preview含む)はSignature不変のため呼び出し側の変更は不要だった。
Orchestrator自体が元々`git add`/`commit`/`push`を実行しないため、
「Commit/Push Acceptance直前」はこのRunning Context上「Writer実行後
のACCEPT_CANDIDATE判定前」に対応する(人間側の実Commit/Pushはこの
判定より後に行われる)。

**Test(`13_tests/test_dev_workflow.py`・
`13_tests/test_dev_workflow_orchestrator.py`、新規Regression)**:
(A)Manifestが許可するFileをStageしたCommitはPASS
(`test_scope_staged_allowed_file_change_passes`)、(B)cf89b6e相当の
Manifest外File(`AGENTS.md`)をIndexへ直接追加するとSTOP
(`test_scope_staged_unrelated_file_stops`・Orchestrator End-to-End
版`test_writer_staging_unrelated_out_of_scope_file_stops`)、
(C)UntrackedかつUnstagedのFileはScope Checkに無関係
(`test_scope_untracked_unstaged_file_does_not_stop`)、(D)D0103
相当のManifest許可PathがUntrackedのまま存在してもScope Checkを通過し
`git status`上でVisible(`??`)かつ未Ignoreのまま
(`test_d0103_style_future_deliverable_stays_untracked_and_visible`)、
(E)H0001(`human_gate.py`)は本Round無変更であり、既存
`test_h0001_reference_executes_zero_agents`・
`test_L_h0001_in_static_checks_stops_before_any_agent_invocation`が
無修正でPASSし続けることを確認した。`list_staged_paths`単体の
Unit Test(`test_list_staged_paths_reports_only_index_contents`)も
追加した。

**Validation**: Targeted Test(`gates.py`関連4 File、
`test_dev_workflow.py`・`test_dev_workflow_orchestrator.py`・
`test_dev_workflow_executor.py`・`test_host_validation.py`)
165/165 PASS。`ruff check`・`ruff format --check`は変更した3 File
(`gates.py`・`test_dev_workflow.py`・`test_dev_workflow_orchestrator.py`)
全てPASS。`mypy --strict`は本Round唯一の変更Production File
`gates.py`でPASS(no issues found)——Test File 2件への`mypy --strict`
実行は、`.venv`の実際のPython(3.14)と`pyproject.toml`の
`mypy`設定(`python_version = "3.11"`)の不一致により、numpyの
Stub(`type`文、3.12+限定Syntax)がParse Errorを起こす既存の
環境Issueで実行できなかった(本Round変更前のCommit済みFileでも
同一Errorが再現することを確認済み、本Changeによる新規Issueでは
ない)。

**変更File**: `.gitignore`・`scripts/dev_workflow_lib/gates.py`・
`13_tests/test_dev_workflow.py`・
`13_tests/test_dev_workflow_orchestrator.py`・本`DECISIONS.md`のみ。
16個の復元対象File自体はStage/Commitしていない(`evidence_integration.py`
・`test_evidence_integration.py`含む)。D0103は本Roundでも実行して
いない(`D0103_ACCEPTED`判定は変更無し)。History Rewrite・H0001は
いずれも未実施。

## D0103 — SemanticClaim → EvidenceRecord Integration

**Accepted Run**: `run-1c62448c7c51`(`starting_head =
fb55fd96a29b714da44545753abb09585f2924ee`、INCIDENT-01.1直後の
HEAD)。Outcome = `ACCEPT_CANDIDATE`。Writer(`status: SUCCESS`)→
Host Validation(Targeted Test/`ruff`/`mypy --strict`いずれもPASS、
Orchestrator自身がLLM非関与で実行)→ Reviewer(`verdict: ACCEPTED`)の
3段階が全てPASSし、`acceptance_verdict = ACCEPT`。Reviewerは7件の
Finding(D0103-R-01〜07)を記録したが全て`blocking: false`(内6件
`OPEN`・1件`CLOSED`)であり、`open_findings`(Blocking集合)は空、
`closure_round = 0`——Closure Roundは不要だった。H0001は本Runで未実行。

**実装内容**: `integrate_accepted_semantic_claim()`が唯一の
Entrypoint。ACCEPT-Only Gate(`faithfulness_outcome`のIdentity比較、
`FaithfulnessOutcome`型以外・`faithfulness_review_required`との
矛盾をRejectする——StrEnumの`!=`比較が生Stringを誤って通過する既存
落とし穴への対策含む)、Document Identity Mismatch検出、
PIT Availability Policy(D0049/D0050優先順位を再利用、
`market_public_at`へのFallback無し、D0102.1
`EXTRACTION_TIMESTAMP_IS_NOT_PIT_AVAILABILITY`を維持)、
`EvidenceType.CLAIM`/`DataLayer.DERIVED`固定・`EvidenceRelation`
未付与を確認済み。Frozen Files(`faithfulness.py`・
`semantic_claims.py`・`candidate_extraction.py`・`normalization.py`・
`lib/evidence/model.py`)は本Runで無変更(`git diff HEAD`で確認済み)。
ResearchArtifact・BUY/SELL・期待Return Logicはいずれも導入していない。
Targeted Test 19件PASS(本Round時点でのLightweight Local
Re-check、Repository Integrity確認のみ目的、D0103 Workflow自体は
再実行していない)。

**未解決(Blocking対象外)の既知Limitation**: D0103-R-01
(ACCEPT-Only GateはSelf-Declared `faithfulness_outcome`を信頼、
`promote_verified_candidate()`経由のClaimでのTest欠如)・D0103-R-02
(EvidenceSpan Locator/RelationがFree Text埋め込みで、Claim Text側
からのSpoofing耐性が無い)・D0103-R-03(Verbatim Quote未転記)・
D0103-R-04(`extraction_provenance=None`時のPolicy未Pin)・D0103-R-05
(`primary_or_secondary`固定・`source_authority_class`制限無し)・
D0103-R-06(Document Join後の本文Retrieval Time未検証)は、
Reviewerが`blocking: false`と判定した既知のLimitationとして記録
するのみとし、今回のPhase Closeでは修正しない(将来Roundでの
扱いはDECISIONS.mdへの参照で引き継ぐ)。D0102.4
Faithfulness Verificationの境界は再展開しない。

**Status**: `D0103_ACCEPTED = YES`。`evidence_integration.py`・
`test_evidence_integration.py`は本Entry記録と同時にTracked化し、
以降はD0103 FROZEN(新規機能追加・再実行はこのEntry以降の新Taskとして
扱う)。

## D0104 — Evidence Lineage

**目的**: 受理済み`EvidenceRecord`(D0103)を元のDisclosure Provenanceへ
機械的に遡る(`EvidenceRecord -> SemanticClaim -> SemanticClaimCandidate
-> TextBlock -> DisclosureDocument`)唯一の公開Entrypoint
`lib.disclosures.evidence_lineage.resolve_evidence_lineage()`を新設。
将来の`ResearchArtifact`/`NarrativeCase`層がこの戻り値を参照できる形へ
整えるInfrastructureのみであり、本Round自体はScoring・
ResearchArtifact生成・NarrativeCase生成・Bull/Base/Bear判定・
SUPPORTS/CONTRADICTS判定・Confidence計算・期待Return計算・BUY/SELLの
いずれも行わない(D0104 §9 Research Layer Boundary、Source Level
Staticな不在確認をTestに含めた)。Model/LLM呼び出しはLineage Traversal
自体に一切存在しない(`MODEL_CALL_SITES = 0`)。

**選択したLineage抽象**: 新しい`LineageNode`/`LineageEdge`等のGraph
構造は作らず、`resolve_evidence_lineage(evidence, *, semantic_claims,
candidates, normalized_documents, disclosure_documents) ->
EvidenceLineageResult`という単発Pure Functionに留めた(全Dependencyを
明示的にDI、隠れたGlobal Registry無し)。`EvidenceLineageResult`
(`status: EvidenceLineageStatus`、`lineage: EvidenceLineage | None`、
`reason`)は既存`SemanticClaimEvidenceIntegrationResult`/
`CandidateExtractionResult`/`FaithfulnessVerificationResult`と同型の
Typed Outcome Pattern(`SUCCESS`時のみ`lineage`が非None)を踏襲、
新しいError Frameworkは導入していない。Forward Query
`evidence_ids_for_document(document_id, *, evidence_records,
semantic_claims) -> tuple[str, ...]`も同様に単発Pure Function。

**Authoritative Identity(新IDは追加せず既存Schemaのみ再利用)**:
- EvidenceRecord -> SemanticClaim: `evidence.source.source_id ==
  claim.claim_id`(D0103自身がDocstringで明示する既存Join Key)+
  `evidence.evidence_id == f"EVID_CLAIM_{claim.claim_id}"`の逆方向
  整合確認(Tamper検出)。
- SemanticClaim -> SemanticClaimCandidate: `SemanticClaimCandidate`は
  D0102.3 §15によりNon-Persisted(専用ID無し)なため、
  `promote_verified_candidate()`が`SemanticClaim`を`candidate`の
  `evidence_span`/`claim_type`/`normalized_claim_text`/`direction`から
  そのままCopy構築するという既存Invariantの逆方向として、この4 Field
  の構造的Equalityで一意にCandidateを再特定する。一致したCandidateには
  既存`compute_candidate_reference()`(`lib.disclosures.faithfulness`、
  `CANDREF_`Hash)をそのまま呼び出し、新Hash Algorithmは作らない。
- Candidate.evidence_span -> TextBlock: 既存`revalidate_evidence_span()`
  (`lib.disclosures.semantic_claims`)をそのまま呼び出し、独自の
  再Parse・再Searchは一切行わない。
- TextBlock -> DisclosureDocument: `evidence_span.document_id`(=
  `NormalizedDisclosureDocument.document_id`)と`DisclosureDocument.
  internal_document_id`の一致を確認(既存同一Identity空間、D0103
  Docstringで既に確認済み)。

**Backward Traversal(Fail-Closed契約)**: 各段で0件は`MISSING_LINK`、
2件以上(重複/曖昧なID)は`AMBIGUOUS_LINK`(任意選択は一切しない)。
構造的不整合(TextBlock Content Drift等)は`IDENTITY_MISMATCH`。PIT
再計算(`_resolve_available_at()`、D0049/D0050の既存Priorityを
D0103と同一のまま再実装、`market_public_at`へは決してFallback
しない)がEvidence側と不一致なら`PIT_MISMATCH`。ACCEPT以外の
`faithfulness_outcome`、または`EvidenceType.CLAIM`以外のEvidenceは
`UNSUPPORTED_PROVENANCE`。Forged/Internally-Inconsistentな
SemanticClaim(型違反・`faithfulness_review_required`矛盾)は
D0103と同じ方針で`EvidenceLineageSchemaError`(Exception)として
拒否し、正当なDomain Outcome(Typed Result)とは区別する。

**Forward Impact Query**: `evidence_ids_for_document()`は将来の
Incremental Research Updateが「このFilingから既にどのEvidenceが
作られているか」を問い合わせる最小限のQuery。過剰Include防止のため
Backward Resolverと同じJoin Key・`EvidenceType.CLAIM`限定・
ACCEPT-only Gateを独立に適用する。

**独立Adversarial Review(`/code-review high`、D0104 §14 Reviewer
Focus 1〜8に基づく)で検出・修正したFinding**:
1. **(Blocking、修正済み)** Cross-Document取り違えGuard
   (`entity_id`/`provenance_id`照合)が、両側いずれかがNone/空の場合に
   無条件でSkipされ、取り違えたDisclosureDocumentでもSilent SUCCESS
   しうる欠陥を検出。`integrate_accepted_semantic_claim()`自身の構築式
   (`related_codes = () if entity_id is None else (entity_id,)`等)を
   逆方向に再適用し、Bidirectional厳密Equality(いずれかのみがNone/
   空であることそのものもMismatch対象)へ強化した。Regression Test
   `test_document_identity_mismatch_detected_even_when_entity_id_
   absent_on_original`・`test_document_identity_mismatch_detected_via_
   provenance_id_even_when_absent_on_original`を追加。
2. **(Blocking、修正済み)** `evidence_ids_for_document()`が
   `faithfulness_outcome=ACCEPT`チェックを一切行わず、Backward
   Resolverより緩い基準でEvidenceを含めうる不整合を検出(`claim_id`は
   `faithfulness_outcome`を含まずに決定論的に導出されるため、同じ
   `claim_id`を持つACCEPT/REVIEW_REQUIRED双方のClaimが混在しうる)。
   同じACCEPT-only Gate(`_assert_claim_not_forged()`含む)を
   Forward Query側にも独立適用。Regression Test
   `test_forward_query_excludes_evidence_whose_matched_claim_is_not_
   accepted`を追加。
3. **(Non-blocking、Docstringで明記のみ)** `_resolve_available_at()`
   がD0103側の同名Private Functionの意図的な2行Duplicateである
   (D0103自身が既存`disclosure_document_to_evidence()`から同様に
   Duplicateした前例を踏襲)——将来PIT Priority自体を変更する場合は
   両Copyを同時に更新する必要があるTrade-offとしてDocstringに明記した。
4. **(Non-blocking、Docstringで明記のみ)** `resolve_evidence_lineage()`
   はO(n)×4のLinear Scanのみ(Index構築無し)——単発解決には十分だが、
   将来大量のEvidenceRecordを同じCorpusへ繰り返し解決する場合は
   呼び出し側でのPre-Indexingを検討する旨をDocstringに明記した
   (「Keep It Simple、Graph Database/Caching層を持たない」方針のまま)。

**事故と訂正(Test File名衝突)**: 当初`13_tests/test_evidence_lineage.py`
へ`Write`したところ、Phase3D(D0040)から既存Tracked状態だった同名File
(`ProvenanceStore`/`build_evidence_packet()`のLineage Test、3件)を
上書きし、既存Regression Testを破壊する事故を起こした——独立Reviewが
この破壊を検出。原Fileの内容を`git show HEAD:...`からByte単位で復元
(`test_evidence_lineage.py`、3 Test全てPASSを再確認)し、D0104のTestは
衝突しない`13_tests/test_disclosures_evidence_lineage.py`へ移動した。
Manifestの`allowed_files`/`targeted_tests`もこの新Pathに合わせて修正
済み。今後、新規Test File作成前に同名既存Fileの有無を確認することを
徹底する。

**Test(`13_tests/test_disclosures_evidence_lineage.py`、22件、新規)**:
A(Happy Path Full Backward Lineage)・B(Supporting Quote/Span逐語
保持)・C(available_at逐語保持)・D〜G(Missing SemanticClaim/
Candidate/NormalizedDocument/DisclosureDocument、いずれもFail
Closed)・TextBlock Content DriftのIDENTITY_MISMATCH・H(Document
Identity Mismatch、Entity ID両方向+Provenance ID両方向の2 Variant
含む)・I(Claim/Candidate重複IDのAMBIGUOUS_LINK、2 Variant)・
J(PIT Mismatch)・K/L(Forward Query正常系・無関係Evidence除外・
非ACCEPT Claim除外)・M(Model依存無しのAST Source Level確認)・
N(ResearchArtifact等Research Layer Logic不在のAST Source Level
確認)・UNSUPPORTED_PROVENANCE(非CLAIM Evidence Type・REVIEW_REQUIRED
Claim)・Frozen Phase1 Module無変更確認、を網羅。既存
`13_tests/test_evidence_lineage.py`(D0040)・`test_candidate_
extraction.py`・`test_disclosures_semantic_claims.py`・
`test_evidence_integration.py`・`test_faithfulness.py`・
`test_provenance.py`は無修正で全件PASSを確認(D0102.4/D0103既存
Behavior不変)。

**Validation**: Targeted Test(D0102/D0103/D0104関連7 File)297件PASS。
Repository全体`pytest`1890件PASS(0 Failure)。`ruff check`・
`ruff format --check`・`mypy --strict`はいずれも本Round唯一の変更
Production File`evidence_lineage.py`でPASS(no issues found)。
`mypy --strict`は`test_disclosures_evidence_lineage.py`でもPASS
(numpy Stub不一致の既存環境Issueは本Fileのimport Chainでは再現しない)。

**Manifest**: `scripts/manifests/d0104_evidence_lineage_pilot.json`
(新設、`task_id=D0104-EVIDENCE-LINEAGE`、`allowed_files`は
`evidence_lineage.py`・`test_disclosures_evidence_lineage.py`のみ、
`frozen_files`はD0103と同じ6 File+`lib/disclosures/model.py`を追加、
`expected_head=CURRENT`)。`dev_workflow.py run --dry-run`で
`head_check`/`scope_check`両方`passed: true`を確認済み。

**変更File**: `lib/disclosures/evidence_lineage.py`(新設)・
`13_tests/test_disclosures_evidence_lineage.py`(新設)・
`13_tests/test_evidence_lineage.py`(事故復元のみ、HEADとByte単位で
同一)・`scripts/manifests/d0104_evidence_lineage_pilot.json`(新設)・
本`DECISIONS.md`。既存`lib/disclosures/evidence_integration.py`・
`faithfulness.py`・`semantic_claims.py`・`candidate_extraction.py`・
`normalization.py`・`model.py`・`lib/evidence/model.py`はいずれも
無変更。ResearchArtifact・NarrativeCase・BUY/SELL・期待Return Logicは
導入していない。H0001は実行していない。

**Status**: `D0104_ACCEPTED = YES`。`evidence_lineage.py`・
`test_disclosures_evidence_lineage.py`は本Entry記録と同時にTracked化
し、以降はD0104 FROZEN。

## D0104.1 — Candidate Lineage Identity

**目的**: D0104で唯一「再構成されたEdge」だった`SemanticClaim ->
SemanticClaimCandidate`について、D0105 Incremental Research Update
着手前にSAFE(誤った結論を出さない)とAUDITABLE(正しく解決できる
Caseを正しく解決する)が同値ではないことを前提に、現状の構造的Identity
が十分かどうかを判定する。

**現状Identity分析(Persisted/Derived/Reconstructed/Ephemeralの分類)**:
- `SemanticClaimCandidate`: **Ephemeral**(D0102.3 §15、専用ID無し、
  Non-Persisted)。
- `compute_candidate_reference()`: **Derived**(`evidence_span_
  identity_fields()`8 Field+`claim_type`+`normalized_claim_text`+
  `direction`の計4 Fieldから決定論的Hash導出、D0102.4A修正3、
  `extraction_version`/`schema_version`/`extraction_provenance`は
  意図的に含まない——Verification同一Call内のTamper Checkという狭い
  用途であり、Cross-Extraction-Run Global Identityとしては設計されて
  いない)。
- `SemanticClaim.claim_id`/`semantic_identity_key`: **Derived**
  (D0102.1 §F、`hash_json_safe()`)。
- `SemanticClaim <- SemanticClaimCandidate`の対応関係そのもの:
  **Reconstructed**(`promote_verified_candidate()`が`candidate`の
  **7 Field全て**[`claim_type`/`normalized_claim_text`/`direction`/
  `evidence_span`/`extraction_version`/`schema_version`/
  `extraction_provenance`]をそのままCopyするIndirect Invariantのみに
  依拠、Explicit Reference Fieldは無い)。

**Core Question回答(8問)**:
1. 2つの別個のCandidateが4 Field(D0104初版が使った`evidence_span`/
   `claim_type`/`normalized_claim_text`/`direction`)全て同一になる
   ことは正当にありうる——Yes(同一EvidenceSpanに対する別個の
   Extraction Runが、定型文Claim等で偶然同一内容を生成するCase、
   D0105が前提とする典型シナリオ)。
2. `compute_candidate_reference()`はこれを区別しない——しない(上記
   4 FieldのみのHashのため)。
3. `compute_candidate_reference()`は上記4 Fieldと完全に同一であり、
   追加のStable Provenanceは含まない(Source確認済み)。
4. Normalizer Version変更がHistorical SemanticClaimの解決先を変える
   ことはない——`EvidenceSpan.source_normalizer_version`がSpanに
   既に凍結されているため、旧SpanはIndependent(`revalidate_
   evidence_span()`が不一致を`NEEDS_REVALIDATION`→`IDENTITY_
   MISMATCH`でFail Closedする、Silent Driftは無い)。
5. 別Document/別Extraction Runからの2 Candidateが構造的に衝突する
   ことはある——同一EvidenceSpan(document_id含む)+同一内容+
   4 Fieldのみ照合、の場合に限り(D0104初版の実際のGap)。
6. `EvidenceSpan`はDocument/TextBlock Identityとしては十分Global
   Uniqueである(document_id+member_path+taxonomy_element_name+
   occurrence_index+char_start+char_end+content_hash+normalizer_
   versionの8 Fieldで位置とVersionを完全に固定する)——ただし
   Candidate(=「誰が・いつ・どのRunで」生成したか)の一意性までは
   保証しない。
7. Candidate Identityは4 Fieldのみで見ればSerialization Round-trip
   後も安定(全てFrozen Dataclass、構造的Equality、Primitive Field
   のみ)——Field値がRound-tripで保存されれば一致判定は成立する
   (Testで実証)。
8. 既存`AMBIGUOUS_LINK` Protectionは**SAFE**(誤って一方をSilent
   選択しない)だが、4 Fieldのみでは**AUDITABLE**ではない(本来一意に
   解決できるCase[同一内容・別Extraction Run]を不要にAmbiguousへ
   倒してしまう、D0104.1 §2「SAFE/AUDITABLEは同値ではない」の実例)。

**決定: A. CURRENT_IDENTITY_SUFFICIENT**(Frozen Phase1 Schema変更
不要)。但し「現状」とは、D0104初版が使っていた4 Fieldのみの照合
ではなく、`promote_verified_candidate()`が既にCopy済みの**7 Field
全て**(`extraction_version`/`schema_version`/`extraction_
provenance`を追加)を使うよう`evidence_lineage.py`自身(Frozen
Schemaではない、D0104.1の対象そのもの)の`_candidate_matches_claim()`
を強化した上での結論である——新しい識別子Field・新しいHash
Algorithm・Fuzzy Match・Positional ID・Mutable Global Registryは
いずれも導入していない(既存Promotion Boundaryが既にCopyしている
値を追加で照合に使うのみ)。この強化後、D0104 §Core Question 1の
Realistic Collision Scenario(同一EvidenceSpan・同一内容・別
Extraction Run)はAMBIGUOUS_LINKにならずSUCCESSで一意に解決する。

**残存する境界(明示的に未解消、D0102.1由来のSystem-Wide前提の継承)**:
同一`extraction_version`が2つの異なるExtraction Runへ誤って再利用
され、かつ`extraction_provenance`(Timestamp含む)まで偶然一致する
場合のみ、7 Field照合でも理論上はAMBIGUOUS_LINKにならず偶然一致する
可能性が残る。これはLineage固有の新しい弱点ではなく、`claim_id`自体が
「Extraction Run単位で一意」という型では強制されないCaller
Disciplineに既に依存している(D0102.1 §F)、System全体が既に負って
いるTrust Assumptionをそのまま継承したものである。

**Frozen Schema Exception**: 不要。Option B(`SemanticClaim.
candidate_reference`のような新Field追加)は検討したが、7 Field照合
への強化のみで実用上のCollisionシナリオを解消できるため採用しなかった
(Historical Compatibility/Legacy Resolver Labelも不要)。

**独立Reviewer(`/code-review high`)の回答(6問)**:
1. 「Forensic Audit向けに十分Explicitか」: 部分的。`EvidenceLineage.
   extraction_version`追加によりどのExtraction Runかを結果自身から
   読み取れるようになったが、`candidate_reference`単独(4 Field
   Hash)は依然複数Runで同一になりうる——Docstringで「`(candidate_
   reference, extraction_version)`のPairで判断すること」を明示する
   Finding(Low)を受け、両Field Docstringを強化した。
2. 「2つの歴史的Extraction Eventが1つのLineage Identityへ収束しう
   るか」: 上記「残存する境界」の1ケースのみ(extraction_version
   再利用+extraction_provenance完全一致という複合条件)、System全体
   が既に負っている前提の継承。
3. 「将来のNormalization変更がLineage解決を変えうるか」: No
   (`revalidate_evidence_span()`がFail Closed)。
4. 「保存済みLineage結果は再現可能か」: Yes(Pure Function、Model
   呼び出し無し、同じ入力から常に同じ結果)。
5. 「Semantic/Text類似度からの推測Edgeが残っているか」: No(全て`==`
   構造的Equality・既存Hash再利用・Dict/List Lookupのみ、Source
   Level確認済み)。
6. 「D0105 Incremental Research Update向けに準備できているか」:
   概ねYes(定型文Claim再Extraction Caseが実際にSUCCESS解決する
   ことをTestで実証)。もう1件のFinding(Low、`schema_version`/
   `extraction_provenance`単独Divergenceを分離検証するTestが無く
   `_candidate_matches_claim()`の将来的な劣化Regressionを検知
   できない)を受け、2件のIsolation Testを追加した(追加前に両方
   がFailすることを意図的に確認済み、D0104.1 §8検証プロセス)。

**Test(`test_disclosures_evidence_lineage.py`、D0104の22件+D0104.1で
7件追加の計29件)**: D0104.1追加分は
`test_repeated_extraction_run_with_identical_content_resolves_
without_false_ambiguity`(核心Regression、偽Ambiguity解消の実証)・
`test_true_duplicate_candidate_across_identical_runs_still_
ambiguous`(真のDuplicateは依然AMBIGUOUS_LINK)・
`test_same_claim_text_from_different_document_cannot_cross_link`
(A)・`test_same_claim_text_from_different_textblock_cannot_cross_
link`(B/C)・`test_candidate_identity_match_survives_serialization_
round_trip`(E)・`test_schema_version_divergence_alone_distinguishes_
candidates`・`test_extraction_provenance_divergence_alone_
distinguishes_candidates`(Reviewer Finding Closure、Isolation
Test)。F〜N・ACCEPT-only・PIT Invariant・Forward Query・D0103
無変更は既存22件が継続してCoverする(全件無修正でPASS)。

**Incremental Research Update Readiness**: `resolve_evidence_
lineage()`は依然Pure Function・O(n)×4 Linear Scan(D0104の既知
Trade-offをそのまま継承、本Roundで変更なし)。新DisclosureDocument
→Descendant Candidates→Accepted SemanticClaims→EvidenceRecordsの
経路はText類似度・偶然の構造的再構成に依存せず、7 Field Exact
Equalityのみで決定論的に解決できることを確認した——D0105はこの上に
Incremental Update Logic(本Round・D0104.1いずれも未実装)を構築
できる状態にある。

**Validation**: Targeted Test(D0102/D0103/D0104/D0104.1関連7
File)304件PASS。Repository全体`pytest`1897件PASS。`ruff check`・
`ruff format --check`・`mypy --strict`はいずれも変更Production File
(`evidence_lineage.py`)でPASS。Isolation Test 2件は追加前に
意図的にFailすることを確認済み(Regression検知力の実証)。

**変更File**: `lib/disclosures/evidence_lineage.py`・
`13_tests/test_disclosures_evidence_lineage.py`・本`DECISIONS.md`
のみ。Frozen Phase1 Schema(`evidence_integration.py`・
`faithfulness.py`・`semantic_claims.py`・`candidate_extraction.py`・
`normalization.py`・`model.py`・`lib/evidence/model.py`)はいずれも
無変更。ResearchArtifact・NarrativeCase・BUY/SELL・期待Return Logic
は導入していない。H0001は実行していない。

**Status**: `D0104_ACCEPTED = YES`(継続)、`D0104.1_DECISION =
CURRENT_IDENTITY_SUFFICIENT`、Candidate Lineage Identity Hardening
完了。D0104は本Entryと合わせて再FROZEN。

## D0105 — Incremental Research Update

**目的**: 新たに受理された(D0103/D0104で構築済みの)`EvidenceRecord`
集合を、事前のResearch Evidence Snapshotと比較し、NEW/UNCHANGED/
REMOVED_OR_MISSING/POTENTIALLY_SUPERSEDEDを機械的に分類し、既存
`ResearchArtifact`のどの参照がHuman Reviewを要するかを報告する唯一の
公開Entrypoint`lib.evidence.incremental_update.build_incremental_
research_update()`を新設。**Delta Engineのみ**であり、新しいResearch
Generator・Thesis Writer・Valuation Model・Scoring System・BUY/SELL
Model・期待Return Modelのいずれでもない——「Evidence集合に何が変わった
か」のみに答え、「新しいThesisは何であるべきか」には一切答えない
(将来のD0106 Thesis Break Monitorの責務として明確に分離した)。

**Module配置に関する発見(Repository Reality)**: 当初タスク仕様の提案
通り`Japanese_Equity_Lab/lib/research/incremental_update.py`へ配置した
ところ、既存Regression Test(`test_research_validation_pipeline.py::
test_val020_research_modules_never_import_evidence_path`、Phase5 v1
D0061由来)が「`lib/research/`配下のModuleは`lib.evidence`を一切
Importしない」というPhase5専用の既存境界を検知してFAILした——D0105は
`EvidenceRecord`/`ResearchArtifact`(いずれも`lib.evidence`配下)への
依存が本質的な要件であり、この境界とは根本的に矛盾する。独立Reviewが
(Phase5 VAL-020のGrep確認を含め)「Test回避ではなく正当なArchitecture
上の必要性」であることを検証した上で、Moduleを`ResearchArtifact`自身が
既に置かれている`Japanese_Equity_Lab/lib/evidence/incremental_
update.py`へ移設した(Phase5既存Testは無修正)。D0104でのFile名衝突
事故の教訓(「新規File作成前に既存命名・既存境界を確認する」)を、
Directory Levelの既存Architectural Invariantにも拡張適用した実例。

**Authoritative Evidence Identity**: `EvidenceRecord.evidence_id`
(D0103、`EVID_CLAIM_{claim_id}`形式)を唯一のIdentityとして使う。
同一`evidence_id`がPrior/Current両Snapshotに存在する場合、
`EvidenceRecord`全Field(Frozen Dataclassの構造的Equality)が完全
一致しなければ`IDENTITY_MISMATCH`でWhole-Call Abortする(「同じIDなら
同じ内容のはず」という前提の違反をSilent Trustしない)。

**NEW/UNCHANGED/REMOVED_OR_MISSING**: evidence_idの集合演算
(current−prior/prior∩current/prior−current)のみで決定論的に計算する
(Text類似度は一切使わない)。`REMOVED_OR_MISSING`は「Prior
Snapshotに存在し、Current Snapshotから見当たらない」という事実のみを
意味し、理由(Filing Scope変更・Source一時的欠落・意図的除外等)は
一切推測しない(Section 7の要求通り)。

**POTENTIALLY_SUPERSEDED(最も慎重な区分)**: 既存の明示的Relationship
Field`SemanticClaim.supersedes_claim_id`(D0102.1 §13)のみを根拠に
する。これ以外のBasis(同じ文言・同じ会社・反対方向・単なる後日付)は
いずれも単独では不十分であることをTestで実証した(Supersession Safety
Test A-F)。この関係が成立するPairはさらにPIT Order(`new.available_at
>= old.available_at`)を検証し、違反時はPairを作らず`pit_failures`へ
記録する(Pair単位のFail Closed)。Lineage Resolutionが失敗したNEW
Evidenceは、Supersession Candidateとして一切扱わない。タスク仕様が
列挙する他のAcceptable Basis(同一Taxonomy要素・同一Disclosure Lineage
Family)は、対応する明示的Relationship Fieldが現在のRepository Schema
に存在しないため、Heuristic Proxyを導入せずv1では実装しなかった
(Fail Conservative、D0105 §8)。

**PIT Policy**: Supersession Pair判定時の`new.available_at >= old.
available_at`検証のみ(新しいAvailability Algorithmは作らない)。
`market_public_at`へのFallbackは一切行わない(既存D0049/D0050方針を
継承)。

**Lineage Integration**: `lib.disclosures.evidence_lineage.resolve_
evidence_lineage()`(D0104)をそのまま再利用し、NEW Evidence全件の
Provenanceを検証する(Traversal Logicは複製しない)。`candidates`/
`normalized_documents`/`disclosure_documents`のいずれかが1件以上
供給された場合のみ実行し(`semantic_claims`単独供給はSupersession-Only
Modeとして扱う、Lineage Checkを要求されたとは解釈しない)、失敗した
Evidenceは`lineage_failures`へ記録してSupersession Candidateから除外
する(Silent Provenance Trust禁止)。

**Research Impact Mapping**: 既存`ResearchArtifact.included_
evidence_ids`(新しいReference機構は作らない)のみを使い、REVIEW_
REQUIREDの判定基準を「参照EvidenceがREMOVED_OR_MISSING/POTENTIALLY_
SUPERSEDEDの旧側/Lineage不整合のいずれかに該当する」場合のみに限定した
——NEW Evidenceが単独で既存ArtifactをREVIEW_REQUIREDにすることは無い
(「新しいEvidenceがある→全てReviewすべき」を明示的に回避、Section
10)。`unassigned_new_evidence_ids`はどのArtifactにも参照されていない
NEW Evidenceの単純な集合差分として提供し、その扱いは将来のResearch
Logicに委ねる。

**ResearchArtifact Boundaryの不変性**: 本Moduleは`ResearchArtifact`/
`NarrativeCase`を一切構築・Mutateしない(Source Level AST確認+
`ResearchArtifact(`/`NarrativeCase(`構築呼び出しの不在をTest化)。
Bull/Base/Bear・Conclusion・Confidence変更・新しい`EvidenceRelation`
割当・SUPPORTS/CONTRADICTS判定・Thesis方向決定・Valuation・期待
Return計算・BUY/SELL生成はいずれも行わない(D0105 §17)。

**独立Adversarial Review(`/code-review high`、D0105 §28 Reviewer
Focus 1〜12に基づく)で検出・修正したFinding**:
1. **(Blocking、修正済み)** Supersession Pair構築時の旧Evidence
   逆引き(`claim_id -> EvidenceRecord`)が、`candidate_old.source.
   source_id == old_claim.claim_id`に最初に一致した要素を無条件採用
   する実装だった——2つの異なる`EvidenceRecord`が偶然同一の`source.
   source_id`(claim_id)を持つ場合、採用される`old_evidence_id`が
   入力順序に依存してしまう(本Module自身の決定論性保証の違反、かつ
   他の全Identity Checkが従う「Fail Closed/Silent Trust禁止」方針の
   違反)ことをReviewerが実際にPoCで再現した。修正: `claim_id ->
   evidence_id`がFunctionであること(1つのClaim IDに2つ以上の異なる
   Evidence IDが対応しないこと)をPrior/Current統合Universe全体に対し
   事前に検証し、違反時は`AMBIGUOUS_REFERENCE`でWhole-Call Abortする
   Guardを追加した。Regression Test
   `test_duplicate_source_id_across_distinct_evidence_ids_fails_
   closed`(入力順序反転の両方で同一Statusになることを確認)を追加。
2. **(Non-blocking、修正済み)** `prior_evidence_records`等の個々の
   要素がContainer型(`Sequence`)検査のみで、Element型自体は未検証
   だった——不正な要素(dict等)に対して生の`AttributeError`が漏れ、
   「Caller Programming Error(Exception)と正当なDomain Outcome
   (Typed Result)を区別する」既存契約(D0103/D0104と同じ方針)が
   破れていた。修正: 全Sequence引数の各要素に対しIsinstance検証を
   追加し、`IncrementalResearchUpdateSchemaError`で明示的に拒否する
   ようにした。Regression Test`test_non_evidence_record_element_
   raises_schema_error_not_attribute_error`を追加。
3. **(Non-blocking、修正済み)** `_duplicate_ids()`が`items.count()`を
   Set Comprehension内で呼びO(n^2)になっていた——`collections.
   Counter`を使う単発O(n)実装へ変更(Semantics不変)。同時に
   Supersession Loop内の旧Evidence逆引きも、上記Guard導入後に安全に
   O(1) Dict Lookupへ置き換えた(Finding 1の修正と同時に解消)。

**Test(`13_tests/test_incremental_research_update.py`、30件、新規)**:
Forward Update Scenario(§19)・Re-Extraction Scenario/D0104.1
Case(§20、同一TextBlockの別Extraction Versionが同一evidence_idへ
Collapseしないことを確認)・Multiple Filing Scenario(§21、同じ会社・
同じ文言でも別Filing/別PIT Timestampなら別Evidenceのまま)・
Supersession Safety Test A-F(§22、明示的Keyが無い限り文言・会社・
方向・後日付単独では一切Supersessionにしないこと、PIT逆転の
Fail Closed)・Research Impact Test A-G(§23、Removed/Superseded参照
のREVIEW_REQUIRED・Unchanged参照のUNAFFECTED・無関係NEW Evidenceの
非影響・Unassigned Queue・Missing Reference/Duplicate Artifact IDの
Fail Closed)・重複ID(Evidence/Claim/Artifact/Source ID)・決定論的
順序・空Prior/空Current/両方空・Lineage Failure・No-LLM・ResearchArtifact
不変性・Element型検証、を網羅。既存D0102.4/D0103/D0104/D0104.1
Test(`test_candidate_extraction.py`・`test_disclosures_semantic_
claims.py`・`test_evidence_integration.py`・`test_faithfulness.py`・
`test_evidence_lineage.py`(D0040)・`test_disclosures_evidence_
lineage.py`・`test_provenance.py`・`test_research_artifact.py`・
`test_research_artifact_registry.py`)は無修正で全件PASSを確認した。

**Validation**: Targeted Test(D0102/D0103/D0104/D0104.1/D0105関連
10 File)363件PASS。Repository全体`pytest`1927件PASS(0 Failure、
Phase5 VAL-020含む既存Test全件無修正PASS)。`ruff check`・`ruff
format --check`・`mypy --strict`はいずれも本Round唯一の変更
Production File(`incremental_update.py`)でPASS。`mypy --strict`は
Test File自体では`import pytest`単独でも再現する既存の環境Issue
(numpy Stub/Python 3.14不一致、D0103 Close時に確認済みと同一原因)
により実行不能だったが、D0103由来の既知Issueであり本Changeによる
新規Issueではないことを確認した。

**Manifest**: `scripts/manifests/d0105_incremental_research_update_
pilot.json`(新設、`task_id=D0105-INCREMENTAL-RESEARCH-UPDATE`、
`allowed_files`は`incremental_update.py`(`lib/evidence/`配下)・
`test_incremental_research_update.py`のみ、`frozen_files`はD0103/
D0104/D0104.1関連8 File+`research_artifact.py`+
`research_artifact_registry.py`、`forbidden_actions`に`lib/research/`
配下への配置禁止を明記、`expected_head=CURRENT`)。`dev_workflow.py
run --dry-run`で`head_check`/`scope_check`両方`passed: true`を
確認済み。

**変更File**: `lib/evidence/incremental_update.py`(新設)・
`13_tests/test_incremental_research_update.py`(新設)・
`scripts/manifests/d0105_incremental_research_update_pilot.json`
(新設)・本`DECISIONS.md`。既存Frozen File(`evidence_integration.py`・
`evidence_lineage.py`・`faithfulness.py`・`semantic_claims.py`・
`candidate_extraction.py`・`normalization.py`・`model.py`・
`lib/evidence/model.py`・`lib/evidence/research_artifact.py`・
`lib/registry/research_artifact_registry.py`)はいずれも無変更。
ResearchArtifact/NarrativeCaseのMutation・Thesis Interpretation・
BUY/SELL・期待Return Logicはいずれも導入していない。H0001は実行して
いない。

**D0106との関係**: D0105が生成する`IncrementalResearchUpdateResult`
(Deterministic Delta + Research Impact Mapping)は、将来のD0106
Thesis Break Monitorへの入力として使われる想定であり、Thesis-Impact
Interpretation自体(Bull/Base/Bearへの反映判断等)はD0106の責務として
明確に分離している。D0105自身はこの境界を一切越えない。

**Status**: `D0105_ACCEPTED = YES`。`incremental_update.py`・
`test_incremental_research_update.py`は本Entry記録と同時にTracked化
し、以降はD0105 FROZEN。

## D0106 — Thesis Break Monitor

**目的**: D0105が識別した変化Evidence(NEW/POTENTIALLY_SUPERSEDED/
REMOVED_OR_MISSING)を、既存`ResearchArtifact`のBull/Base/Bear各
`NarrativeCase`に対してScenario単位で評価し、既存`EvidenceRelation`
(SUPPORTS/CONTRADICTS/ALTERNATIVE_EXPLANATION/NEUTRAL/UNKNOWN)の
いずれかへ分類する唯一の公開Entrypoint`lib.evidence.thesis_impact.
assess_thesis_impact()`を新設。「このEvidenceは既存Hypothesisに
何を意味するか」のみに答え、「新しいThesisは何であるべきか」には
一切答えない(EVIDENCE/INTERPRETATION/DECISIONの分離、D0106 §2)。

**Deterministic Gate(Semantic Interpretationより常に先行)**: 1)
evidence_idがD0105の`IncrementalResearchUpdateResult`内のいずれかの
Bucketに実在すること、2) UNCHANGEDは対象外、3) REMOVED_OR_MISSINGは
当該ScenarioのNarrativeCase.supporting_evidence_idsに実際に参照され
ていること(Materiality、既存Reference再利用のみ、§17)、4)NEW/
POTENTIALLY_SUPERSEDEDはevidence_records内に一意に存在すること、5)
EvidenceType.CLAIMであること、6)decision_at時点でPIT利用可能である
こと、7)`lib.disclosures.evidence_lineage.resolve_evidence_lineage()`
(D0104、そのまま再利用)がSUCCESSであること(ACCEPT以外もこのGateで
検知される)。いずれかが失敗すればModelは一切呼び出されない
(`verify_candidate_faithfulness()`と同じ「Model PASSがDeterministic
FAILを上書きしない」設計原則)。

**REMOVED_OR_MISSING Policy**: 対応するEvidenceRecord自体が存在しない
ため、Modelを一切呼び出さず`relation=UNKNOWN`・`requires_review=True`・
`reason="EVIDENCE_MISSING"`を決定論的に直接返す——自動的にCONTRADICTS
やFALSEを意味しない(§12)。

**EvidenceRelation Vocabulary**: 既存`lib.evidence.model.
EvidenceRelation`をそのまま再利用し、新しいSynonymは追加しない。
CONTRADICTS(直接的論理矛盾)とALTERNATIVE_EXPLANATION(競合する説明)
を明確に区別し、「販促費値引き」vs「原材料インフレ」の例をTestで
実証した(§4)。

**Scenario Isolation**: `assess_thesis_impact()`は単一(ResearchArtifact,
Scenario, Evidence)の3つ組に対する最小単位のPure Functionであり、
Bull/Base/Bear全ての評価は呼び出し側が3回個別に呼ぶ(隠れたLoop・
Global Relation強制は無い、§14)。同一Evidenceが異なるScenarioへ
異なるRelationで評価されることをTestで実証した。

**Unassigned NEW Evidence**: D0105の`unassigned_new_evidence_ids`を
本Moduleが自動的にどのScenarioへもAttachしない(Semantic Auto-
Routing無し、§18、Source Level AST確認)。

**Model-Assisted Semantic Interpretation**: `ThesisRelationModel`
Protocol(`CandidateExtractionModel`/`FaithfulnessVerifier`と同型の
Adapter Injection Pattern)経由でOptionalに注入する。入力は
`ThesisRelationModelInput`(Narrow Allowlist、7 Field: research_node_id/
scenario/hypothesis_summary/evidence_normalized_text/
evidence_claim_type/evidence_direction/evidence_supporting_quote)の
みで、市場価格・Valuation・他のEvidenceRecord・Research History全体
は渡さない。出力はDict形式を期待し、`relation`/`reason`/
`uncertainty`(既存`ConfidenceLevel`を再利用、新しい0-100 Scoreは
作らない)の3 Keyのみを許可する——未知のKey(Thesis書き換え・BUY/
SELL密輸等)・不正なEnum値はいずれもResponse全体を
`MODEL_CONTRACT_VIOLATION`としてReject する(`candidate_extraction.py`
のAllowed Key/Forbidden Field Patternと同じ設計)。Modelが`None`の
場合は`relation=UNKNOWN`・`reason="NO_MODEL_CONFIGURED"`を返し、
推測しない。

**Confidence/ResearchArtifact不変性**: `ConfidenceLevel`等の
Confidence Fieldを自動的に変更しない(§15)。`ResearchArtifact`/
`NarrativeCase`は一切構築・Mutateしない(Read-Onlyの引数としてのみ
受け取る、Source Level AST確認+Constructor呼び出しの不在をTest化、
§24)。新しいEvidenceRelation Mutation・Append-Only Assessment Store
は本Repositoryに現時点で存在しないため新設しない(将来のD0107の
責務として明確に分離)。

**Assessment Provenance / D0107 Readiness**: Model呼び出しが発生した
場合、既存`lib.evidence.model.AiDerivedProvenance`をそのまま再利用し
(新しいProvenance Schemaは作らない)、`assessed_at`(評価生成時刻)と
`evidence_available_at`(当該EvidenceのPIT available_at)・
`decision_at`(PIT判定基準時刻)を明確に分離して保持する(§19、
混同しないことをTestで実証)。`lineage_reference`(claim_id)も保持
し、将来のD0107(本Roundでは構築しない、§25)が「時刻Tにどのような
評価が存在したか」を再構成できる形を維持する。

**独立Adversarial Review(`/code-review high`、D0106 §29 Reviewer
Focus 1〜12に基づく)で検出・修正したFinding**:
1. **(Blocking、修正済み)** `candidates`/`normalized_documents`/
   `disclosure_documents`の個々の要素が未検証のまま`resolve_
   evidence_lineage()`へ渡され、不正な要素(dict等)に対して生の
   `AttributeError`が漏れることをReviewerが実際に再現した。修正:
   D0105の`_require_type`と同じ方針でElement型検証を追加し、
   `ThesisImpactSchemaError`で明示的に拒否するようにした。Regression
   Test`test_malformed_candidate_element_raises_schema_error_not_
   attribute_error`を追加。
2. **(Non-blocking、修正済み)** `ThesisRelationModelInput.evidence_
   claim_type`/`evidence_direction`がAllowlist Fieldとして宣言・
   Importされているにもかかわらず、実装上常に`None`で固定されており
   実質未使用だった(Reviewerが2回の独立Passで同一問題を指摘)。修正:
   `evidence.source.source_id == claim.claim_id`(既存Authoritative
   Join Key)で実際のSemanticClaimを再特定し、`claim_type`/
   `direction`を実際にModel Inputへ渡すようにした。Regression Test
   `test_model_input_carries_actual_claim_type_and_direction`を追加。
3. **(Non-blocking、修正済み)** 空の`NarrativeCase.summary`
   (ResearchArtifact側で構造的に禁止されていないLegitimate Domain
   State)が、`ThesisRelationModelInput.__post_init__`の空文字
   Validationに到達して`ThesisImpactSchemaError`(Exception)を
   発生させていた——「Caller Programming Errorと正当なDomain Outcome
   を区別する」既存契約の違反だった。修正: Model呼び出し直前に空
   Summaryを検知し`UNSUPPORTED_INPUT`というTyped Outcomeを返すよう
   にした。Regression Test`test_empty_narrative_case_summary_is_
   typed_unsupported_input_not_exception`を追加。
4. **(Non-blocking、Docstring修正)** Module Docstringが「Ticker・
   企業名はいずれも含めない」と絶対的に主張していたが、`research_
   node_id`(=`ResearchArtifact.artifact_id`、Task Spec自身が
   Hypothesis Identifierとして許可するField)はCaller側のID発行
   Conventionにより企業識別子を含みうる——本Module自身が新たにTicker/
   企業名Fieldを追加送信しない、という正確な主張へDocstringを修正
   した。「6 Field」という誤った個数(実際は7 Field)も修正した。

**Test(`test_thesis_impact.py`、33件、新規)**: §21 A-L(Contradicts/
Supports/Alternative Explanation/Neutral/Unknown/Removed/Lineage
Failure/PIT-Invalid/Non-ACCEPT/Scenario Isolation/Unassigned/
ResearchArtifact不変性)・Model Contract Test(不正Enum・Prose-only・
Reason欠落・Thesis書き換え試行・BUY/SELL密輸のいずれもReject)・
Deterministic Reference/Materiality/Identity Gate(Missing Reference・
UNCHANGED・NOT_MATERIAL・重複ID)・Assessment Provenance分離・
Potential Supersession・Reviewer Finding Closure 3件・No-LLM/No-
ResearchArtifact-Mutation(Source Level AST確認)、を網羅。既存
D0102.4-D0105 Test(`test_candidate_extraction.py`・`test_disclosures_
semantic_claims.py`・`test_evidence_integration.py`・
`test_faithfulness.py`・`test_evidence_lineage.py`(D0040)・
`test_disclosures_evidence_lineage.py`・`test_incremental_research_
update.py`・`test_research_artifact.py`・`test_research_artifact_
registry.py`)は無修正で全件PASSを確認した。

**Validation**: Targeted Test(D0102-D0106関連10 File)390件PASS。
Repository全体`pytest`1960件PASS(0 Failure)。`ruff check`・`ruff
format --check`・`mypy --strict`はいずれも本Round唯一の変更
Production File(`thesis_impact.py`)でPASS。`mypy --strict`はTest
File自体では`import pytest`単独でも再現する既存の環境Issue(numpy
Stub/Python 3.14不一致、D0103/D0105で確認済みと同一原因)により実行
不能だったが、本Changeによる新規Issueではないことを確認した。

**Manifest**: `scripts/manifests/d0106_thesis_break_monitor_pilot.json`
(新設、`task_id=D0106-THESIS-BREAK-MONITOR`、`allowed_files`は
`thesis_impact.py`(`lib/evidence/`配下)・`test_thesis_impact.py`
のみ、`frozen_files`はD0103/D0104/D0105関連11 File、`expected_
head=CURRENT`)。`dev_workflow.py run --dry-run`で`head_check`/
`scope_check`両方`passed: true`を確認済み。

**変更File**: `lib/evidence/thesis_impact.py`(新設)・
`13_tests/test_thesis_impact.py`(新設)・
`scripts/manifests/d0106_thesis_break_monitor_pilot.json`(新設)・
本`DECISIONS.md`。既存Frozen File(`evidence_integration.py`・
`evidence_lineage.py`・`faithfulness.py`・`semantic_claims.py`・
`candidate_extraction.py`・`normalization.py`・`model.py`・
`lib/evidence/model.py`・`lib/evidence/research_artifact.py`・
`lib/evidence/incremental_update.py`・`lib/registry/research_
artifact_registry.py`)はいずれも無変更。ResearchArtifact/
NarrativeCaseのMutation・自動Thesis Rewrite・BUY/SELL・期待Return
Logic・Confidence自動変更はいずれも導入していない。H0001は実行して
いない。

**D0107との関係**: `ThesisImpactAssessment`(Deterministic Gate +
Model-Assisted Interpretationの出力)は、将来のD0107(Lock機構、本
Roundでは構築しない)が「時刻Tにどのような評価が存在したか」を
Reconstructするための入力として設計されている。`assessed_at`/
`evidence_available_at`/`decision_at`の明確な分離、`assessment_
provenance`(AiDerivedProvenance)の保持がこれを支える。Persistence/
Append-Only Store自体はD0106では実装しない。

**Status**: `D0106_ACCEPTED = YES`。`thesis_impact.py`・
`test_thesis_impact.py`は本Entry記録と同時にTracked化し、以降は
D0106 FROZEN。

## D0107 — Immutable Prediction & Evaluation Foundation

**目的**: 測定基盤のみを新設する(予測Modelの最適化・Valuation
Engine・Backtest Engine・Portfolio構築ではない)。4つの能力——
(1) Immutable Prediction(`PredictionRecord`は書き込み後一切Mutateせず、
Revisionは`parent_prediction_id`のみで連結する新Recordとして追加、
Heuristic一致は行わない)、(2) PIT Reconstruction(`ResearchSnapshot`/
`PredictionRecord`それぞれについて、構築時点で利用可能だった
`evidence_cutoff`・EvidenceRecord集合を常に遡及的に再構成できる、
未来Evidenceは`LookAheadBiasError`で拒否)、(3) Evaluation Contract
(対象Target/Target Periodに対する「正解」の定義をVersion管理し、
Predictionからは分離して保持することでContract改訂が過去の評価を
書き換えない)、(4) Experiment Contract(複数Prediction/Modelを
比較可能にする、共有・再構成可能な条件集合)——を、分離された6つの
Core Object(`ResearchSnapshot`/`PredictionRecord`/`DecisionRecord`/
`EvaluationContract`/`EvaluationRecord`/`ExperimentSpec`)として
`lib/evaluation/`配下に新設した。

**Tamper Evidence**: 新しいHash Algorithmは作らず、既存
`lib.reproducibility.hash_json_safe()`をそのまま再利用する
`lib/evaluation/integrity.py`を新設(`to_hashable()`/
`compute_record_hash()`/`verify_record_integrity()`)。`record_hash`
はHash対象から自身を除外する。Tuple Field(`evidence_ids`/
`prediction_ids`/`evaluation_contract_ids`/`variant_ids`等)の順序
正規化(`sorted()`)は各`build_*()`関数(構築Layer)側の責務とし、
`integrity.py`自身はSequenceの並び替えを行わない(論理的に同値な
内容であれば入力順序を変えてもHashが変わらないことをTest Kで実証)。

**Decision/Prediction分離**: `DecisionRecord`(ACTION/WATCH/
NO_ACTION/INSUFFICIENT_DATA)は`PredictionRecord`とは構造的に別の
Dataclassであり、Predictionに「決定」Fieldを持たせない。
`NO_ACTION`(明示的に行動しない判断)と`INSUFFICIENT_DATA`(判断材料が
不足)は異なるDecisionStatusとして区別し、別Recordとして永続化する
(いずれもPredictionの有無に関わらず成立する概念であるため)。

**Prediction Revision**: `build_prediction_record()`は
`parent_prediction_id`が指定された場合、呼び出し側が明示的に注入する
`existing_predictions`Poolに対して、親の実在・Entity/Target/Target
Period一致・循環の不在を検証する(`_validate_parent_prediction()`)。
Heuristicな類似度推測は一切行わない。`forecast_family_key()`
(`entity_id`/`target`/`target_period`)により、相関したRevision群を
Metadataとして横断的にGroupingできる(統計的Evaluationは行わない)。

**Evaluation Metric**: D0107は「最小限で動作する決定論的Evaluation例
が1つあれば十分」という要件に基づき、`EvaluationMetric.ABSOLUTE_
ERROR`のみを実装する(`evaluate_scalar_absolute_error()`)。Target/
Target Period/Forecast Shape/Metricのいずれかが不一致の場合は例外を
投げず、Typed Outcome(`TARGET_MISMATCH`/`SHAPE_MISMATCH`/`METRIC_
UNSUPPORTED`)を返す。

**ResearchArtifact Identity**: 既存`ResearchArtifact`の`artifact_id`+
`artifact_version`+`supersedes_artifact_id`が、D0107が必要とする
Identity Primitiveを既に提供していることを確認した(新しいIdentity
Primitiveは追加していない)。

**Append-Only Store**: 既存`ResearchArtifactRegistry`/
`ExperimentRegistry`/`ProvenanceStore`と同じJSON Lines Append-Only
Pattern(Content同一か否かを問わず同一IDを無条件Reject)をそのまま
踏襲する`AppendOnlyRecordStore[T]`を1つ新設し、6種類のRecord型全てに
`to_dict`/`from_dict`/`id_of`のみを注入する形で再利用した(6回の
重複Class実装と「汎用的なDatabaseを作る」の両方を回避)。

**独立Adversarial Review(`/code-review high`)で検出・修正した
Finding**:
1. **(Blocking、修正済み)** `new_evaluation_contract_store()`が
   `evaluation_contract_id`単独をIdentityとしていたため、`EvaluationContract`
   のv1を記録した後、同じ`evaluation_contract_id`を持つv2を記録しようと
   すると`AppendOnlyViolationError`になり、Version間の共存(D0107の
   Evaluation Contractという概念そのものの存在意義)が成立しなかった
   ことをReviewerが直接再現した。修正: Identityを`(evaluation_
   contract_id, evaluation_contract_version)`の合成Key(`_evaluation_
   contract_composite_id()`)に変更。Regression Test`test_evaluation_
   contract_store_preserves_both_versions_under_same_id`を追加
   (v1/v2が共存すること、かつ同一(id, version)の再記録は依然Reject
   されることの両方を実証)。
2. **(Blocking、修正済み)** `build_prediction_record()`/`_validate_
   parent_prediction()`が、新しい`prediction_id`が呼び出し側注入の
   `existing_predictions`Pool内の既存Recordと衝突していないかを一切
   検証していなかった——`parent_prediction_id`を指定しない呼び出しでも
   同一`prediction_id`で異なるContent(異なる`scalar_forecast`/
   `record_hash`)を持つ2つのIn-Memory Instanceが構築でき、
   AppendOnlyRecordStoreへ永続化する前の段階でSilent ID Collisionが
   成立してしまうことをReviewerが直接再現した。修正: `build_
   prediction_record()`冒頭で`existing_predictions`内のID衝突を検査し、
   `EvaluationFoundationSchemaError`で拒否するようにした(forbidden_
   actions「no silent overwrite of an existing PredictionRecord」の
   In-Memory段階への拡張)。Regression Test`test_build_prediction_
   record_rejects_prediction_id_collision_in_existing_predictions_pool`・
   `test_build_prediction_record_rejects_prediction_id_collision_even_
   without_parent`を追加。

**Test(`test_evaluation_foundation.py`、32件、新規)**: §21 Mandatory
Acceptance Test A-L(Revision非破壊・PIT Reconstruction・Evaluation
Contract Version共存・未来Evidence拒否・NO_ACTION/INSUFFICIENT_DATA
分離・ExperimentSpec共有・決定論的Evaluation再現性・Tamper検知・
Forecast Family Grouping・親Revision不一致拒否(Entity/Target/Target
Period/Missing/Cycle)・順序非依存性・H0001不参照)に加え、重複ID
拒否(Prediction/既存Pool内衝突の双方)・Evaluation Category不一致
(Target/Shape Mismatch)・EvaluationContract/ExperimentSpec/
DecisionRecordへのTamper検知・No-Model-Dependency/No-Valuation-
Backtest-Portfolio-Logic(Source Level AST確認、`EvaluationContract`等
正当な識別子への誤反応を避けるためIdentifier完全一致Check)を網羅。
既存D0103-D0106 Test(`test_evidence_integration.py`・`test_evidence_
lineage.py`(D0040)・`test_disclosures_evidence_lineage.py`・
`test_incremental_research_update.py`・`test_thesis_impact.py`・
`test_research_artifact.py`・`test_research_artifact_registry.py`・
`test_faithfulness.py`)は無修正で全件PASSを確認した。

**Validation**: Targeted Test(`test_evaluation_foundation.py`)32件
PASS。D0102-D0107関連9 File合計309件PASS。Repository全体`pytest`
2029件PASS(0 Failure)。`ruff check`・`ruff format --check`・
`mypy --strict`はいずれも本Round唯一の変更Production File
(`lib/evaluation/integrity.py`・`lib/evaluation/model.py`・
`lib/evaluation/store.py`)でPASS。`mypy --strict`はTest File自体では
`import pytest`単独でも再現する既存の環境Issue(numpy Stub/Python
3.14不一致、D0103/D0105/D0106で確認済みと同一原因)により実行不能
だったが、本Changeによる新規Issueではないことを確認した。

**Manifest**: `scripts/manifests/d0107_immutable_evaluation_foundation_
pilot.json`(新設、`task_id=D0107-IMMUTABLE-EVALUATION-FOUNDATION`、
`allowed_files`は`lib/evaluation/`配下4File・`test_evaluation_
foundation.py`のみ、`frozen_files`はD0103-D0106関連12 File、
`expected_head=CURRENT`)。`dev_workflow.py run --dry-run`で
`head_check`/`scope_check`両方`passed: true`を確認済み。

**変更File**: `lib/evaluation/__init__.py`(新設、空File)・
`lib/evaluation/integrity.py`(新設)・`lib/evaluation/model.py`
(新設)・`lib/evaluation/store.py`(新設)・`13_tests/test_evaluation_
foundation.py`(新設)・`scripts/manifests/d0107_immutable_evaluation_
foundation_pilot.json`(新設)・本`DECISIONS.md`。既存Frozen File
(`evidence_integration.py`・`evidence_lineage.py`・`faithfulness.py`・
`semantic_claims.py`・`candidate_extraction.py`・`normalization.py`・
`model.py`・`lib/evidence/model.py`・`lib/evidence/research_
artifact.py`・`lib/evidence/incremental_update.py`・`lib/evidence/
thesis_impact.py`・`lib/registry/research_artifact_registry.py`)は
いずれも無変更。予測Model最適化・Valuation計算・Backtest・Portfolio
構築・発注・BUY/SELL・期待Return Logicはいずれも導入していない。
H0001は実行していない。

**Status**: `D0107_ACCEPTED = YES`。`lib/evaluation/__init__.py`・
`lib/evaluation/integrity.py`・`lib/evaluation/model.py`・
`lib/evaluation/store.py`・`test_evaluation_foundation.py`は本Entry
記録と同時にTracked化し、以降はD0107 FROZEN。

## D0108 — Market Expectations Foundation

**目的**: 市場の期待を単一の観測可能なTruthとして表現しない。「市場は
X%の成長を期待している」という単一の主張は一切構築せず、常に3つの別
概念——(1) **OBSERVED EXPECTATION PROXY**(Analyst Consensus/Company
Guidance等、外部から観測されたProxy)、(2) **MARKET-IMPLIED
ASSUMPTION**(固定Assumption群の下で現在価格と整合する値)、(3)
**RESEARCH FORECAST**(既存D0107 PredictionRecord)——を分離して保持
する`lib/expectations/`(`model.py`/`reverse_spec.py`/`comparison.py`)
を新設した。Full Forward/Reverse Valuation Engineは将来のD0110の責務
であり、本Roundでは構築しない。

**既存Abstractionの再利用(複製しない)**: `ConsensusSnapshot`は既存
`lib.consensus.model.ConsensusRecord`(Phase4E-4、PIT-safe/vintage-
aware/source-aware)から`build_consensus_snapshot()`経由で構築する薄い
Adapterであり、新しいConsensus Ingestion/Normalization機構は作らない。
Company Guidanceも既存`lib.fundamentals.model.FundamentalMetric`
(`actual_or_forecast=COMPANY_FORECAST`)をそのまま使い、
`observation_from_company_forecast_metric()`が`actual_or_forecast`を
検証してACTUAL Metricの混入を拒否する(Company Guidance != Analyst
Consensus != Actual Result)。Research ForecastはD0107
`PredictionRecord`をそのまま参照し、第二のPrediction Storageは作らない。

**Consensus Coverage/Staleness**: `ConsensusCoverageStatus`
(SINGLE_ESTIMATE/LIMITED_COVERAGE/BROAD_COVERAGE/UNKNOWN_COVERAGE)に
より、1件のAnalyst Estimateが暗黙に「広範な市場Consensus」へ格上げ
されることを防ぐ(`classify_consensus_coverage()`)。`StalenessStatus`
(FRESH/STALE/UNKNOWN)は`decision_at`/`max_age_days`が明示された場合
のみ判定し(`evaluate_staleness()`)、Policy未指定時はUNKNOWNのまま
推測しない。Consensus取得不可は新しいDataGap概念を作らず既存
`lib.evidence.research_artifact.DataGap`/`DataGapStatus`を再利用する
(`missing_expectation_data_gap()`)。

**PIT**: Snapshot/Observation自体の構築時にはPIT Gateを課さず(構築
時点では`decision_at`が未定のことがあるため)、消費側=Comparison時点
で`available_at > pit_cutoff`を`lib.errors.LookAheadBiasError`で拒否
する。Unknown PIT Field(`provider_available_at`等)からのFallbackは
一切行わない。

**No False Uniqueness(最重要、D0108 §8)**: `ReverseValuationSpec`の
`solver_mode`(SINGLE_VARIABLE/SOLUTION_SURFACE)は`solve_for_variables`
の個数から**構造的に導出**し、呼び出し側が指定できない——1変数のみ
SINGLE_VARIABLE、2変数以上は常にSOLUTION_SURFACEに固定される。
SOLUTION_SURFACEのSpecから単一のScalar解を生成することは許可しない
(`build_assumption_surface()`がSINGLE_VARIABLEのSpecを拒否し、Toy
Adapterが複数未知変数に対して常にUNDERDETERMINEDを返すことで両方向
から矛盾を防ぐ)。固定Assumption(`FixedAssumption`)はProse注記ではなく
Structured Tupleとして`record_hash`計算対象に含め、Condition付き主張
のみを構築する(D0108 §9 Conditional Language Contract)。

**MarketImpliedAssumptionResult**: D0110 Solverが満たすべきTyped
Outcome Contract(SUCCESS/UNDERDETERMINED/NO_SOLUTION/MULTIPLE_
SOLUTIONS/OUT_OF_BOUNDS/PIT_INVALID/INVALID_SPEC/UNSUPPORTED_MODEL)
のみを定義し、`fixed_assumptions_echo`によりStatusを問わず固定
Assumptionを常にProvenanceへ保存する。`solve_toy_linear_reverse_
valuation()`(`TOY_LINEAR_V1`)は、Interface自体を検証するためだけの
意図的に単純化したLinear Adapterであり、本番Valuation Engineとして
将来提示してはならないと明示した(D0108 §20)。

**ExpectationComparison**: Research Forecastと1件のProxy/Market-
Implied Assumptionとの間の単純な算術差分のみを計算する。Metric/
Target Period/Unitのいずれかが一致しない場合は無言で比較せず
`MarketExpectationsSchemaError`でFail Closedする。BUY/SELL/Expected
Return/Scenario Probability/DecisionRecord自動生成はいずれも行わない
(Source Level ASTで確認)。

**独立Adversarial Review(`/code-review high`)で検出・修正したFinding**:
1. **(Blocking、修正済み)** `compare_prediction_to_market_implied_
   result()`が`pit_cutoff`を引数で受け取るにもかかわらず一切検証せず、
   他の2つの`compare_prediction_to_*()`(Consensus/Observation)が
   `available_at > pit_cutoff`でLook-aheadを拒否するのに対し、本関数
   だけがPIT Gateを素通りしていたことをReviewerが指摘。修正:
   `result.computed_at`(そのResultが初めて知り得た時刻)を`pit_cutoff`
   と比較し、超えていれば`LookAheadBiasError`で拒否するようにした。
   Regression Test`test_compare_prediction_to_market_implied_result_
   rejects_future_result`を追加。
2. **(Blocking、修正済み)** 同関数が`prediction.target`と
   `solve_for_variable_name`の一致を一切検証していなかった
   (他の2関数は`prediction.target != consensus.metric`等でMetric
   一致をCheckしている)ため、EPS予測とRevenue Growthの解を無言で
   比較できてしまうことをReviewerが指摘。修正: `prediction.target !=
   solve_for_variable_name`を明示的にCheckし、不一致なら
   `MarketExpectationsSchemaError`で拒否するようにした。Regression
   Test`test_compare_prediction_to_market_implied_result_rejects_
   metric_mismatch`を追加。
3. **(Non-blocking、修正済み)** `ReverseValuationSpec.__post_init__`
   が`solve_for_variables`/`fixed_assumptions`の重複変数名はCheckして
   いたが、`bounded_assumptions`には同じCheckが無く、同一変数名を持つ
   矛盾する2件の`BoundedAssumption`が`solve_toy_linear_reverse_
   valuation()`の`bound_by_name`辞書構築時に後勝ちで黙って片方を無視
   されることをReviewerが指摘。修正: `bounded_assumptions`にも重複名
   Checkを追加。Regression Test`test_reverse_valuation_spec_rejects_
   duplicate_bounded_assumption_names`を追加。
4. **(Non-blocking、修正済み)** `observation_from_company_forecast_
   metric()`が`metric.unit`が`None`の場合`unit=metric.unit or ""`で
   暗黙に空文字へFallbackし、後段の汎用空文字Validationに間接的に
   引っ掛ける設計になっていた(ルートCLAUDE.mdの「取得できない値を
   推測で埋めない」原則違反、既に2行上で`metric.value is None`は明示
   的にCheckしているのと非対称)とReviewerが指摘。修正:
   `metric.unit is None`を明示的にCheckし拒否するようにした。
   Regression Test`test_observation_from_company_forecast_metric_
   rejects_missing_unit_explicitly`を追加。
5. **(Non-blocking、修正済み)** `_require_nonempty_str`/`_require_tz_
   aware`が`model.py`/`reverse_spec.py`/`comparison.py`の3Fileで同一
   内容のまま重複定義されており、将来の修正が3箇所で同期せず分岐する
   RiskがあるとReviewerが指摘。修正: `model.py`側を`require_nonempty_
   str`/`require_tz_aware`(非Private名)へ変更して`__all__`へ追加し、
   他2 Fileはこれをimportして重複定義を削除した。

**Test(`test_expectations_foundation.py`、37件、新規)**: §21 A-G
(ConsensusSnapshot Immutable/Tamper-Evident・異なるProvider分離・
Company Guidance != Analyst Consensus・Comparison時PIT拒否・Staleness
識別・DataGap明示・Single-Estimate非昇格)、§22 A-H(単一未知変数+充足
Fixed Assumption→有効Spec・複数未知変数→UNDERDETERMINED・Fixed
Assumption欠落→Reject・Provenance保存・異なるFixed Assumption→異なる
Identity・順序違い→同一Canonical Identity・未来価格→PIT Reject・
未対応Model→Typed Failure)、§23 A-G(Research vs Consensus有効Delta・
Research vs Market-Implied有効Conditional Comparison・異なるPeriod/
Unit/Metric→Reject・Stale Proxy引継ぎ・BUY/SELL/Expected Return不在)、
§24(禁止識別子のSource Level AST確認)、D0107統合/DecisionRecord不
自動生成/LLM非依存/H0001未実行/本番Valuation Engine不在、Reviewer
Finding Closure 5件を網羅。既存D0102-D0107 Test・Consensus Test
(`test_consensus_pit.py`・`test_consensus_catalog.py`)・Fundamentals
Test(`test_fundamentals_model.py`)は無修正で全件PASSを確認した。

**Validation**: Targeted Test(`test_expectations_foundation.py`)37件
PASS。D0102-D0108+Consensus+Fundamentals関連13 File合計405件PASS。
Repository全体`pytest`2066件PASS(0 Failure)。`ruff check`・`ruff
format --check`・`mypy --strict`はいずれも本Round唯一の変更Production
File(`lib/expectations/model.py`・`lib/expectations/reverse_spec.py`・
`lib/expectations/comparison.py`)でPASS。`mypy --strict`はTest File
自体では既存の環境Issue(numpy Stub/Python 3.14不一致、D0103以降で
確認済みと同一原因)により実行不能だったが、本Changeによる新規Issue
ではないことを確認した。

**Manifest**: `scripts/manifests/d0108_market_expectations_foundation_
pilot.json`(新設、`task_id=D0108-MARKET-EXPECTATIONS-FOUNDATION`、
`allowed_files`は`lib/expectations/`配下4File・`test_expectations_
foundation.py`のみ、`frozen_files`はD0103-D0107関連16 File、
`expected_head=CURRENT`)。`dev_workflow.py run --dry-run`で
`head_check`/`scope_check`両方`passed: true`を確認済み。

**変更File**: `lib/expectations/__init__.py`(新設、空File)・
`lib/expectations/model.py`(新設)・`lib/expectations/reverse_spec.py`
(新設)・`lib/expectations/comparison.py`(新設)・`13_tests/test_
expectations_foundation.py`(新設)・`scripts/manifests/d0108_market_
expectations_foundation_pilot.json`(新設)・本`DECISIONS.md`。既存
Frozen File(D0102-D0107関連16 File)・`lib/consensus/`・
`lib/fundamentals/`はいずれも無変更。Fundamental Forecast生成
(D0109)・Production Forward/Reverse Valuation Engine(D0110)・
Expected Return・BUY/SELL・Portfolio構築・Scenario Probability・
DecisionRecord自動生成はいずれも導入していない。H0001は実行していない。

**D0109/D0110 Boundary**: `lib/expectations/`はExpectation Data
Model・Consensus/Guidance Proxy・Reverse Valuation Specification・
Market-Implied Result Interface・Comparison構造のみを提供する。
Fundamental Forecasting Logic自体(D0109)・実際のForward Valuation
Engine/Reverse Valuation Solver/実データによるAssumption Surface計算
(D0110)はいずれも本Roundに含めていない。

**Status**: `D0108_ACCEPTED = YES`。`lib/expectations/__init__.py`・
`lib/expectations/model.py`・`lib/expectations/reverse_spec.py`・
`lib/expectations/comparison.py`・`test_expectations_foundation.py`は
本Entry記録と同時にTracked化し、以降はD0108 FROZEN。

## D0109 — Fundamental Forecast Engine

**目的**: 会社Fundamental(v1 Scope: REVENUE/OPERATING_INCOME/
OPERATING_MARGIN)のResearch-derived Forecastを、明示的Structured
Assumption + Research Provenanceから構築する`lib/forecasting/`
(`model.py`/`engine.py`)を新設した。Valuation・Expected Return・
BUY/SELL・Portfolio LogicはD0110+の責務であり、本Roundでは一切含め
ていない。

**4つの別概念(D0109 §2、絶対に混同しない)**: OBSERVED HISTORICAL
FUNDAMENTAL(`HistoricalFundamentalBase`、既存`lib.fundamentals`の
PIT派生Logicを複製せず、Caller側が解決済みの値をそのまま受け取る)、
MANAGEMENT GUIDANCE(`AssumptionSource.COMPANY_GUIDANCE`、既存D0108
`ExpectationObservation`への参照のみ保持)、RESEARCH FORECAST
(`FundamentalForecastResult`、本Module自身の出力)、MARKET
EXPECTATION(`AssumptionSource.MARKET_PROXY`、既存D0108
`ConsensusSnapshot`/`ExpectationObservation`への参照のみ保持)。

**v1 Scope限定(REVENUE/OPERATING_INCOME/OPERATING_MARGINのみ)**:
EPS/FCFは`SUPPORTED_FORECAST_METRICS`に含めない——Tax Rate/Share
Count/D&A/Working Capital等の追加Assumption Categoryが必要になり、
「Full Corporate Financial Modelを作らない」(D0109 §7)という制約と
矛盾するため、v1のScopeから明示的に除外した(未対応Metricを要求した
場合は`ForecastStatus.UNSUPPORTED_METRIC`でFail Closedする)。Metric
名自体は型付きEnumにせず、Repository既存規約(`FundamentalMetric.
metric_type`・`ConsensusRecord.metric_type`・`PredictionRecord.
target`と同じ自由文字列)にそのまま従う。

**Assumption Provenance(D0109 §8/§9)**: `AssumptionSource`
(HISTORICAL_TREND/COMPANY_GUIDANCE/EVIDENCE_DERIVED/RESEARCH_
JUDGMENT/MARKET_PROXY)で出自を型として強制する。`RESEARCH_JUDGMENT`
は`rationale`必須かつ`evidence_ids`を持てない(EvidenceRecordである
かのようにMasqueradeすることを防ぐ、D0109 §28D)。`EVIDENCE_DERIVED`
は`evidence_ids`最低1件を必須とする(Evidence裏付けを主張しつつ実際
のEvidence参照を持たない状態を防ぐ)。

**決定論のみ(Zero Model Call、D0109 §10/§31)**: D0108と同じ判断——
v1でModel Assistanceが不要なためModel呼び出しを一切行わない。
`ForecastAssumption.model_version`/`prompt_version`は将来Model-
Assisted Proposal用の前方互換Provenance Slotとして残すが、本Engine
自身はいずれのFieldも設定しない。

**Formula/Version(D0109 §12)**: `FORMULA_VERSION=
"FUNDAMENTAL_FORECAST_ENGINE_V1"`唯一のVersion文字列で
`REVENUE = historical_base × (1 + REVENUE_GROWTH/100)`・
`OPERATING_INCOME = REVENUE × OPERATING_MARGIN/100`を明示する。
Formula変更時は新Version文字列を発行し既存Versionを書き換えない。

**Tamper Evidence/No Hidden Plug Number(D0109 §11/§18)**: 既存
`lib.evaluation.integrity.compute_record_hash()`をそのまま再利用
(新しいHash Algorithmは作らない)。必要なHistorical Base/Assumption
が欠落している場合は値を推測で埋めず`ForecastStatus.INSUFFICIENT_
INPUT`を返す。

**D0107 Prediction統合(D0109 §17/§18)**: `build_prediction_record_
from_forecast()`が、SUCCESSの`FundamentalForecastResult`から1指標分
のBull/Base/Bear値を既存`lib.evaluation.model.BullBaseBearForecast`
(新しいForecast Shapeを追加しない)へ転記し、既存`build_prediction_
record()`をそのまま呼ぶ——D0107 Schema自体は一切変更していない。
Revision(`parent_prediction_id`)・Forecast Family
(`forecast_family_key()`)はD0107の既存Mechanicsをそのまま再利用する。

**独立Adversarial Review(`/code-review high`)で検出・修正したFinding**:
1. **(Blocking、修正済み)** `METRIC_OPERATING_INCOME`のみを
   `requested_metrics`に指定した場合(`METRIC_REVENUE`自体は要求し
   ない)、`OPERATING_INCOME = REVENUE × MARGIN`という依存関係にも
   関わらず`revenue_value`が`if METRIC_REVENUE in requested_metrics:`
   Block内でのみ計算されていたため、Historical Base/Assumptionが
   全て揃っていても常に`INSUFFICIENT_INPUT`になってしまうことを
   Reviewerが直接再現した。修正: 条件を`METRIC_REVENUE in requested_
   metrics or METRIC_OPERATING_INCOME in requested_metrics`に変更し、
   `REVENUE`を内部依存として計算した上で、`metric_values`への公開は
   `METRIC_REVENUE`が実際にrequested_metricsに含まれる場合のみに
   限定した。Regression Test`test_operating_income_alone_computes_
   revenue_as_internal_dependency`を追加。
2. **(Blocking、修正済み)** `compute_fundamental_forecast()`が
   `evidence_cutoff`/`forecast_created_at`のtz-aware検証を一切行わ
   ず、tz-naiveなDatetimeを渡すと`FundamentalForecastResult.__post_
   init__`の`require_tz_aware()`に到達する前に、Historical Baseとの
   Datetime比較で生の`TypeError`が発生することをReviewerが直接再現
   した(他の全ての不正入力PathはTyped Status/`ForecastSchemaError`
   を返すのに対し、この1 Pathのみ生のException漏れだった)。修正:
   `compute_fundamental_forecast()`冒頭で`require_tz_aware()`を両
   引数に適用し、`ForecastSchemaError`で即座にFail Closedするように
   した。Regression Test`test_naive_datetime_evidence_cutoff_raises_
   schema_error_not_type_error`を追加。
3. **(Blocking、修正済み)** `ForecastAssumption.__post_init__`が
   `value`の型を一切検証しておらず、float/int等を渡すと構築自体は
   成功するが、Engine内部の`growth.value / Decimal(100)`で生の
   `TypeError`が発生することをReviewerが直接再現した(他の全Field
   ——`name`/`unit`/`source`/`created_at`——は明示的に検証されている
   のに対し、唯一の数値Fieldである`value`だけ無検証だった)。修正:
   `isinstance(self.value, Decimal)`検証を追加。Regression Test
   `test_forecast_assumption_value_must_be_decimal`を追加。
4. **(Non-blocking、修正済み)** `_compute_scenario()`のPIT Check
   Loopが、`requested_metrics`に実際には無関係なEVIDENCE_DERIVED
   Assumption(例: `OPERATING_MARGIN`のみ要求時の未使用`REVENUE_
   GROWTH`Assumption)が参照する古い/未来のEvidenceだけを理由に、
   Forecast全体を`PIT_INVALID`にしてしまうことをReviewerが指摘した。
   修正: `requested_metrics`から実際に必要なAssumption名の集合
   (`relevant_names`)を先に決定し、PIT Checkをその集合に属する
   Assumptionのみに限定した。Regression Test`test_unused_stale_
   evidence_derived_assumption_does_not_block_unrelated_metric`を
   追加。
5. **(Non-blocking、Process Finding)** Manifestの`requested_
   actions`が「DECISIONS.mdへ記録する」ことを要求しているにも関わら
   ず、Reviewer実行時点でD0109自身のEntryが本`DECISIONS.md`に未記録
   だったことをReviewerが指摘した。修正: 本Entryを記録した(本
   Finding自体はCode変更ではなく、Task完了手順の記録漏れ)。

**Test(`test_forecasting_foundation.py`、38件、新規)**: §25 Required
Acceptance Scenario(Historical FY2026 Revenue=1000・Operating
Margin=9% → Bull Revenue=1100/OI=121・Base Revenue=1060/OI=106・
Bear Revenue=1000/OI=70)を実証、§26 Forecast A-J(決定論的計算・
Bull/Base/Bear独立計算・再現性・順序非依存Identity・Historical Base
欠落/Unit不整合/PIT違反(Historical Base/Evidence双方)/Operating
Margin-Income不整合・Company Guidance/Consensus分離)、§27 Prediction
Integration A-H(D0107互換PredictionRecord生成・Revision・旧Record
不変・Parent Link・Forecast Family・Version/Evidence Cutoff/
ResearchSnapshot保持)、§28 Judgment A-E(明示的Label・Rationale必須・
Model-Assisted Provenance・Evidence Masquerade禁止・Judgment値の
無改変)、§29 No Valuation/§30 No Probability(Source Level AST
確認)、Reviewer Finding Closure 4件(Code変更分)を網羅。既存
D0102-D0108 Test・Consensus Test・Fundamentals Test(`test_
fundamentals_model.py`)は無修正で全件PASSを確認した。

**Validation**: Targeted Test(`test_forecasting_foundation.py`)38件
PASS。D0102-D0109+Consensus+Fundamentals関連14 File合計443件PASS。
Repository全体`pytest`2100件PASS(0 Failure)。`ruff check`・`ruff
format --check`・`mypy --strict`はいずれも本Round唯一の変更
Production File(`lib/forecasting/model.py`・`lib/forecasting/
engine.py`)でPASS。`mypy --strict`はTest File自体では既存の環境
Issue(numpy Stub/Python 3.14不一致、D0103以降で確認済みと同一原因)
により実行不能だったが、本Changeによる新規Issueではないことを確認
した。

**Manifest**: `scripts/manifests/d0109_fundamental_forecast_engine_
pilot.json`(新設、`task_id=D0109-FUNDAMENTAL-FORECAST-ENGINE`、
`allowed_files`は`lib/forecasting/`配下3File・`test_forecasting_
foundation.py`のみ、`frozen_files`はD0103-D0108関連20 File、
`expected_head=CURRENT`)。`dev_workflow.py run --dry-run`で
`head_check`/`scope_check`両方`passed: true`を確認済み。

**変更File**: `lib/forecasting/__init__.py`(新設、空File)・
`lib/forecasting/model.py`(新設)・`lib/forecasting/engine.py`
(新設)・`13_tests/test_forecasting_foundation.py`(新設)・
`scripts/manifests/d0109_fundamental_forecast_engine_pilot.json`
(新設)・本`DECISIONS.md`。既存Frozen File(D0102-D0108関連20 File)・
`lib/fundamentals/`・`lib/consensus/`・`lib/expectations/`はいずれも
無変更。Valuation計算・Expected Return・BUY/SELL・Portfolio構築・
Scenario Probability・DecisionRecord自動生成・EPS/FCF計算はいずれも
導入していない。H0001は実行していない。

**D0110との関係**: `FundamentalForecastResult`はMetric/Target
Period/Unit/Currency/Scenario/Assumption/Formula Versionを明確に
型付きで公開しており、将来のD0110(実際のForward/Reverse Valuation
Engine)がProse解釈無しに直接消費できる形を維持している。WACC等の
Valuation固有Assumptionは本Module自身には導入していない。

**Status**: `D0109_ACCEPTED = YES`。`lib/forecasting/__init__.py`・
`lib/forecasting/model.py`・`lib/forecasting/engine.py`・`test_
forecasting_foundation.py`は本Entry記録と同時にTracked化し、以降は
D0109 FROZEN。

## D0110 — Forward + Reverse Valuation Engine

**目的**: 最初の本番Valuation計算Layerを新設した
(`lib/valuation/forward_reverse_model.py`・`engine.py`・
`reverse.py`)。中心的要件——**Forward ValuationとReverse Valuationが
同一のValuation Model実装を呼ぶこと**(D0110 §2)——を、`lib.valuation.
engine`の3つの純粋関数(`compute_enterprise_value()`/`compute_equity_
value()`/`compute_value_per_share()`)を唯一のFormula実装とし、
`lib.valuation.reverse`のGeneric Bisection Solverがこれをそのまま
呼ぶ構造で満たした——Forward専用/Reverse専用の別Formulaは一切存在
しない(`13_tests/test_valuation_forward_reverse.py::test_forward_
and_reverse_share_the_same_pure_functions`でSource Level確認)。

**v1 Model選定: EV/Operating Income Multiple Model**: D0109 v1がEPS
を予測しない(`lib/forecasting`参照)ため、EPS×PERモデルではなく
`EnterpriseValue = ForecastOperatingIncome × EV_OPERATING_INCOME_
MULTIPLE`・`EquityValue = EnterpriseValue - NetDebt`・`ValuePerShare
= EquityValue / ShareCount`(ShareCount提供時のみ)を選定した
(D0110 §4)。既存Peer Multiple Selection Engineは存在しないため新設
せず、`ValuationMultiple`はCaller既決定値をProvenance付きで受け取る
のみとした(D0110 §19、Scope Creep防止)。

**既存`lib/valuation/`との共存(複製しない、衝突しない)**: 既存
`lib/valuation/model.py`(D0077+、`LatestReportedFyPerRecord`等、
Historical Trailing PER Derived Fact)とはCapability・目的が異なる
別Productionであり、複製・変更しない——Fileは新しい名前
(`forward_reverse_model.py`/`engine.py`/`reverse.py`)で衝突を避けて
同じ`lib/valuation/`Namespace内に共存させた(D0110 §34)。

**Valuation Assumption Provenance**: `ValuationMultiple`は`source`
(`MultipleSource`: HISTORICAL_SELF/PEER_SET/MARKET_OBSERVED/
RESEARCH_JUDGMENT)・`reference_period`・`available_at`・
`method_version`を必須保持し、客観的Truthとして扱わない(D0110 §18)。
`BalanceSheetInputs`は`net_debt`(任意符号、Net Cash許容)・
`share_count`(Optional、設定時は`> 0`必須・PIT必須)を保持する
(D0110 §20/§21/§30)。

**PIT/Unit/Currency Policy**: Forward側はForecast自身の`evidence_
cutoff`を単一のValuation Cutoffとして使い、Multiple/Balance Sheet
いずれかの`available_at`がこれより後なら`PIT_INVALID`、Balance
SheetのCurrencyがForecastのUnitと不一致なら`INVALID_ASSUMPTION`で
Fail Closedする(D0110 §16/§17)。Reverse側は`ReverseValuationSpec.
price_available_at`を`decision_at`と比較する(既存D0108 Contractを
そのまま再利用)。

**Numerical Solver(Decimal Bisection)**: `_bisect()`が`f(lower_
bound)`/`f(upper_bound)`を実際に評価して方向を経験的に判定し(D0110
§14、本Model各変数の解析的単調性はDocstringに明記——`OPERATING_
INCOME`はMultiple>0下で単調増加・`NET_DEBT`は常に単調減少・
`EV_OPERATING_INCOME_MULTIPLE`/`SHARE_COUNT`は対応する量の符号に
依存——だがSolver自体はこれを仮定せず境界評価のみに依拠する)、
縮退(`f(lo)==f(hi)`)時は`MULTIPLE_SOLUTIONS`/`NO_SOLUTION`を、
Bounds外Targetは`NO_SOLUTION`を返す(偽の一意解を返さない、D0110
§11/§13)。

**Underdetermination/Assumption Surface**: `solve_reverse_valuation()`
は`solver_mode != SINGLE_VARIABLE`(2変数以上)を常に`UNDERDETERMINED`
とし、`compute_assumption_surface_for_valuation()`(2未知変数限定)が
1変数をGrid走査しもう1変数を各点でBisection解くことで、実際の計算
済みGridを生成する(D0110 §12、解けなかった点はPointsから除外し、
存在しない解をInterpolationで補完しない)。

**独立Adversarial Review(`/code-review high`)で検出・修正したFinding**:
1. **(Blocking、修正済み)** `solve_reverse_valuation()`が
   `decision_at`/`computed_at`のtz-aware検証を一切行わず、
   `spec.price_available_at`との比較で生の`TypeError`が発生する
   ことをReviewerが指摘(`lib/forecasting/engine.py`が既に同種の
   Finding対応済みだったのと対照的)。修正: 関数冒頭で`require_tz_
   aware()`を適用した。Regression Test`test_solve_reverse_
   valuation_rejects_naive_decision_at`を追加。
2. **(Blocking、修正済み)** `compute_assumption_surface_for_
   valuation()`が、`remaining`変数のBound欠落等の構造的誤設定時に
   全Grid点が個別にFailして「空のPoints」へ無言で埋没し、経済的に
   正当な「Grid全域で解無し」と区別不能になることをReviewerが指摘。
   修正: Model ID不一致・未来価格・remaining変数のBound欠落を
   Loop開始前に一度だけ明示的にRaiseするようにした。Regression
   Test`test_assumption_surface_rejects_missing_bound_for_
   remaining_variable`・`test_assumption_surface_rejects_future_
   price`を追加。
3. **(Blocking、修正済み)** `evaluate_forward_valuation()`が
   `operating_income_by_scenario`を素朴な`dict`代入で構築しており、
   `FundamentalForecastResult.scenarios`に重複したScenario
   (D0109側に重複禁止Checkが無い)が含まれる場合、片方を無言で
   上書きすることをReviewerが指摘。修正: 辞書構築前に重複Scenario
   Checkを追加し、`INVALID_ASSUMPTION`でFail Closedするようにした。
   Regression Test`test_duplicate_scenario_in_forecast_result_is_
   invalid_assumption`を追加。
4. **(Non-blocking、修正済み)** `BalanceSheetInputs.source_id`が
   `""`既定値のまま未検証で、`ValuationMultiple`の他の全
   Provenance Field(`source`/`reference_period`/`method_version`)
   とは非対称だったことをReviewerが指摘。修正: 既定値を削除し必須
   化、`require_nonempty_str()`を追加した。Regression Test
   `test_balance_sheet_requires_source_id`を追加。
5. **(Non-blocking、修正済み、副産物として設計改善)** `evaluate_
   forward_valuation()`の`currency="UNDETERMINED"`Sentinel文字列+
   Closureの遅延Bindingが、将来のCheck順序変更に対して脆弱である
   ことをReviewerが指摘。修正: `ValuationResult.currency`を
   `multiple_used`/`balance_sheet_used`と同じ扱い(`str | None`、
   `status=SUCCESS`時のみ必須)に変更し、Sentinel文字列自体を
   廃止した(根本原因を修正、Workaroundの上塗りではない)。
6. **(Non-blocking、Documentationで対応、意図的にCode変更しない)**
   `ValuationMultiple.reference_period`と`forecast_result.target_
   period`が一致しない場合でも`SUCCESS`になることをReviewerが指摘。
   検討の結果、これを無条件Rejectにすることは**誤り**と判断した——
   Forward/NTM Multiple(例: 現在の市場Multiple)をForward Forecast
   へ適用することは財務的に正当な一般的手法であり、Reference
   PeriodとTarget Periodの不一致は正常なケースが大半である。D0110
   §18の要件は「Provenanceを可視化すること」(既に`result.multiple_
   used.reference_period`で満たしている)であり「Periodの一致を
   強制すること」ではないため、無条件Rejectを追加するとむしろ正当な
   実務パターンを誤ってFail Closedしてしまう。本判断をここに明記
   する(Silent Oversightではなく、検討済みの意図的なScope境界)。
7. **(Non-blocking、既存Repository規約として許容、Code変更しない)**
   `_typed_failure()`とSUCCESS Pathで`ValuationResult`の Payload
   Dict+Constructor呼び出しが2回ずつ重複していることをReviewerが
   指摘。この重複Patternは`lib.evaluation.model`・`lib.forecasting.
   engine`等、D0107以降のRepository全体で一貫して使われている既存
   規約であり、D0110単体でこれを変えると他Moduleとの一貫性が崩れる
   ため、本Roundでは変更しない(Repository全体のRefactorは本Task
   のScope外)。

**Test(`test_valuation_forward_reverse.py`、45件、新規)**: D0110 §22
(Forward/Reverse Round-Trip、必須)、§27 Forward A-J(決定論的計算・
Bull/Base/Bear独立評価・順序非依存Hash・Multiple/Balance Sheet欠落・
Currency不整合・PIT違反・確率/Decision出力の不在)、§28 Reverse A-J
(Round-Trip・単一未知変数Success・複数未知変数Underdetermined・
Bounds外No Solution・未対応変数/Model・未来価格PIT・Surface Grid
生成・Fixed Assumption保存・変更影響・順序非依存)、§29数値安全性
(Lower/Upper Bound・Zero Crossing・負のDomain拒否・極端なBounds・
Tolerance記録・Max Iteration時のFake Success防止・NaN/inf不在)、
§30会計Sanity(負のMultiple拒否・0 Shares拒否・負のNet Debt=Net Cash
許容)、Reviewer Finding Closure 4件を網羅。既存D0102-D0109 Test・
Consensus/Fundamentals Test・既存`lib/valuation/`Test(Historical PER
系4File)は無修正で全件PASSを確認した。

**Validation**: Targeted Test(`test_valuation_forward_reverse.py`)
45件PASS。D0102-D0110+Consensus+Fundamentals+既存Valuation関連19
File合計595件PASS。Repository全体`pytest`は本Entry記録前の直近実行で
2144件PASS(0 Failure、Reviewer Finding修正前の計測。修正後も同一
Targeted/Regression Testが全件PASSすることを確認済み)。`ruff check`・
`ruff format --check`・`mypy --strict`はいずれも本Round唯一の変更
Production File(`lib/valuation/forward_reverse_model.py`・
`lib/valuation/engine.py`・`lib/valuation/reverse.py`)でPASS。

**Manifest**: `scripts/manifests/d0110_forward_reverse_valuation_
pilot.json`(新設、`task_id=D0110-FORWARD-REVERSE-VALUATION`、
`allowed_files`は`lib/valuation/forward_reverse_model.py`・
`engine.py`・`reverse.py`・`test_valuation_forward_reverse.py`のみ、
`frozen_files`はD0103-D0109関連20 File+既存`lib/valuation/`既存7
File、`expected_head=CURRENT`)。`dev_workflow.py run --dry-run`で
`head_check`/`scope_check`両方`passed: true`を確認済み。

**変更File**: `lib/valuation/forward_reverse_model.py`(新設)・
`lib/valuation/engine.py`(新設)・`lib/valuation/reverse.py`(新設)・
`13_tests/test_valuation_forward_reverse.py`(新設)・
`scripts/manifests/d0110_forward_reverse_valuation_pilot.json`
(新設)・本`DECISIONS.md`。既存Frozen File(D0102-D0109関連20 File)・
既存`lib/valuation/model.py`等7Fileはいずれも無変更。Expected
Return・Scenario Probability・BUY/SELL/HOLD・Portfolio構築・
Position Sizing・自動DecisionRecord生成・Full Peer Selection
Engineはいずれも導入していない。H0001は実行していない。

**Status**: `D0110_ACCEPTED = YES`。`lib/valuation/forward_reverse_
model.py`・`lib/valuation/engine.py`・`lib/valuation/reverse.py`・
`test_valuation_forward_reverse.py`は本Entry記録と同時にTracked化し、
以降はD0110 FROZEN。

## D0110.1 — Macro Event & Surprise Foundation

**目的**: **MACRO MEASUREMENT FIRST. MACRO FORECASTING LATER.**
D0107-D0110の企業Research/Valuation Layerとは独立したMacro Layerを
新設した(`lib/macro_events/`、`model.py`/`surprise.py`/`store.py`)。
CPI/FOMCの予測・解釈・投資判断は一切行わず、「何のEventがいつ予定
され、市場Consensusは事前にどうだったか、最初に何が発表されたか、
Surpriseはどう計算されるか」をPIT-correctに記録するのみ。

**既存`lib/macro/`との関係(独立Namespace、複製・変更しない)**: 既存
`lib.macro.model.MacroRecord`(Phase4D)はSeries中心のLong-form Macro
Observation(`RevisionHistory`によるVintage管理)であり、「ある時点で
見えていた最新Version」を返す設計(`macro_as_of()`)——本Round中心
要件である「史上最初のRelease(Never Overwrite)」(D0110.1 §10)とは
意味的に衝突する。本ModuleはEvent中心(1つの予定されたEvent発生に
対するConsensus/First Release/Surpriseの組)という別の形状のため、
新しいNamespace(`lib/macro_events/`)として独立させ、既存
`lib/macro/`は一切変更していない。

**4つの別概念(D0110.1 §4)**: `MacroEvent`(予定されたEvent発生、
v1 Scope: CPI/FOMCのみ、`SUPPORTED_EVENT_TYPES`で明示)→
`MacroConsensusSnapshot`(Snapshot時点ごとに別Record、新しい
Snapshotが古いSnapshotを上書きすることは一切ない)/`MacroFirstRelease`
(史上最初に公表された値、`update`/`revise`Methodが存在しない)→
`MacroSurprise`(特定のConsensus Snapshot + First Releaseの組から
計算)。

**No Aggregate Surprise(D0110.1 §13/§16、最重要)**: `compute_macro_
surprise()`は1つのEvent・1つのDimensionについて1つのSurpriseのみを
計算する——FOMCの`POLICY_RATE`/`DOT_MEDIAN`は独立した別々の
`MacroSurprise`Recordとなり、単一のOpaque Aggregate Score
(`FOMC_SURPRISE = +0.72`等)は一切生成しない(Source Level AST確認)。

**Consensus PIT Rule(D0110.1 §8、必須)**: Surprise計算に使う
`MacroConsensusSnapshot`は`consensus_snapshot_at < actual_public_at`
かつ`consensus.available_at <= actual_public_at`を必須とする——発表後
にしか利用不能だったConsensus Snapshotは一切使えない(Fail Closed、
`PIT_INVALID`)。Optionalな`decision_at`を指定すればBacktest等の
外部Cutoffも追加でFail Closedできる。

**Surprise Calculation Rule(D0110.1 §15/§17)**: CPI等の素朴な数値
Releaseは`ACTUAL_MINUS_EXPECTED_PP_V1`(Percentage Point、無変換)、
政策金利等のRate Decisionは`ACTUAL_MINUS_EXPECTED_BP_V1`(Basis
Point、1 Percentage Point = 100bpの明示的決定論的変換)のRule
Registryで表現する。暗黙のUnit変換は一切行わず、`consensus.unit`/
`first_release.unit`いずれかがRuleの期待Unitと不一致なら
`UNIT_MISMATCH`でFail Closedする。

**Tamper Evidence/Append-Only(D0110.1 §20/§34)**: 既存
`lib.evaluation.integrity.compute_record_hash()`/既存
`lib.evaluation.store.AppendOnlyRecordStore`(Generic)をそのまま
再利用する——新しいHash Algorithm・新しいPersistence機構は作らない。

**独立Adversarial Review(`/code-review high`)で検出・修正したFinding**:
1. **(Blocking、修正済み)** `new_macro_event_store()`が`event_id`
   単独をIdentityとしていたため、`MacroEvent`の改訂(延期等、
   `event_version`を上げた新Snapshot、`model.py`自身のDocstringが
   明記する設計)を記録しようとすると`AppendOnlyViolationError`に
   なり、「改訂を既存Recordの書き換えではなく新しいImmutable
   Snapshotとして表現する」という本Module自身の設計と矛盾すること
   をReviewerが直接再現した(D0107 `EvaluationContract`の
   `_evaluation_contract_composite_id()`で既に解決済みだった同種の
   問題が、本Moduleでは未反映だった)。修正: Identityを`(event_id,
   event_version)`の合成Key(`_macro_event_composite_id()`)に変更
   した。Regression Test`test_macro_event_store_allows_revised_
   event_version_to_coexist`を追加。
2. **(Non-blocking、修正済み)** `surprise.py`のRule Registryが
   `"PERCENT"`/`"PERCENTAGE_POINT"`/`"BASIS_POINT"`を生の文字列
   Literalとして再宣言しており、`model.py`が同じ目的のために既に
   `export`している`UNIT_PERCENT`/`UNIT_PERCENTAGE_POINT`/
   `UNIT_BASIS_POINT`定数を使っていなかったことをReviewerが指摘
   (将来の定数変更がRule Registryへ無言で反映されなくなるリスク)。
   修正: 生文字列を既存定数への参照に置き換えた。

**Test(`test_macro_event_surprise.py`、39件、新規)**: §27 CPI
Acceptance Scenario(T-3日/T-5分の2つのConsensus Snapshotが共存し、
それぞれ+0.3pp/+0.2ppの別Surpriseを生成)、§28 FOMC Acceptance
Scenario(POLICY_RATE=-25bp・DOT_MEDIAN=+25bpの2つの独立Surprise、
集約無し)、§29 Identity/Immutability A-F(Event識別子安定性・
Snapshot時刻区別・重複ID Reject・First Release不変・改竄検知・
順序非依存性、Reviewer Finding 1件分のEvent Revision共存Testを追加)、
§30 PIT A-F(Pre-Release許可・Post-Release Snapshot拒否・Available-
After-Release拒否・未来First Release拒否・tz-naive型的拒否・暗黙
Timezone変換無し)、§31 Surprise A-I(PP/BP計算・Unit不一致・Event ID
不一致・Dimension不一致・Consensus/First Release欠落・複数Dimension
独立性・集約Surprise不在)、§32 Historical Fidelity A-D(Previous As
Published/First Release/Consensus Snapshot/Surprise参照の不変性)を
網羅。既存D0102-D0110 Test・既存`lib/macro`Test(`test_macro_pit.py`
等3File)は無修正で全件PASSを確認した。

**Validation**: Targeted Test(`test_macro_event_surprise.py`)39件
PASS。D0107-D0110.1+既存Macro関連8 File合計234件PASS。Repository
全体`pytest`は本Entry記録前の直近実行で2187件PASS(0 Failure、
Reviewer Finding修正前の計測。修正後も同一Targeted/Regression
Testが全件PASSすることを確認済み)。`ruff check`・`ruff format
--check`・`mypy --strict`はいずれも本Round唯一の変更Production File
(`lib/macro_events/model.py`・`surprise.py`・`store.py`)でPASS。

**Manifest**: `scripts/manifests/d0110_1_macro_event_surprise_
foundation_pilot.json`(新設、`task_id=D0110_1-MACRO-EVENT-SURPRISE-
FOUNDATION`、`allowed_files`は`lib/macro_events/`配下4File・
`test_macro_event_surprise.py`のみ、`frozen_files`はD0103-D0110
関連26 File+既存`lib/macro/`5File、`expected_head=CURRENT`)。
`dev_workflow.py run --dry-run`で`head_check`/`scope_check`両方
`passed: true`を確認済み。

**変更File**: `lib/macro_events/__init__.py`(新設、空File)・
`lib/macro_events/model.py`(新設)・`lib/macro_events/surprise.py`
(新設)・`lib/macro_events/store.py`(新設)・`13_tests/test_macro_
event_surprise.py`(新設)・`scripts/manifests/d0110_1_macro_event_
surprise_foundation_pilot.json`(新設)・本`DECISIONS.md`。既存
Frozen File(D0102-D0110関連26 File)・既存`lib/macro/`5Fileはいずれも
無変更。Proprietary Macro Forecast・Cross-Asset Transmission・
Causal Inference・Company Exposure・Valuation変更・Expected Return
はいずれも導入していない。H0001は実行していない。

**D0110.2/D0110.3/D0110.4との関係**: `MacroEvent.event_id`/
`MacroSurprise.surprise_id`/`dimension`/`actual_public_at`/
`available_at`は将来のD0110.2(Event周辺のAsset Price変化測定)が
参照できる安定したKeyとして設計したが、本RoundではAsset Price
Response自体を実装していない。D0110.3(Company Exposure Mapping)が
必要とする`company_id`等は本Moduleに一切含めていない。D0110.4
(Proprietary Macro Forecast Experiment)が将来比較に使うConsensus/
First Release/Surpriseの3点セットは本Roundで十分な粒度で保存して
いるが、Forecast Error等のMetric自体は計算していない。

**Status**: `D0110_1_ACCEPTED = YES`。`lib/macro_events/__init__.py`・
`lib/macro_events/model.py`・`lib/macro_events/surprise.py`・
`lib/macro_events/store.py`・`test_macro_event_surprise.py`は本Entry
記録と同時にTracked化し、以降はD0110.1 FROZEN。


## D0110.2 — Event Window Response Foundation (2026-10-14)

**Starting HEAD**: `1688d712095bf90b03e8cc9b38244f856a32aab2`.
Development branch `claude/investment-strategy-pipeline-jyfby5`; PR #1 was
confirmed open/unmerged at implementation start. Work used a fresh checkout;
no previous user working-tree changes were reset, removed, or overwritten.

**Scope**: independent `lib/event_responses/` (model/measurement/store),
caller-supplied immutable point observations only. CPI event-window measurement
for yields/FX/commodity prices; 5m/30m/UTC elapsed 24h windows. Japan next-session
is explicitly UNSUPPORTED_WINDOW. No API fetching, causal claims, forecasting,
company exposure, valuation changes, scenario probabilities, expected return,
portfolio or execution. H0001 and Locked Test were not run.

**Selection and PIT**: explicit structural SeriesKey, schema/integrity validation,
then timestamp/availability eligibility, latest eligible strictly-pre publication
point and first eligible post target. Eligible fallback is explicit and audited.
No series substitution, implicit calendar rolling, arbitrary timestamp tie-break,
or zero fill. Duplicate identical IDs collapse; conflicting IDs/content reject.
Actual publication anchors windows; UTC arithmetic avoids DST wall-time shifts.
Output availability includes the real calculation time. Every early outcome
binds the complete candidate ID/hash audit; failure values are None.

**Units/numerics**: yields PERCENT -> delta BASIS_POINT, not bond-price return.
Prices preserve absolute-change units and separately report relative percent.
New measurements use local Decimal precision 80 / ROUND_HALF_EVEN, bounded
finite inputs, fixed operation order, 12-decimal-place result quantization and
positive zero normalization. Ambient context does not determine results.

**Identity/provenance**: economic observation key, measurement revision key,
and stored calculation ID are separate. Explicit correction lineage retains old
records; repeated calculations and multiple consensus links are not independent
events. Response/Link include exact reference hashes. Link checks real event,
release, dimension and consensus identities and cutoff, and reuses the frozen
D0110.1 surprise producer. No implicit latest-consensus/revision selection.

**Persistence**: thin adapters over existing D0107 AppendOnlyRecordStore,
verified serialization round-trips, same-ID/same-content idempotency,
same-ID/different-content rejection, existing same-economic-key correction
parent and cycle checks. Single-writer only, reflecting the underlying store.
No new database or hash algorithm.

**Independent implementation review**: two blocking findings closed
(input normalization repaired nested tampering; early failures lost candidate
audit), plus one precision compatibility finding closed. Regression tests added;
reviewer independently reran seven closure tests successfully. Final verdict
ACCEPT, blocking findings zero. Implementation review and evidence are retained
outside the checkout in the task's handoff/ and validation/ directories.

**Compatibility limitation**: frozen D0110.1 does not record Decimal context.
The link adapter explicitly supports standard precision-28/ROUND_HALF_EVEN
surprise production. Arbitrary legacy contexts are not inferred; mismatches fail
closed. D0110.1 itself remains byte-for-byte unchanged.

**Validation (final code)**:
- Dedicated synthetic acceptance/adversarial/store tests: 67 PASS.
- Related D0107-D0110.1/global-market suite, including new tests: 300 PASS.
- Broad repository suite excluding three Phase5/reversal execution-related test
  files and tests matching h0001/locked: 2184 PASS, 17 deselected, two pre-existing
  warnings. This is deliberately NOT an unrestricted full-suite claim.
- ruff check / ruff format --check: PASS on the four new production files and test.
- mypy --strict: PASS on four new production files (target Python 3.11).
- Actual runtime: repository-local Python 3.12.14. Python 3.11 runtime and remote
  CI were not exercised by this task.
- Initial sandbox broad run had 23 existing environment failures (python3/Bash
  resolution). Repository-local python3 alias, Git Bash PATH and explicit
  workspace temp were used; shell integration required unsandboxed execution.
  Environment subset: 29 PASS; final broad suite above PASS. No hook/CI source
  was changed to mask these failures. Prior remote CI state is unchanged.
- Manifest uses fixed starting SHA, seven allowed files and 282 frozen paths
  (all previously tracked Lab lib/test files). HEAD/scope checks PASS.
- Frozen baseline hash comparison: 282 paths, zero changed.

**Status**: D0110_2_LOCAL_ACCEPT = YES / IMPLEMENTED_AND_REVIEWED.
New files remain local and untracked; no commit/push/merge was performed.
Remote acceptance/FROZEN publication must not be claimed from this local result.
Do not automatically proceed to D0110.3.

### D0110.2 — Publication and CI follow-up (2026-10-14)

The preceding LOCAL_ACCEPT and local/untracked statements describe the end of
local implementation validation, before publication. Subsequently the seven-file
implementation was committed as `4f8e3b3bf636677d7f30aa1318fd9c8e19288921`, pushed
to `codex/d0110-2-event-window-response`, and published as Draft PR #2:
https://github.com/shouishirakawa273-lab/shoui-/pull/2
The base is `claude/investment-strategy-pipeline-jyfby5`, starting commit
`1688d712095bf90b03e8cc9b38244f856a32aab2`. Publication is not merge or FROZEN
acceptance. PR #1 and PR #2 remain unmerged. The original implementation manifest
is a historical starting-state record, not authorization to rerun its writer.

The receiving reviewer reported two failing CI check runs for the implementation
commit; an inspected job passed lint/format/mypy and failed pytest. Earlier Codex
reports of 2245 passed / 10 failed and all failures being caused by missing .venv
cannot be reverified from saved raw CI logs at this follow-up. Those exact counts
and the cause of every remote failure therefore remain unconfirmed.

Static inspection does establish an environment mismatch: CI installed dependencies
without creating a repository-local .venv, while the quality hook and its tests
require that toolchain. This follow-up changes only CI configuration and this
decision record: create .venv, install requirements-dev.txt there, prepend its
bin directory to subsequent-step PATH, and invoke checks through its Python.
Hook code, existing tests, and frozen production modules are unchanged.

CI regression is explicitly restricted: ignore test_research_validation_pipeline.py,
test_phase5_v1_1_real_data_script.py and test_short_term_reversal_strategy.py,
and deselect names matching h0001 or locked. This is scoped acceptance, not an
unrestricted full-suite success claim. No H0001/Locked Test execution is authorized.
The existing 282-path frozen implementation baseline remains applicable; this
CI follow-up does not change the original seven-file implementation manifest.

CI repair is a hypothesis until new verification succeeds; historical remote
failures must not be retroactively relabelled as verified. No merge, FROZEN
acceptance, or D0110.3 implementation is performed by this follow-up.

Follow-up local verification: 92 PASS (quality/protected-path hooks plus D0110.2
dedicated tests), one existing unregistered integration-marker warning, Python
3.12.14 with repository-local .venv and Git Bash. YAML/toolchain/exclusion checks
PASS; frozen baseline comparison: 282 paths, zero changed. This validates the
local subset and configuration, not Ubuntu/Python 3.11 CI or full regression.

### D0110.2 — Formal acceptance / FROZEN (2026-10-14)

**Status: D0110_2_FORMALLY_ACCEPTED = YES / FROZEN.**
The project owner explicitly approved formal acceptance and the FROZEN record
in this conversation on 2026-10-14: "D0110.2の正式受入とFROZEN記録を承認する。
マージはまだしない". This entry applies that approval; it does not authorize merge.

Reviewed implementation/CI HEAD: `9e9d98279a99de46b3bb162e2b5dbe905f547278`.
Base: `1688d712095bf90b03e8cc9b38244f856a32aab2`.
PR: https://github.com/shouishirakawa273-lab/shoui-/pull/2 (Draft, unmerged).
The acceptance-record commit is a later documentation-only commit; this reviewed
HEAD identifies the accepted file contents, not the eventual merge commit.

Acceptance evidence: independent implementation review Closure ACCEPT with zero
blocking findings; dedicated 67, related 300 and scoped local regression 2184 PASS
(17 deselected); CI-follow-up local subset 92 PASS. Existing frozen baseline:
282 paths, zero content changes. Both push and PR CI for the reviewed HEAD were
confirmed completed/success, including lint, format, mypy and scoped pytest:
https://github.com/shouishirakawa273-lab/shoui-/actions/runs/38541788289
https://github.com/shouishirakawa273-lab/shoui-/actions/runs/38541796298
Acceptance excludes H0001/Locked Test and the three explicitly ignored
Phase5/reversal files documented above. It is not unrestricted full-suite
acceptance. Historical remote failure counts and cause remain unconfirmed from
saved raw logs; successful new CI does not retroactively establish those details.

The following files are FROZEN at the reviewed HEAD (SHA-256):

| Repository-relative path | SHA-256 |
| --- | --- |
| Japanese_Equity_Lab/lib/event_responses/__init__.py | ac5901fba7908436bec51712767c4fffdccbf200bc76404c2e2341c9a5be8b62 |
| Japanese_Equity_Lab/lib/event_responses/model.py | 3b0746eb2629fdd2c952d291840aa914db1bbc3db66a5ddc0077f514ed6b0fd1 |
| Japanese_Equity_Lab/lib/event_responses/measurement.py | f0f2f39d21e162408acd9f537e7dafba325cdac577468bb4f008312a62243797 |
| Japanese_Equity_Lab/lib/event_responses/store.py | d40c5303158bdd804a0bd4596bc8bc03594625e0c10dcb65d25504888ad70437 |
| Japanese_Equity_Lab/13_tests/test_event_window_response.py | 7956aecbb0a020bad2965865b03bab1c8906fd6f9198affc65e8e0a957c8be4a |
| Japanese_Equity_Lab/scripts/manifests/d0110_2_event_window_response_pilot.json | 5702eaeeca1316886325f17a4c14903c816a6ec83d8a568a83fa9261489e8ed7 |

DECISIONS.md remains append-only; CI configuration is maintained separately as
development infrastructure, not frozen wholesale by this acceptance. Existing
D0108/D0109/D0110/D0110.1 freeze boundaries remain unchanged. The original
implementation manifest expected_head is historical and must not be used to rerun
its writer after acceptance. Future writer scopes must protect these six files.

Accepted limitations: caller-supplied point quotes; 5m/30m/UTC elapsed 24h windows;
Japan next-session unsupported; no fetching API, causal/forecast/exposure/trading
extension; single-writer Store; same-ID/same-content Adapter idempotency per v2;
legacy Surprise validation uses explicit precision28/ROUND_HALF_EVEN and fails
closed for incompatible contexts rather than inferring missing provenance.

This record performs no merge of PR #1 or #2 and does not start D0110.3.
Any eventual merge and its actual commit must be recorded separately.

## Independent Profit Impact — Pretax Disclosure Foundation (2026-10-14)

**Status: IMPLEMENTED / LOCAL_VALIDATED / DRAFT_PR_PENDING. Not FROZEN.**
The owner approved the independent Profit Impact specification and implementation
through Draft PR publication. Routine implementation fixes and validation proceed
without repeated approval; fatal incompatibility or a required frozen-boundary
violation must be reported. Existing no-merge/no-FROZEN and restricted-test limits
remain applicable to this implementation task.

Starting development HEAD: `071cff9c18632461c207a08c20e7c721a983221b`.
New branch: `codex/profit-impact-pretax-foundation`. Pending PR #3's synthetic
Company Exposure module is not imported, modified, merged or accepted here.
The new layer is independently reviewable on the development branch. No new
numbered milestone or D0110.3 FROZEN acceptance is inferred from this addition.

### Reason and output boundaries

Sumitomo Metal Mining's 2026-08-10 conference-call material, printed page 19,
reports FY2026 sensitivity against pretax income, not operating income:
https://www.smm.co.jp/ir/event/teleconference/pdf/2026/260810_telephone.pdf
The existing D0109 operating-income formula and D0110 EV/operating-income valuation
therefore cannot consume it directly. No profit-metric renaming, guessed financial
adjustments, tax-rate conversion or new valuation adapter is introduced.

Independent `lib/profit_impact/` preserves original disclosed metric, units,
source version, notes and unknowns. It distinguishes SOURCE_RECORDED,
SUCCESS_MAGNITUDE_ONLY, SUCCESS_SIGNED_DELTA and SUCCESS_CONDITIONAL_TARGET.
Only the last includes a verified same-metric pretax baseline plus a conditional
increment; a delta is never silently reported as absolute profit. Every outcome
retains D0109_OPERATING_INCOME_ADAPTER_UNAVAILABLE and a non-actual/non-causal
conditional label. Research shock origin and baseline origin remain explicit.
No ForecastAssumption, financial forecast/valuation result, return, probability,
trading decision or D0107 PredictionRecord is generated by this v1.

### Source/time/condition contracts

Caller-supplied source artifacts and verified numeric disclosures are required.
Source authority uses the existing PrimaryOrSecondary/SourceAuthorityClass enums;
primary official labels and caller verification are checked, but these labels
do not independently prove the semantic truth of a document. No fetching API,
PDF/OCR/LLM parser or source-truth verification service is implemented.

Unknown direction produces magnitude only. Unknown applicability prevents
calculation. DISCLOSED_UNIT_ONLY permits the exact one-unit shock or zero, not
arbitrary multiples/interpolation. Verified ranges require explicit absolute
levels/bounds. Multiple drivers require exact source-backed composition; a table
alone is not evidence of independence. Same consolidated driver/source under
multiple IDs, coverage overlap and repeated increments are rejected. Renaming
coverage keys or Decimal display scale cannot create a new economic increment.
Target generation requires complete coverage bound to exact baseline/context,
source/base driver levels and matching inventory/FX/other conditions.

SYSTEM_OBSERVED is the sole calculation-time mode: actual retrieval/normalization
and system-availability chronology must precede creation/cutoff. A disclosed date
is retained as a date, with explicit publication timezone for calendar checks.
Unknown exact public time remains None and is not backfilled as midnight or an
historical pipeline timestamp. Disclosure-only archival is not an as-of eligibility
claim. Pretax impacts must not be used to bypass the old bridge's PIT contract.

Money-unit scaling is an exact Decimal exponent shift; subsequent calculation
uses explicit precision80/ROUND_HALF_EVEN. Raw values and quantum-rounded display
values are separate. The existing D0107 integrity and append-only store are reused
through a single-writer adapter with full input snapshots and result replay.
Raw payload hashes are verified before constructors run. Global artifact/source/
sensitivity IDs are immutable across snapshots. Corrections use new IDs, matching
archived parents and explicit lineage; known economic scope cannot be changed
silently, while an unknown scope can be resolved by a new source record.

### Validation and acceptance limits

Synthetic calculations cover single, joint and conditional-target paths. Dedicated
82 tests PASS; related-suite results and remote CI are retained separately in
the task validation artifacts. ruff check/format and mypy --strict PASS.
Local runtime is Python 3.12.14; remote Ubuntu/Python 3.11 CI is pending publication.
The initial related run had six pre-existing macro-store tests fail because the
sandbox temporary directory denied access; workspace-local TEMP/TMP resolved
the issue without source changes. H0001 and Locked Test were not run.
This task performed specification/correctness review and blocking closure, not
an independent agent review. No unrestricted full-suite success is claimed.

The SMM fixture contains only manually checked source-table facts. Exact public
time, historical pipeline availability, economic scope, direction, base levels,
linear range and joint composition remain unverified/unknown in that fixture.
Tests archive and round-trip these facts without producing signed/absolute company
profit forecasts. Unit normalization is not real-company forecast acceptance.

Scope is four new production files, one new test, one fact-only source fixture,
one pinned-start manifest, and append-only DECISIONS.md. The manifest protects
288 existing frozen files. CI, old tests/modules and original manifests are
unchanged. Working-tree differences were clean before the new branch; none were
removed or overwritten. Draft publication does not authorize merge or FROZEN.

### Profit Impact — Read-only request preflight (2026-10-15)

Status: IMPLEMENTATION_IN_PROGRESS; no merge or FROZEN acceptance.
The owner authorized autonomous continuation through ordinary specification,
minimal implementation, independent verification and publication without another
approval prompt. Scope remains a small request-readiness diagnostic, not a profit
forecast, operating-income adapter, valuation or return integration.

Starting HEAD: fba60cbc42b76021000a24663dce34fd51b13aea (PR #4).
Specification: development/2026-10-15_PROFIT_IMPACT_PREFLIGHT_SPEC.md.
The existing immutable store decoder is reused read-only to verify raw record
hashes before constructing typed inputs. Duplicate JSON keys and nonstandard
numeric constants are rejected. No source fields, timestamps or shocks are filled.

The report separates structural archival prerequisites from partial calculation
prerequisites. Calculation readiness remains NOT_EVALUATED even when no detected
blocker exists. Original source bytes/semantic truth and prior store history are
explicitly outside this inspection. Caller authority and verification flags do
not independently prove a disclosure. No calculator or store write is invoked.

One implementation agent writes the new production/CLI/test files. A separate
design auditor reviewed the input/output contract before implementation; a
separate verification agent will inspect the pinned commit and run focused checks.
No new independent completion claim is made by this in-progress entry.
The 288 existing frozen paths, original Profit Impact source/test/manifest, H0001
and Locked Test remain outside the allowed edit/execute scope.

### Profit Impact preflight — Independent validation (2026-10-15)

Status: IMPLEMENTED / INDEPENDENTLY_VALIDATED within the partial read-only
preflight specification; not merged, not FROZEN, and not D0110.3 real-data acceptance.
Reviewed implementation: 8bfb90b45b5479ed0f81df459ec64423261e6b21.
Reviewed closure: e69304c615ae45111d78433a8d9d20068d6fcd03.
The design auditor found no blocking issue. One limited diagnostic omission for
an unknown driver with an unknown unit was fixed by the sole implementation
writer, with a dedicated regression test. The independent verifier checked this
two-file delta and re-ran both the new case and the formerly filtered ordinary
record-only test: 2 passed. Initial pinned execution: 98 passed / 1 deselected.
The filter matched "blocked" in an ordinary test name; it was not a Locked Test.
Final writer suite: 18 passed; lint/format and strict production/CLI types passed.
No claim is made that all 100 related cases were re-run together at closure HEAD.

During extra initial risk checks, a concurrent source edit was observed; that
execution is retained as evidence but excluded from fixed-commit acceptance.
Closure execution used the new pinned HEAD with no further writes. Frozen288
paths were unchanged. Raw local logs include HEAD, command and exit/status.
Summary: development/2026-10-15_PROFIT_IMPACT_PREFLIGHT_VALIDATION.md.
Payload integrity and structural archival readiness do not prove original PDF
bytes, source semantics, historical store lineage or calculation eligibility.
Optional proof/date/composition checks remain partial; calculation stays
NOT_EVALUATED. No full-product Gate, profit forecast, valuation or return claim
is accepted by this diagnostic. Publication state is recorded separately.

### SMM manual fact archive case (2026-10-15)

Status: CASE_CONSTRUCTED / INDEPENDENT_VALIDATION_PENDING. No new forecast,
real-company PIT acceptance, merge or FROZEN is authorized by this case.
Base: 4f680d28881ff55b2cab92abaebf1dae8c498654 (PR #5).
One new request JSON uses direct constructors and the pinned existing SMM fact
fixture as a caller excerpt, not original PDF bytes. Three pretax sensitivity
magnitudes retain their original units without aggregation or signed outputs.
Unknown scope/direction/applicability/base/range/composition and unknown public/
retrieval/system-availability times remain unknown. values_verified is false;
primary authority labels are caller source-classification declarations only.
Construction time is actual current UTC, not historical source availability.
record_only is true with no calculation inputs. No production code changes.
Acceptance scope and provenance: development/2026-10-15_SMM_ARCHIVE_CASE.md.
Separate design and verification roles review the fixed case commit. Existing
production/test/manifest and frozen288 paths are unchanged. Restricted tests
remain excluded. This is not real-company profit calculation or product Gate
acceptance; unknown source facts must not be inferred from a successful archive.

### SMM archive case — Independent bounded acceptance (2026-10-15)

Status: STRUCTURAL_CASE_AND_ISOLATED_ROUNDTRIP_VALIDATED, not real-company profit
or PIT acceptance. Independent reviewed HEAD:
4a21e80bb523df66b01dfd62118141143bb2b66a.
Design and verification roles independently found no blocking issue. Raw payload
decode/hash and caller excerpt/fixture equality were checked. Isolated input and
SOURCE_RECORDED result stores were re-opened in new instances with exact field/
hash equality and unchanged original case bytes. Frozen288, production, tests
and original manifests were unchanged. H0001/Locked Test were not run.
Independent verification proves saved input contents and isolated replay, not
the original PDF, semantic source truth, actual historical ingestion, production
store history, or real-company forecasting. Construction procedure/time claims
are recorded by the writer but not inferred from JSON alone. G1-G5 acceptance
states remain unchanged. No merge/FROZEN is performed.
## D0110.3 — Company Exposure Synthetic Foundation (2026-10-14)

**Status: IMPLEMENTED / LOCAL_VALIDATED / DRAFT_PR_PENDING. Not FROZEN.**
The owner approved the D0110.3 v1 specification and implementation through Draft
PR creation in this conversation. Starting HEAD is the merged development commit
`071cff9c18632461c207a08c20e7c721a983221b`; PR #2 was merged into
`claude/investment-strategy-pipeline-jyfby5` at that commit. PR #1 remains unmerged.
Work uses a new branch `codex/d0110-3-company-exposure-bridge` from the clean
workspace. No existing user working-tree differences were removed or overwritten.

### Scope and frozen-engine contract

Independent `lib/company_exposure/` provides immutable company sensitivity,
explicit period-level driver assumptions, source/evidence references, complete
baseline coverage bound to exact input hashes, source-backed composition and
typed fail-closed bridge outcomes. GOLD/COPPER/USDJPY and consolidated operating
income in JPY/JPY_MILLION/JPY_BILLION are the v1 supported contracts.
Profit-metric conversion from pretax/net/segment income is unsupported.
Estimated/judgment sensitivities and revenue effects are rejected.

The existing D0109 public entrypoint requires all Bull/Base/Bear scenarios; the
bridge changes only its requested scenario and retains the others. D0109 revenue
is held fixed, operating margin is derived from the conditional income target,
and any existing operating-income consistency input is replaced alongside margin.
An invalid original baseline is rejected, not repaired. Derived assumptions are
EVIDENCE_DERIVED only when all relevant inputs support that origin; mixed judgment
uses RESEARCH_JUDGMENT with source lineage retained separately. Unresolved company
guidance/market-proxy observation references fail closed rather than being accepted
on the strength of a string reference. No frozen D0109 type, enum or formula changes.

Bridge arithmetic uses precision80/ROUND_HALF_EVEN and frozen D0109 replay uses
explicit precision28. Replay is checked against the target at a declared JPY
money quantum; raw amounts and rounding differences are retained even when this
check fails. The existing D0109 strict income consistency check is preserved.
No implicit currency conversion, annualization, extrapolation outside the supplied
range, or automatic event-window-to-period assumption transformation is performed.
D0110.2 response references are audit-only and do not set period driver levels.

### Integrity, PIT and double counting

Evidence availability/publication/retrieval and record creation chronology are
checked against the explicit system-simulation cutoff. Unknown source timestamps,
entity/period/scope/unit/base-condition mismatches and ambiguous references fail
closed. Source authority labels alone do not prove numeric truth: real company
document extraction and economic applicability remain separate data acceptance.

Candidate ID/hash audits remain on early failure and later rejection. Composition
requires the exact exposure set and company primary evidence; differing group
names do not establish independence. Coverage overlap and reapplied economic
increments are rejected. Decimal display scale cannot create a new increment ID.
Conditional FX changes require explicit joint applicability. Unit-only derived
sensitivities retain and check the original disclosed amount/unit.

Persistence is a single-writer adapter over the existing D0107 append-only store.
Full input snapshots are retained; stored results must reproduce from the exact
snapshot. Raw serialized hashes are verified before constructors run. Same-ID
same-content retries return the existing record, conflicting content is rejected,
and corrections require a new ID and an existing matching economic parent.
Duplicate stored IDs are not silently selected. No original record is overwritten.

### Verification and limitations

Synthetic dedicated tests: 75 PASS. Final related suite (new bridge, D0109,
D0110 valuation and D0110.2): 223 PASS, 2 name-based deselections.
ruff check/format and mypy --strict PASS; local runtime Python 3.12.14.
Specification/correctness review and blocking closure were performed in this task;
this is not an independent agent review. The review added exact baseline binding,
unit-origin validation, numeric increment identity, chronology checks, partial
candidate audit retention, input/result replay checks and failure rounding audit.
Remote Python 3.11 CI remains to be confirmed after publication.

Implementation scope: four new production files, one new dedicated test, one
new manifest, and append-only DECISIONS.md. Manifest pins the starting SHA and
protects 288 prior frozen paths (the existing 282 plus D0110.2's six files).
CI, hooks, frozen modules, prior tests and original manifests are unchanged.
H0001 and Locked Test were not run. No unrestricted full-suite claim is made.

All company-labelled sensitivities are explicitly SYNTHETIC fixtures, not actual
Sumitomo Metal Mining disclosures. Real gold/copper/FX sensitivity values,
metric/period applicability and source pages have not been verified or accepted.
This foundation is not real-company production acceptance or an investment-value
demonstration. No fetching API, causal inference, statistical calibration,
stock return, probability, trading, D0111 or D0110.4 implementation is included.
Draft PR publication does not authorize merge or FROZEN acceptance.

### Synthetic exposure/OI forecast/valuation integration (2026-10-15)

Status: IMPLEMENTATION_IN_PROGRESS. Starting HEAD:
a698832337a9b0d70f0a1a8c09cd74769ec60f2d (PR #3).
The owner requested autonomous continuation. This bounded step adds one new
integration test plus specification/evidence documents and this append-only
record. Existing production, frozen paths and existing tests remain unchanged.
It does not merge the sibling pretax foundation or downstream archive branches.

The test routes the synthetic bridge's baseline/replay operating-income forecasts
into the existing forward valuation API with identical multiple/net-debt/share
inputs. Independent arithmetic checks the replay valuation and economic delta;
non-selected scenarios and original request integrity must remain unchanged.
Future availability is introduced one field at a time to verify PIT rejection.
The explicit money-quantum/rounding contract is checked rather than silently
equating target income and frozen-forecast replay income.

Specification: development/2026-10-15_EXPOSURE_VALUATION_INTEGRATION_SPEC.md.
One writer adds the test; separate design and verification roles review a pinned
commit. No independent execution result is asserted by this in-progress entry.
Success is only synthetic module integration, not actual company data, historical
PIT acceptance, causal inference, expected return, D0111 or full-product Gates.
H0001/Locked Test, existing frozen edits, merge and FROZEN remain prohibited.

### Synthetic valuation integration — Independent verification (2026-10-15)

Status: SYNTHETIC_MODULE_CONNECTION_VERIFIED, not actual-company acceptance.
Independent reviewed HEAD: b0d2dd9972a32f23c9c3200b16029c9ff674ceef.
Separate design and verification roles found no blocking issue. Independent
execution: 122 passed / 1 deselected, exit 0, matching start/end HEAD and clean
status. The excluded node is the existing source-text H0001 guard; no H0001
strategy or Locked Test was run. Frozen288, existing production and existing
tests were unchanged. The new test connects real library calls, with synthetic
inputs only: operating income100→120, multiple8, net debt50, shares10, per-share
value75→91. Independent arithmetic, unchanged other scenarios/input integrity,
rounding quantum and individual future-availability rejection were verified.
Evidence and limits: development/2026-10-15_EXPOSURE_VALUATION_INTEGRATION_RESULT.md.
No merge, FROZEN, pretax adapter, expected return, historical replay or full
product Gate is accepted by this limited integration evidence.

## D0110 whole-scope runnable candidate (2026-10-15)

The user authorized a minimal runnable D0110.1-.4 before optional refinements;
D0111, merge and FROZEN remain excluded. New macro_experiments comparison uses
D0107 records/evaluator without changing frozen modules. The standalone synthetic
demo calls the .1 surprise, .2 observed link, .3 independent period assumption
bridge/forecast/valuation and .4 preregistered comparison APIs.

Initial independent review on 28be858e580552072a08b2a6e9508f3fc8e3852c:
306 allowed tests passed, immutable store/CLI/frozen288 checks passed. One blocking
Decimal context reproducibility finding was corrected; closure on
3cfd8e3068b7224e0fd376127c4a258df17e2b0c passed 47 dedicated tests and an independent
hostile-context probe. Design closure found no remaining blocker. Counts are
separate runs, not a final full-suite total. No H0001 strategy or Locked Test ran.

This is a synthetic technical candidate, not real-company PIT acceptance or
empirical macro forecast certification. Insufficient history stays explicit;
minimum sample count is a preregistered user policy, never statistical promotion.
Evidence/provenance limitations, execution command and remaining conditions:
development/2026-10-15_D0110_DELIVERY_RESULT.md and D0110_COMPLETE_DELIVERY.md.
Existing frozen production/tests/manifests were not changed. No merge/FROZEN.

## D0110.4 registered-plan persistence and CLI (2026-10-16)

Adds new MacroPlanStore and explicit JSON register/show operations using D0107
append-only persistence. Nested/outer integrity and canonical registration are
checked; duplicate IDs/keys and incompatible schemas fail closed. CLI uses current
UTC for registration; show never creates a missing store. Historical store reload
is not historical provenance certification. Existing comparison and frozen files
are unchanged. Single-writer local operation only.

Independent initial f56230b7fb0d92ce123ba43e24c31f9a084a6c33: 90 allowed tests passed.
One lossless horizon_rule compatibility finding was fixed; closure on
60be7381d35d37718566aed3a6f9d21584364f6e passed four focused cases and design closure.
These are separate test runs. Evidence, commands and limits are published in
development/2026-10-16_MACRO_PLAN_PERSISTENCE_RESULT.md and its evidence directory.
No real forecast/consensus values, experimental efficacy or source authenticity
are certified by this persistence addition. No H0001/Locked Test, merge or FROZEN.

## 2026-10-16 — D0110.4 explicit comparison CLI technical acceptance

Adds a strict external JSON boundary and a read-only saved-plan comparison CLI.
Five existing codecs and compare_macro_forecasts are reused without modifying
the comparison calculation, PIT policy, existing tests or frozen files.
CLI evaluates at actual current UTC and preserves missing-data reasons and all
result fields, hashes, calculation version and non-certification labels.

Independent design and verification targeted 11f72499906ae33128e66cfa55beacbf824321a8.
136 explicitly allowed tests passed; an independent CLI/hash/read-only probe passed.
Frozen288 Git blobs and working Git diff are unchanged. An earlier pre-test raw
CRLF/LF assertion stop is separately recorded; pytest had not run at that point.
Evidence and limits: development/2026-10-16_MACRO_COMPARISON_CLI_RESULT.md.
This is an operational interface completion, not empirical acceptance or source
certification. No model or real forecast is invented. No H0001/Locked Test,
merge or FROZEN. Existing draft stack remains unmerged.

## 2026-10-16 — Forward validation protocol and parallel D0111 planning

Following the user's approval, separate forward history collection from D0111
dependency analysis and synthetic calculation design. Documents:
development/2026-10-16_FORWARD_VALIDATION_PROTOCOL.md and
development/2026-10-16_D0111_PARALLEL_SPEC_DRAFT.md.

Existing macro comparison timing, pairing and descriptive-only rules are retained.
An actual model definition, accessible consensus source and complete plan remain
missing: no real experiment or forecast-history collection has been started.
MAE uses valid pairs; expected roster and missing reasons are retained separately.

D0111's recovered high-level intent is distinguished from the new formula and
input-policy proposal. Original numbered requirements/full conversation remain
unrecovered. Read-only document review found period/mapping and same-condition
details to clarify; the proposal now records explicit time ordering, dividend
interval, valuation-to-exit assumption, shared inputs, unaffected-scenario
rejection and caller-attested share basis limits. No D0111 code was implemented.
This is planning documentation, not FROZEN, empirical acceptance or a merge.
No source changes, real-data fabrication, H0001/Locked Test or new tests.

## 2026-10-16 — Single-series BLS capture and scheduled operation

Implements a new capture-only namespace/CLI using existing MacroRecord and
append-only persistence; frozen288 and existing production/tests are unchanged.
Raw entity bytes, actual UTC, provenance, checksums, strict interpretation and
immutable per-run bundles are retained. No event first-release, forecast or
experiment records are manufactured from current series observations.

Independent initial69c3fce:85 tests; HTTP completeness closure17adb24:7 tests;
real-input acceptance f075802:6 tests, in separate runs. HTTP read failure and
declared-length mismatch now fail closed with retained partial evidence.
Live application also identified the official 2025-10 unavailable marker; version2
preserves it as value=None/MISSING_OR_UNSPECIFIED, without imputation.

Fixed runtime f075802dcafd35451b84f301ec00907c74536738 completed one live acceptance
and two real scheduled fetches, with independent reread/byte-integrity checks.
Monthly33 = present32 + explicitly missing1; annual2 excluded. A separately
isolated synthetic503 demonstrated failure visibility and is not a BLS outage.
Windows daily00:15 Japan time requires machine running and user logged in.
Detailed limits/evidence: development/2026-10-16_BLS_CAPTURE_RESULT.md.
Capture-only operation is accepted as a minimal engineering slice; empirical
forecast validity/product completion remain unaccepted. No merge/FROZEN or
H0001/Locked Test. D0111 can proceed without waiting months for data maturity.

## 2026-10-16 — D0111 conditional scenario-return engineering slice

Code ff7910f51d2307f616d76568b4690ba41833cace implements the explicit
2026-10-16 contract, without claiming recovery of unavailable old requirements.
Shared explicit price/cash/exit/basis terms support pretax nonannualized scenario
comparisons and replay deltas; no probabilities, recommendations or causal claim.
Independent fixed-SHA validation:100 passed/1 deselected/exit0, separate design
audit with no blockers, frozen288 unchanged. Evidence and limitations are in
development/2026-10-16_D0111_RESULT.md and development/evidence/d0111/.
Accepted as a synthetic engineering delivery candidate only; real-company and
empirical forecast acceptance remain open. Draft publication does not imply
merge or FROZEN. BLS runtime/task unchanged; prohibited tests not executed.

D0111 publication follow-up: Draft PR #14. Initial CI exposed eight mypy errors
in the new calculation module; corrected at58470d850bf06c2a8160e5955931ff5efef03b2b.
Independent closure confirmed193-source mypy success,100pass/1deselected,
unchanged full demo JSON/hash and frozen288. Initial independent test success
alone did not establish CI success. No merge/FROZEN; real acceptance still open.

## 2026-10-16 — D0111 v1 scope closure and one-company readiness

The current explicit v1 calculation design is complete for its agreed scope;
original historical requirements remain unrecovered, not silently reconstructed.
Synthetic engineering acceptance and real-company/empirical gates remain separate.
SMM input inventory is BLOCKED_INPUT_EVIDENCE: known pretax sensitivity is not
compatible with the operating-income route without verifiable reconciliation.
No eligible price/dividend/share-basis/common-cutoff bundle identified in scoped
current-branch inventory. Existing secondary research records retained with limits;
no repeated source search, invented historical observation, or company calculation.
See development/2026-10-16_D0111_SCOPE_AND_ACCEPTANCE.md and
2026-10-16_D0111_SMM_INPUT_READINESS.md. Code unchanged; no merge/FROZEN.

## 2026-10-17 — bounded new-source check and daily capture observation

Two additional official SMM HTML resources did not establish a compatible
operating-income sensitivity reconciliation. Keep BLOCKED_INPUT_EVIDENCE;
segment profit before eliminations is not consolidated operating income.
No further repeated search on the same issue absent new evidence.
BLS task October17 00:20 JST returned0 and matching CAPTURED receipt HTTP200;
actual observation is later than planned00:15, with cause uninvestigated.
See development/2026-10-17_D0111_SUPPLEMENTARY_EVIDENCE.md. Code and runtime
unchanged; no real-company calculation, prohibited tests, merge or FROZEN.

## 2026-10-17 — single synthetic exposure-to-return path

Code2a458a848966a52a1f1bcddd738a8a4c3bcc7a3c connects actual bridge
baseline/replay forecasts through valuation and D0111 returns in one reproducible
JSON artifact. Full inputs/intermediate hashes/terms/limitations are retained;
future-driver rejection prevents downstream outputs. Independent107pass/1deselected,
193-source mypy success and frozen288 unchanged; separate design audit no blockers.
See development/2026-10-17_PRODUCT_BACKLOG_AND_PATH_SPEC.md and
2026-10-17_RESEARCH_PATH_RESULT.md. Synthetic engineering slice accepted only;
real-company/empirical/product gates remain open. No merge/FROZEN/prohibited tests.

## 2026-10-17 — D0112 Portfolio Risk minimal engineering delivery

Recovered D0112 Portfolio Risk Engine/D0113 Portfolio Construction role names
from user-supplied architecture attachment; details are new explicit v1 policy,
not a reconstructed old frozen specification. Code68fcc74f8dd7cf4c7e846016e7204433b991c456
consumes D0111 comparisons with explicit exact capital weights, common terms and
hash-bound joint scenario attestation. Reports conditional weighted returns,
aggregate bear downside and company/sector/cash constraint breaches only.
Independent134pass/1deselected,195-source mypy issues0, fixedSHAclean and frozen288
unchanged; separate design audit no blockers. See development/2026-10-17_D0112_RESULT.md
and evidence/d0112/. Real portfolio suitability/efficacy and unsupported checks
are not accepted. No optimizer, merge/FROZEN, prohibited tests or runtime changes.

## 2026-10-17 — D0113 explicit-priority rule construction

Codecc0d1918460e6ef32c342e5f570ed3dd28c1e4b0 validates all desired D0112
inputs, applies exact company/sector/cash caps and quantum floor in caller
priority, retains reductions as cash, derives subset lineage and rechecks D0112.
New v1 policy, not recovery of original detailed requirements or optimal advice.
Independent156pass/1deselected,197-source mypy issues0; separate design audit no
blockers, frozen288 unchanged. See development/2026-10-17_D0113_RESULT.md and
evidence/d0113/. Minimum synthetic engineering slice only; actual policy/data/
portfolio efficacy remains unaccepted. No merge/FROZEN or prohibited tests.

## 2026-10-17 — analysis-to-portfolio synthetic integration acceptance

Code9b36bbe765596f67d4ec2a4a68dfef43f03ee852 passes actual typed bridge
forecasts through valuation, D0111 returns, D0112 desired risk, D0113 construction
and final risk. Desired constraint breaches remain diagnostic; future driver and
bad joint-binding cases stop downstream execution. Independent171pass/1deselected,
197-source mypy no issues, object-identity handoff and all nestedhash/CLI/context
checks, frozen288 unchanged; separate design audit no blockers. See
 development/2026-10-17_INTEGRATED_PATH_RESULT.md and evidence/integrated-path/.
Synthetic integration accepted only; product_acceptance remains false. Real data/
PIT/joint-scenario suitability and efficacy remain open. No merge/FROZEN or
prohibited tests, source/runtime changes or invented new D-number.

## 2026-10-17 — acceptance-candidate entry point and dependency snapshot

Pinned synthetic candidate598e8d25010e4ed1b13e4a7be570a62124b840ac, reviewed
integration9b36bbe765596f67d4ec2a4a68dfef43f03ee852. New documentation entry
 development/ACCEPTANCE_CANDIDATE.md and dated JSON consolidate actual contracts,
evidence/command limits,13 Draft ancestor PRs, excluded sibling4–6/governance
branch, CI success and remaining real-data/experiment/portfolio/operational gates.
Direct GitHub read-only and local ancestry checks; no code review/test repetition.
No merge/FROZEN or new functionality. Whole-product percentage remains unassessed.

## 2026-11-21 — pre-trade liquidity and correlation warnings (Step 1)

New package `lib/pretrade_risk/` with `liquidity.py` and `correlation.py`, CLI
`scripts/pretrade_check.py`, and 32 synthetic tests. Closes the two gaps D0112
names in its own `UNSUPPORTED` tuple ("LIQUIDITY", "CORRELATION") without
changing D0112: no import, no contract edit, no promotion of those strings.
Sector-code limits are a coarse proxy for correlation and pass holdings that
move together under one factor; measured return correlation covers that miss.

Estimates for warning only, so float rather than D0112's exact Decimal context.
Outputs are warnings, not optimiser inputs. VaR, CVaR, stress calibration and
covariance-based optimisation remain out of scope and unimplemented.

PIT safety is structural: both functions depend only on the `PriceHistorySource`
protocol, so bars after `as_of` cannot enter. The CLI bounds its J-Quants fetch
at `end_date=as_of` and builds `AsOfAdjustedPriceHistory`, keeping later
corporate actions out of the adjustment.

Unknown is not zero. Missing close/volume is excluded from the mean and counted
in `sessions_unknown`; below `min_known_ratio` (default 0.75 of 20 sessions) the
result is UNKNOWN, not OK. Zero or negative average turnover is UNKNOWN, not a
division. Returns are keyed by the interval `(previous_session_date,
session_date)` and paired only on identical intervals, so a gap in one series is
dropped rather than aligned against a different-length interval. Zero variance
yields an undefined correlation, reported as UNKNOWN rather than 0. Warning is
on positive correlation above the threshold only; negative correlation is
offsetting rather than concentration, and every estimated pair is returned so
the caller can see it.

Turnover is close x volume, invariant under split adjustment because
`apply_split_adjustments` divides price and multiplies volume by the same factor.

Tests are synthetic with no API contact: 2738 passed, 10 pre-existing
environment failures in `test_post_edit_quality_gate_hook.py` that reproduce
identically on the pre-change tree. Real-data confirmation against J-Quants is
not done here; this environment has no egress to that API. Acceptance on real
data therefore remains open and is handed to local validation.

## 2026-11-21 — PIT audit response for pre-trade warnings (Step 1)

Independent `pit-auditor` review of `lib/pretrade_risk/` returned 9 findings,
2 HIGH. Both HIGH findings were real and are fixed; every finding now has a
regression test. Suite 2758 passed, same 10 pre-existing hook-environment
failures.

HIGH 1 — the "structural PIT" claim held only at date granularity.
`bars_up_to` filters `session_date <= as_of.date()`, so a pre-open `as_of`
(09:00 JST) returned that day's unfinished bar. The shipped CLI happened to
dodge it with a 23:59 UTC constant; the exported library did not. Fixed by
moving the boundary into `lib/pretrade_risk/window.py`, which admits a session
only once `session_close_at(session_date) <= as_of`, and rejects tz-naive
`as_of` outright. The docstring claim was corrected rather than kept.

HIGH 2 — no staleness bound. `[-window_sessions:]` took the last N rows that
exist, not the N sessions before `as_of`, so a delisted or long-halted name
with history ending 18 months ago reported `sessions_known=20,
sessions_unknown=0` and a confident OK computed from years-old turnover.
`min_known_ratio` bounded only how *short* a history could be, never how *old*.
Added `max_staleness_days` (default 10) to both assessments; beyond it the
verdict is UNKNOWN. The bound is calendar days, not sessions: this package
holds no `TradingCalendar`, and inferring session structure from data presence
is forbidden by `lib/market_calendar.py`, so the limit is stated rather than
guessed.

MEDIUM — the CLI defaulted `as_of` to the UTC date, which for a JST user means
yesterday between 00:00 and 09:00 JST, and never checked `as_of` against
`retrieved_at`. Now defaults to `datetime.now(JST)` with no assumed end-of-day,
treats `--as-of DATE` as that date's close, and refuses a future `as_of` or one
after retrieval. Coverage floors counted rows rather than distinct sessions, so
duplicates from pagination overlap or `--codes 7203 72030` could pass the floor
on half the real evidence and inject `(D, D)` zero returns; sessions are now
deduplicated and the dropped count is reported. Codes are normalized before the
fetch, so an unnormalizable code fails before spending API quota instead of
producing an all-UNKNOWN report. `data_period` was the requested window and is
renamed `requested_data_period`, with observed first/last session now reported
per code.

MEDIUM — interval pairing prevents length mismatch but does not make paired
intervals comparable: when both codes lack the same date, one may be a halt and
the other a provider gap. Not resolvable without a calendar, so
`max_interval_days` is reported per pair and the limit is documented.

LOW — liquidity relied on undefended ordering from the protocol while
correlation sorted defensively; ordering is now enforced in one place. The
turnover invariance docstring cited `apply_split_adjustments` while the CLI path
uses `build_provider_derived_adjusted_bars`; corrected, and a test now pins
invariance through the path actually taken.

The auditor could not confirm tests existed because it had no search tooling and
guessed filenames. They exist as `13_tests/test_pretrade_liquidity.py` and
`test_pretrade_correlation.py`, now joined by `test_pretrade_window.py`.

## 2026-11-21 — Step 1 real-data validation on the user's local PC

Ran `scripts/pretrade_check.py` against the live J-Quants Standard plan from the
owner's machine; this session has no egress to that API. Acceptance for Step 1
is met: a list of codes produces both warnings, on real data, over three names
including a small one.

Confirmed fact, previously unverified: **J-Quants V2
`/equities/bars/daily` covers J-REITs.** 3283, 2979 and 8967 each returned 20 of
20 known sessions with no gaps and no duplicates. This was an open question when
the CLI was written and is now settled for these codes; it is not a claim about
every REIT or every period.

Single-name check (7203, position 1,000,000): average daily turnover
96,294,619,610 JPY, days_to_liquidate 1.04e-05, sessions 2026-10-23..2026-11-20,
staleness_days 1. The staleness figure is correct — as_of fell on a Saturday and
the latest session was the Friday — so the HIGH 2 guard behaves as intended
against live data, not only fixtures.

Three-name check (3283, 2979, 8967, position 1,000,000 each): turnover
1,119,658,660 / 232,664,070 / 431,803,615 JPY per day, all OK. No liquidity
constraint binds at this size; 2979 is the smallest and still clears the 3-day
threshold by three orders of magnitude.

Correlations came in at 0.673 (3283/8967), 0.610 (2979/8967) and 0.565
(3283/2979) over 249 overlapping returns — all below the 0.7 threshold, so no
warning fired. This contradicts the pre-run expectation, stated in conversation,
that three logistics REITs would correlate high enough to warn. Recording the
miss rather than the result alone: the estimate corrected a guess, which is the
reason the module exists. 3283/8967 at 0.673 sits close enough to the threshold
that the binary verdict hides the margin.

**The 0.7 threshold is deliberately left unchanged.** Lowering it now, having
seen three pairs land in the 0.56-0.67 band, would be fitting the parameter to
the sample — the pattern RESEARCH_RULES.md forbids. Any change must come from a
stated policy about tolerable co-movement, recorded before the next set of names
is examined.

`max_interval_days` reported 6 for every pair. Over a ~250-session window that is
a year-end or Golden Week closure, not a defect; the audit's unresolvable
halt-versus-gap ambiguity is visible to the reader as designed rather than
silently absorbed.

Snapshot persistence and offline rerun remain unwired, so sections D through G of
the local-validation procedure were not performed. The run was live-fetch only.

## 2026-11-21 — Step 2 closed, and a correction to the plan it invalidated

The period usage ledger (`06_backtests/period_usage_ledger.md`) completes Step 2:
the rule is written, the format is fixed, and H0001's usage is backfilled from
`preregistrations.jsonl`, `locked_test_audit{,_real}.jsonl` and the fixture
manifest. Every row was verified against those primary records, not recalled.

Backfilling it exposed an error in the plan written earlier the same evening.
"Japanese_Equity_Lab 完成までの方針書" proposed 2025 as the Locked Test window for
the Step 4 hypothesis. That window is already spent: H0001's real-data round
used 2025-01-06..2025-12-30 as its Locked Test, unlocked by the owner on
2026-08-19T13:26:58Z. Reusing it for a new hypothesis is exactly the
same-final-window contamination the ledger exists to prevent — the plan would
have reproduced the defect it was written to close.

The recommendation was made without first checking what H0001 had consumed. Both
references in the plan (Step 2's "fix the window at 2025" and Step 4's table row)
are corrected to leave the choice undecided and point at the ledger's remaining
inventory instead.

Remaining inventory as recorded: 2025 burnt in real data; 2022-2024 spent on
train and validation; 2026 used only as fixture, so unobserved in real data but
recent enough that incidental exposure cannot be ruled out; 2021 and earlier
untouched. The next Locked Test window stays undecided here on purpose. It is
chosen as part of a preregistration, with the reasoning recorded before the data
is touched.

## 2026-11-21 — Screener for one-shot stock review (Step 3)

New package `lib/screener/` (`visibility.py`, `financial_trend.py`,
`forecast_revisions.py`) and CLI `scripts/screen.py`, with 23 synthetic tests.
Suite 2781 passed, same 10 pre-existing hook-environment failures.

Scope was cut against what the repo actually has, not against the plan. The plan
listed PBR, dividend yield, ROE and the next earnings date. `normalize.py` states
plainly that Share Count, Dividend and ROE fields exist in the raw payload but
are not mapped to metrics, and that reading unmapped fields by guessing their
names is forbidden. Mapping them is source-onboarding work requiring official
spec confirmation, which §5 of the plan rules out for now. They are therefore
reported in an `unavailable` block with the reason, not omitted and not filled.

PER percentile is deferred rather than dropped. `lib/valuation` holds the model —
fail-closed, look-ahead guarded, denominator-regime aware — but driving it takes
the ~290-line orchestration that `scripts/jqs_std02_7203_historical_valuation_
remeasurement.py` shows for a single entity. The trigger for building it is the
first time a common stock's valuation needs judging; PER is not how J-REITs are
valued, so it would not have answered the question that motivated the screener.

Availability semantics are explicit rather than defaulted. `MARKET_PUBLIC_AT` is
used unless asked otherwise, because Phase4A gives every provider version an
`availability_basis` of UNKNOWN, so `PROVIDER_AVAILABLE_AT` returns nothing
unless the caller opts in. The report always carries which semantics produced it,
so a number can never be read without knowing its visibility basis.

Forecast revisions are the differentiated output and also Step 4's input: for
each company-forecast series, every version visible at `decision_at`, with
direction and ratio against the previous value. A ratio from a zero base is
UNKNOWN rather than infinite; a non-numeric version is UNKNOWN and does not
become the new base, so the next real revision still measures against the last
real figure. Negative bases use an absolute denominator, so an improving loss
forecast reads as UP rather than flipping sign.

A bug found by its own test: eligibility was filtered when selecting series but
not per version. Since a series_id spans metric_type, fiscal_year_target,
period_type, scope and accounting_standard, quarterly, forecast and
value-absent versions can share one series — and the last of them won. Both
levels now apply the same filter.

Restatements keep the latest visible version and record how many it superseded.
Periods with no visible version are absent rather than forward-filled. Series
split by an accounting-standard change stay separate rather than being silently
merged.

## 2026-11-21 — Forecast revisions were grouped by the wrong key (Step 3 fix)

Real-data validation on 7203 and 8035 showed the revision history was not a
revision history. Grouping used `series_id`, which contains
`fiscal_year_target` — a *relative* label (`CURRENT_FISCAL_YEAR`) rather than an
absolute year — and `current_period_type`, the quarter the disclosure belonged
to. Series therefore collected **the same quarter across different fiscal
years**: one series held every August Q1 disclosure from 2020 to 2026, and the
reported `change_ratio` between consecutive entries compared FY2021's forecast
with FY2022's. Those are different targets, so every ratio in the output was a
year-over-year comparison labelled as a revision.

Grouping is now `(metric_family, absolute target fiscal year end)`. The target is
read from disclosed fields only: `current_fiscal_year_end` when
`fiscal_year_target` is CURRENT, `next_fiscal_year_end` when NEXT. At an FY
disclosure the period has ended, so `*_current_year_forecast` is empty and the
new guidance sits in `*_next_year_forecast`; that mapping handles it without
inferring anything from field names or document types.

7203's FY2026 EPS forecast now reads as one sequence, confirmed against the live
payload: 237.57 at the May FY disclosure, 204.09 at Q1, 224.81 at Q2, 273.91 at
Q3, against an actual of 295.25 — a cut followed by three raises and a beat.
Previously those four points sat in four separate series.

Why the tests missed it: every fixture used a single series implying a single
fiscal year, so the case where one relative label spans several absolute years
was never constructed. The mechanics were tested; the domain semantics were not.
Two regression tests now pin both halves — quarters of one year must merge, and
the same quarter of different years must not.

Each revision now carries `disclosure_period_type` and `source_metric_type`, so
where in the year a change arrived, and which field carried it, stay visible.

Output volume was the second finding: one code produced 4,258 lines (7203) and
9,028 (8035), with 80 forecast series for 7203 alone — not the single screen the
step called for. The CLI now keeps the most recent `--forecast-years` target
periods, default 3.

Suite 2784 passed, same 10 pre-existing hook-environment failures.

## 2026-11-21 — Per-share actuals are not split-adjusted; three labelling defects

The regrouped output read correctly, so the next read went to the numbers
themselves. Three findings, one of which would have misled a decision.

**1. EPS crosses a per-share basis change with no flag.** The actuals trend for
7203 runs 803.23 (FY2021) then 205.23 (FY2022) — a 74% drop on its face. Taking
`net_profit / eps` for each period gives a divisor of roughly 2.795bn then
13.887bn, a factor of 4.97; every other year moves 0.98–0.99x. The per-share
basis changed, the business did not. Prices in this screener are already
as-of adjusted by `AsOfAdjustedPriceHistory`, while fundamentals are
as-reported — and nothing in the output said so. Any PER built across that
boundary would have been garbage, which is one more reason the deferred PER
percentile stays deferred until this is in place.

`lib/screener/per_share.py` now reports comparability over two independent
paths. The first is provider-confirmed: `CorporateAction.raw_adj_factor` from
J-Quants AdjFactor, official spec per D0034, which carries no inference but only
reaches as far back as the price window (600 days). The second is a rule-based
divisor discontinuity that needs no extra fetch and covers the whole trend. The
output always carries `corporate_actions_known_from`, because an empty event
list before that boundary is UNKNOWN, not "no events".

Nothing is corrected. The module detects and warns, per the root CLAUDE.md rule
that anomalies can only be judged mechanically. It also does not name a cause:
a split, a consolidation, an issuance and a restatement all produce the same
shape, so the finding stops at "the per-share basis is discontinuous". The
divisor is documented as a diagnostic quantity only — never displayed as a share
count and never fed into another calculation, since share count remains unmapped
in `normalize.py`.

Tolerance is ±25%, chosen from general properties rather than this name: the
smallest Japanese split changes the basis 2x, while buybacks and issuance move
share count by single-digit percent a year, so the band clears both by a wide
margin. Recorded honestly — the threshold was set *after* observing 7203's
4.97x. It gates a warning, not a strategy parameter, so it does not contaminate
a Locked Test, but it was not preregistered.

**2. One label covered three different situations.** `unknown_reason` was free
text, and "forecast value is not numeric" was emitted for the IFRS filer's
ordinary profit (which does not exist under that standard), for the current-year
forecast slot at the FY disclosure of the year just reported (where there is
nothing left to forecast), and for a genuinely absent value. `normalize.py`
already distinguishes the first via `ValueAvailability.NOT_APPLICABLE` on
confirmed spec (D0043); the screener was discarding that. `RevisionUnknownReason`
now separates FIRST_OBSERVED, NOT_APPLICABLE_UNDER_STANDARD,
TARGET_YEAR_ALREADY_REPORTED, VALUE_NOT_NUMERIC and PREVIOUS_VALUE_IS_ZERO. The
closed-slot case is decided from `fiscal_year_target` and `current_period_type`
alone, with no string interpretation. Series that are entirely
not-applicable move to `not_applicable_under_standard` instead of printing 15
empty rows — not-applicable is reported separately from unavailable, because
they are different claims.

**3. `revision_count` over-reported.** It returned `len(revisions) - 1`, which
counted the closed-out slot as a revision: 7203's FY2026 EPS showed 4 against
three actual changes (Q1 cut, Q2 raise, Q3 raise). It now counts entries that
were measured against a previous value; `observation_count` keeps the raw total.

Suite 2806 passed (+22), same 10 pre-existing hook-environment failures.

## 2026-11-22 — J-Quants V2 source onboarding for Step 3's missing outputs

Research only, per the `source-onboarding` skill; no adapter or normalizer code.
Report in `JQUANTS_V2_STEP3_SOURCE_ONBOARDING.md`. Unlike the EDINET round,
official docs were reachable from this session, so the findings below are
`PRIMARY_OFFICIAL` rather than inferred.

**The three gaps are disclosed fields, not derivations.** `/fins/summary`
carries `ROE`/`NCROE` and `ShEq`/`NCShEq` (added during 2026, all plans),
`BPS`/`NCBPS`, `Eq`/`NCEq`, the share counts `ShOutFY`/`TrShFY`/`AvgSh`, and the
full dividend set `Div*`/`FDiv*`/`NxFDiv*`. Separately `/equities/valuation`
publishes daily EPS/FwdEPS/BPS/ROE/FwdROE/PER/FwdPER/PBR/MktCap with documented
formulas, on all plans. So ROE, PBR and a PER percentile can be met with
retrieved values and no arithmetic of ours, which keeps the root CLAUDE.md rule
against filling numbers by calculation intact. Dividend yield is the one
exception — it appears in no endpoint and would have to be derived from `DivAnn`
and price. That decision is left open.

**Two findings outrank the feature work.**

First, corrections overwrite in place. `/fins/summary` rows corrected under the
same `DiscNo` replace the previous value, which is then unobtainable, and
`/equities/valuation` states plainly that correction history and pre-correction
data are not provided by any channel. A row fetched today therefore carries its
original `DiscDate`/`DiscTime` while possibly holding a later-corrected value,
and the API gives no way to tell. That is look-ahead leakage inherent to
fetching history after the fact. Our own snapshots taken near disclosure are not
good practice here, they are the only defence — which also means H0001's real
data round cannot be shown to have seen pre-correction values, since those
snapshots are outside Git (same constraint as the W0 open item).

Second, the provider does not supply the time any item became available. So
`PROVIDER_AVAILABLE_AT` resolving to UNKNOWN in Phase4A is not unfinished
implementation, it reflects a source-side fact, and `availability_basis=UNKNOWN`
is not a hole to fill. Standard-plan `/fins/summary` also updates daily rather
than continuously (continuous is Premium), so the earliest our pipeline could
have held a row is after that day's ingest — but per-record ingest times are not
published, so this stays UNKNOWN rather than becoming a derived bound.

**Confirmations of existing choices.** The official text says an empty string
means only that no value was stated — not withdrawal, not undecided — which is
exactly `MISSING_OR_UNSPECIFIED`. Ordinary profit is documented as blank under
both IFRS and US GAAP, matching `_NOT_APPLICABLE_UNDER_STANDARD`. And `DiscNo`
is documented as not guaranteeing order, with `DiscDate`/`DiscTime` to be used
instead; `normalize.py:57` already forbids deriving dates from `DiscNo`, and
`forecast_revisions.py` sorts on `published_at`, so both comply. Note the V1 doc
page claims ascending `DiscNo` ordering and contradicts V2 here.

**New hazards recorded.** Dividend per share is explicitly not adjusted for
splits or consolidations, so once mapped it belongs in `per_share.py`'s
`PER_SHARE_METRICS` — the same discontinuity found in EPS applies. Range-form
forecasts are not recorded at all, so a blank forecast may mean "disclosed as a
range" rather than "not disclosed". `/equities/valuation` returns nulls for every
indicator on ETFs, ETNs and preferred stock and everything but `MktCap` for
REITs, which matters because the recent work has been REIT-heavy. `/fins/dividend`
and `/fins/details` are Premium-only and unavailable on this plan. Fiscal-year
changes have no field of their own and must be read off `CurFYEn`, which bears on
the `target_fiscal_year_end` grouping added yesterday.

**Also found:** `/v2/fins/announcement` does not exist. V1's announcement
endpoint became `/v2/equities/earnings-calendar` (next business day only, March
and September year-ends), and a separate `/v2/fins/earnings-date` covering all
listed issues was released during 2026 — all plans, Standard reaching 10 years,
retention from 2014-09-01. Its response field list could not be retrieved and is
recorded as UNKNOWN. The official 開示書類種別 list likewise was not retrieved;
it is the fix for `*_Consolidated_US` DocTypes failing closed to
`accounting_standard=None`, which is why 7203's 2017–2020 actuals sit in a
separate series from 2021 onward.

## 2026-11-22 — Redirected output died on cp932 before the first API call

The Step 3 diagnostic was run as `> step3_diag.txt 2>&1` and crashed on its own
header line. On Japanese Windows, redirecting stdout makes Python encode with the
locale codec (cp932), and the header contained one em-dash (U+2014), which cp932
cannot represent. `UnicodeEncodeError` at the first `print`, so no request was
ever issued. The same script prints fine to a console, where the failure never
appears — it only happens on redirect, which is exactly how the guide told the
user to run it.

Scanning for the cause found precisely one offending character in the file, but
deleting it would only have postponed the problem: `screen.py` and
`pretrade_check.py` emit Japanese via `ensure_ascii=False`, so each is one stray
character away from the same death, and both are routinely redirected.

`lib/cli_io.py` fixes the class rather than the instance. `force_output_encoding`
leaves a stream alone when `isatty()` is true — Japanese already renders
correctly on this console, and forcing UTF-8 there could produce mojibake on a
legacy one — and switches it to UTF-8 only when redirected, which removes the
character-set limit entirely. Two encodings are offered because the destinations
differ: human-readable reports take `utf-8-sig` so PowerShell's `Get-Content`
detects UTF-8 from the BOM without an `-Encoding` flag, while JSON output takes
plain `utf-8`, since a BOM would break `json.load` downstream. The diagnostic
applies the BOM variant to stdout only, so `2>&1` yields one BOM at the top of
the file rather than a stray mark where stderr first writes.

Verified by reproducing the original conditions — `PYTHONIOENCODING=cp932` with
captured stdout — against the fixed script: no `UnicodeEncodeError`, clean exit 2
on the missing key. `13_tests/test_cli_io.py` keeps the regression, including the
em-dash encode that fails under cp932 and succeeds after the switch.

Suite 2815 passed (+9), same 10 pre-existing hook-environment failures.

## 2026-11-24 — Real-data observation settles the Step 3 source routing

Diagnostic run on 7203 and 89510 (日本ビルファンド). Report appended to
`JQUANTS_V2_STEP3_SOURCE_ONBOARDING.md` §16. Four results decide the design.

**ROE is available for ten years.** `ShEq`, `Eq`, `ShOutFY`, `TrShFY` and `AvgSh`
are filled on all 41 rows from 2017-02-06 — the Standard plan's ten-year horizon,
so as far back as the plan reaches. `ROE`, `BPS`, `NCShEq`, `NCEq` and
`PayoutRatioAnn` appear on exactly the 11 FY rows and nowhere else, which is
enough: one observation per fiscal year, FY2017 through FY2026, is precisely what
a ten-year annual trend needs. The 2026-added fields were the main risk to the
whole plan and they came back populated.

**PER and PBR percentiles are safe across splits; EPS and BPS are not.** At
7203's ex-date, `/equities/valuation` steps from EPS 1067.36 to 213.47 and BPS
8634.65 to 1726.93 — both exactly 5.0000x — while PER moves 9.73 to 9.71 and PBR
stays at 1.2. The ratios are continuous because price and per-share value shift
together, so a ten-year PER or PBR percentile from this endpoint needs no
split handling at all. The per-share levels are another matter, and the step sits
at the ex-date rather than at a fiscal period boundary, a different anchor from
`/fins/summary`.

`/fins/summary`'s own BPS carries the same break: the FY series runs 1.094x,
1.061x, 1.062x, 1.154x, then **0.228x** into FY2022, then 1.097x onward. So
`per_share.py` must cover BPS as well as EPS, and ±25% catches 0.228x with room
to spare. ROE is a ratio and is immune.

**REIT confirms the need for two sources.** For 89510, every indicator
`/equities/valuation` publishes is null across all 2440 rows except `MktCap`.
Routing works: `ProdCat` is 011 for 72030 and 013 for 89510.

**`from`/`to` are ignored by `/fins/summary`.** 41 records with the code alone,
41 with a 2024 range added. The official parameter table lists only code, date
and cursor, so the adapter has been sending two parameters that do nothing. No
PIT leak follows — the normalizer filters on `decision_at` — but
`fetch_financial_statements` advertises a bounded window it does not deliver, and
`raw_disclosure_date_range` will report wider coverage than was asked for. The
contract is misleading and should be corrected.

**Also closed:** `/fins/earnings-date` returns `PubDate`, `SchDate`, `FQName`,
`FYE`, `Code`, `CoName`, `CoNameEn` — 40 records for 7203, four a year, each
published about a month ahead. Querying by code yields the (published, scheduled)
pairs the PIT-safe usage needs, so that UNKNOWN is resolved from primary
observation. 7203's DocTypes are eight values, IFRS and US across FY/1Q/2Q/3Q,
all inside the official 42; US accounts for 14 of 41 rows, which is what
registering `_US` recovers.

**My own gap:** the diagnostic checked `/fins/summary` only for 7203, so the REIT
half of the routing decision — whether `DivUnit`, `BPS` or `ROE` come through for
a REIT at all — was never observed. The script now runs the same check for the
REIT code and adds `DivUnit`, `FDivUnit`, `OdP` and `OpP` to the watch list;
`OdP` also shows on real data whether ordinary profit is absent under IFRS as
documented, and what REIT disclosures do with it.

## 2026-11-24 (2) — REIT observation, and a guessed field name in my own diagnostic

Full results in `JQUANTS_V2_STEP3_SOURCE_ONBOARDING.md` §16.

**REIT and common stock swap fields for the same concepts**, so the REIT branch
is a different mapping rather than the same mapping with fewer values. For 89510,
`ShEq` is empty on all 27 rows while `Eq` is filled on 20; `DivAnn` is empty
while `DivUnit` is filled; `AvgSh` is empty entirely. Building a REIT's
book-value figures through `ShEq` would have yielded nothing but 取得不可. REITs
also disclose semi-annually — 20 FY rows over ten years — so a "ten-year trend"
is twenty points for them, with 日本ビルファンド closing in June and December.

**Ordinary profit confirmed from both directions.** `OdP` is 0/41 for 7203, whose
41 rows are entirely IFRS and US GAAP, matching the documented blank; and 20/27
for the REIT, which proves `_REIT` must *not* join
`_NOT_APPLICABLE_UNDER_STANDARD`. Declining to guess about JMIS and REIT in §12
turns out to have been the right call for at least one of them.

**PER and PBR percentiles need no split handling.** At 7203's ex-date,
`/equities/valuation` steps EPS and BPS by exactly 5.0000x while PER goes 9.73 to
9.71 and PBR holds at 1.2 — price and per-share value move together and cancel.
The levels are a different matter and their step sits at the ex-date, a different
anchor from `/fins/summary`, whose FY BPS series runs 1.154x then 0.228x into
FY2022. `per_share.py` needs BPS in `PER_SHARE_METRICS`.

**`from`/`to` confirmed ignored**: 41 records either way, and the official
parameter table lists only code, date and cursor. No PIT leak, since the
normalizer filters on `decision_at`, but `fetch_financial_statements` takes a
range it does not apply and `raw_disclosure_date_range` will overstate coverage.

**My own error, recorded because the conclusion nearly stood.** I put `OpP` in the
diagnostic's watch list. The real name is `OP` per `_METRIC_FIELD_MAP`, confirmed
in D0043. It came back 0/27 for the REIT and I began reading that as "REITs do
not disclose operating profit" — a non-existent field is always empty, so a fill
rate of zero is no evidence of non-disclosure. This is precisely what the rule
against guessing source specs exists to prevent, and the guess was mine, inside
the instrument built to check such things.

The script now compares every watched name against the payload's key set and
reports absent names separately, as a naming error rather than an observation, so
the same misreading cannot pass silently. REIT operating profit is UNKNOWN
pending a re-run with `OP`.

## 2026-11-24 (3) — Research phase closed; REITs do disclose operating profit

`OP` comes back 20/27 for 89510, so the reading I had started — that REITs do not
disclose operating profit — was wrong, as the guessed field name implied it would
be. With the existence check in place the fill-rate table raised no naming
warnings, which also confirms the remaining nineteen watched names are all real
fields in the payload.

Every observation the implementation depends on is now settled: the 2026-added
`ShEq` and `ROE` reach back the full ten years the plan allows; REIT data is
available through `/fins/summary` with a swapped field set; ordinary *and*
operating profit are both present for REITs; PER and PBR stay continuous across a
split while EPS and BPS do not; `/fins/earnings-date` exposes the published and
scheduled dates the PIT-safe query needs; `ProdCat` routes instruments; observed
DocTypes sit inside the official 42; and `from`/`to` are ignored by
`/fins/summary`.

What remains UNKNOWN does not block: where a REIT's distribution forecast lives
(`FDivUnit` is empty but `REITEarnForecastRevision` exists, so absence cannot be
claimed), negative-earnings handling in `/equities/valuation`, deletion semantics,
ordinary profit under JMIS and Foreign, and the `ProdCat` of ETNs and
infrastructure funds.

## 2026-11-24 (4) — Step 3 Stage 1: DocType registration and field mapping

**DocTypes registered, 8 entries to 28.** The official list reached on 2026-11-22
shows six suffixes, of which four name an accounting standard: `_JP` 日本基準,
`_US` 米国基準, `_IFRS` ＩＦＲＳ, `_JMIS` ＪＭＩＳ. Those are now explicit entries
across the period types and consolidation scopes whose strings were actually seen,
either on the official page or in real data. Strings never seen verbatim stay
unregistered: fail-closed already handles them safely, a warning surfaces them if
they appear, and a guessed spelling buys nothing. So the table is deliberately
incomplete against the official 42.

`_US` was the point of the exercise — it is what left 7203's 2017–2020 rows at
`accounting_standard=None`, and registering it also activates the
`USGAAP` entry in `_NOT_APPLICABLE_UNDER_STANDARD`, which had been unreachable
because no DocType mapped to that label. `_JMIS` gets its own constant and is
**not** folded into IFRS: the official list carries it as a standard of its own,
and IFRS-derived is not IFRS.

**`_Foreign` and `_REIT` are deliberately not mapped.** Their official labels are
「決算短信（連結・外国株）」and「決算短信（REIT）」— an issuer category, not an
accounting standard. Mapping them would be a guess. The real problem is that
DocType encodes two things at once, standard and issuer category, and the proper
fix is to separate the axes; that is outside Step 3. They go instead into
`_DOC_TYPES_WITHOUT_ACCOUNTING_STANDARD` so the log can distinguish "officially
listed, names no standard" (info, the spec working as written) from "not in the
list at all" (warning, schema evolution or a changed spelling). One message for
both would bury the second in the noise of the first.

REIT also stays out of `_NOT_APPLICABLE_UNDER_STANDARD`, because `OdP` came back
20/27 for 89510 — REITs do disclose ordinary profit. JMIS stays out for the
opposite reason: it looks like it should be absent, but the official text covers
only IFRS and US GAAP, so assuming would be guessing.

**Sixteen fields mapped, 23 metric types to 39.** Only names whose existence the
diagnostic's key-set check confirmed in both 7203 and 89510 payloads. Fields that
appear only in the official spec — `FPayoutRatioAnn`, `DivTotalAnn`, the
per-quarter `Div1Q`–`DivFY` — are left out, because the `OpP` incident earlier
today showed what an unobserved name costs: it reads as zero everywhere and looks
like an observation.

The modelling decision that mattered: **`ShEq` and `Eq` are distinct metrics, not
one metric read from different fields by instrument type.** For common stock both
are populated with different values — the existing code already said so — and for
a REIT only `Eq` is. The same holds for `DivAnn` against `DivUnit`, per share
versus per unit. Mapping them separately means normalize.py needs no
instrument-type branching at all; which one to show is the caller's decision. That
matches the module's existing rule that scope follows from which field group a
value came from, not from interpretation.

`ROE` and `PayoutRatioAnn` take the `provider_reported_` prefix that `EqAR`
already uses, for ratios the provider computes and the Lab must not recompute.
`ROE` is CUMULATIVE like `eps`, since its numerator is a period flow, unlike
`EqAR` which divides stock by stock. `BPS` is POINT_IN_TIME, a per-share stock at
period end. Share counts are kept as the two reported values; `ShOutFY - TrShFY`
is the derivation the official help gives, so it is not a guess, but normalize.py
does not perform it.

**Two now-false claims corrected.** `UNMAPPED_METRICS` in `financial_trend.py` and
the `unavailable.reason` in `screen.py` both said these figures were unmapped in
normalize.py. That stopped being true with this change. The screener still does
not output them, but the reason is now missing orchestration, not missing data,
and the text says so. Stage 4 closes it.

33 tests added, built from the values actually observed on 2026-11-24 rather than
invented ones. Suite 2848 passed, same 10 pre-existing hook-environment failures.

## 2026-11-24 (5) — Step 3 Stage 3: BPS joins the per-share watch list

`bps` was mapped in stage 1 and carries the same discontinuity as EPS: 7203's FY
series of BPS runs 1.154x then **0.228x** into FY2022 then 1.097x, so anyone
reading the trend sees a 77% collapse in book value that did not happen.

**The divisor for BPS is shareholders' equity, confirmed arithmetically rather
than assumed.** For 7203 FY2026, `ShEq / BPS` gives 130.3337億株 and `NP / EPS`
gives 130.3335億株 — agreement to six figures, ratio 1.000001. So BPS sits on the
same per-share basis as EPS and its numerator is 自己資本, not 純資産 (`Eq`). That
mattered because both fields exist with different values, and picking the wrong
one would have produced a plausible-looking but meaningless divisor. The FY2022
ratio comes out 4.928x against EPS's 4.97x, the small difference being period-end
shares versus weighted-average shares; both clear ±25% by a wide margin.

`divisor_source_metric` therefore becomes `DIVISOR_SOURCES`, a per-metric mapping,
and each `PerShareBreak` records which divisor found it. A metric with no
configured divisor, or whose divisor series is absent, goes to
`unchecked_metrics` — never silently to "no discontinuity".

**REITs leave BPS unchecked by design.** `ShEq` is empty for 89510 (0/27), so no
divisor can be built. Substituting `Eq` would be a guess about what a REIT's BPS
is computed from, which is UNKNOWN. Unchecked is the honest answer.

**Dividends stay out of the watch list.** `DivAnn` and `DivUnit` are documented as
not retroactively adjusted, so they carry the same hazard, but there is no total
metric to divide by and this module's method cannot see them. Listing them would
read as "checked, no discontinuity found", which is worse than their absence.

Suite 2855 passed (+7), same 10 pre-existing hook-environment failures.

## 2026-11-24 (6) — Step 3 Stage 4a: ROE trend, dividend yield, instrument routing

Deliberately ordered before the two new endpoints, so that stage 1's sixteen
mappings meet real data before more code is stacked on them. Two things in those
mappings were reasoned rather than observed and this is what tests them:
`provider_reported_roe` was given CUMULATIVE because its numerator is a period
flow, by analogy with `eps` — internal precedent, not observation; and ROE
appearing only on FY rows is expected to yield a clean annual series, which no one
has watched happen.

**`ProdCat` routing comes first, before any value is read.** `lib/screener/
instrument.py` maps the eight official codes onto four kinds. The grouping is by
*which field to read*, not by the codes themselves: domestic shares, foreign
shares and depositary receipts all use per-share dividend fields and so collapse
into `SHARE`; REITs use per-unit distributions and stay separate; ETFs and
preferred subscription certificates go to `OTHER`, meaning known but not covered.
An unseen code resolves to `UNKNOWN`, not `OTHER`, so a new product category is
exposed rather than quietly absorbed. Since `011` includes preferred shares, the
`SHARE` label is explicitly not a claim that something is common stock.

**Dividend yield reports forecast and trailing side by side.** They are different
quantities, and letting one stand in for the other when it is missing would put a
different number under the same name. Market convention uses the forecast, so both
are labelled and absent ones are stated absent. The ratio is a decimal, matching
`/equities/valuation`'s ROE convention rather than a percentage.

Current value only, as decided on 2026-11-22, and the reason is worth recording
precisely: dividend per share is not retroactively adjusted for splits, but the
*current* yield pairs the latest dividend with the latest price, so no comparison
crosses a period boundary and the discontinuity is never touched. A percentile
would touch it.

Field selection is fixed by instrument kind and never falls back on an empty
value. A REIT's empty `dividend_per_share_annual` is not a retrieval failure — it
is a concept the issuer does not report — and the same holds in reverse for a
common stock's empty `DivUnit`. `OTHER` and `UNKNOWN` produce nothing at all,
because which field would be right has not been confirmed.

The forecast comes through the existing revision machinery unchanged: the new
metric names end in `_current_year_forecast`, so `build_forecast_revision_series`
already picks them up and `metric_family` already strips them correctly. A side
effect of stage 1 worth noting is that **dividend forecast revisions now appear in
`forecast_revisions` automatically**, which is useful on its own. The current
forecast is the nearest target fiscal year not yet ended, and within it the last
revision carrying a number — so the value survives the slot closing at the
year's FY disclosure.

Actual dividends ride a second `build_financial_trend` call rather than joining
`TREND_METRIC_TYPES`, which would have bloated the trend the plan specifies.
`provider_reported_roe`, `bps` and `provider_reported_sheq` do join it: ROE
because the plan asks for it, the other two because `per_share.py` needs them to
see the BPS break.

A `/equities/master` failure degrades every code to `UNKNOWN` rather than aborting
the run, and says so in the output under `instrument_master` as well as in the
log, since a log line nobody reads is not a disclosure.

37 tests added. Suite 2892 passed, same 10 pre-existing hook-environment failures.

## 2026-11-24 (7) — A bare `list` annotation had been hiding type errors

Stage 4a crashed on the first real run: `Decimal / float` is unsupported, because
`RawOHLCVBar.close` is `float | None` while `assess_dividend_yield` declared
`price: Decimal | None`. mypy had passed `scripts/screen.py` cleanly.

The reason it passed is the finding worth keeping. `scripts/screen.py:178` read

    raw_by_code: dict[str, list] = {c: [] for c in codes}

A bare `list` is `list[Any]`, so every bar drawn from that dict was `Any`, every
field access on it was `Any`, and `Any` satisfies `Decimal | None`. **The bars'
field types had been invisible to mypy all along.** Nothing had depended on one
before — liquidity and correlation take the bars as objects and never pass a
field into a typed signature — so the hole stayed covered until the dividend yield
read `close`. Verified it is not a package re-export problem: calling the function
with a `float` through `from lib.screener import ...` is flagged correctly.

Four such annotations in `screen.py` and two in `pretrade_check.py` are now
parameterised. With the types restored, mypy reports the actual error at the
actual line, which is how this should have surfaced before the run.

The conversion itself goes through `str()`, and the helper says why in a comment
that is meant to survive tidying: `Decimal(0.1)` is
`Decimal('0.1000000000000000055511151231257827...')` while `Decimal(str(0.1))` is
`Decimal('0.1')`. Dropping the `str()` to simplify would push the binary expansion
straight into the yield. The signature now admits `Decimal | float | None`,
because the price pipeline is float by `liquidity.py`'s deliberate choice and the
dividend is Decimal by the disclosure pipeline's, and the yield genuinely spans
the two; converting in one documented place beats asking every caller to remember.

This is the fifth defect of the week that tests passed over, and the first where
the type checker should have caught it and was prevented from doing so by an
annotation written long before. Worth noting the pattern: the earlier four were
synthetic tests exercising mechanism without meaning; this one was a tool silently
disabled.

Suite 2897 passed (+5), same 10 pre-existing hook-environment failures.

## 2026-11-24 (8) — Stage 4a verified on real data; the two-path design earns itself

Ran 7203 and 8951 (日本ビルファンド). Everything stage 1 and 4a rests on holds, and
one output claim was false and is fixed.

**The two mappings that were reasoned rather than observed both hold.**
`provider_reported_roe` as CUMULATIVE produces a clean annual series, and ROE
living only on FY rows yields exactly what the plan wanted: ten annual points for
7203, as **two series** — USGAAP for 2017–2020 and IFRS for 2021–2026. That split
is the `_US` registration working, and it is the right shape, since ROE under two
different standards is not one comparable series.

8951 gives twenty points at June and December ends, confirming the semi-annual
REIT reporting predicted from the DocType counts. Its `accounting_standard` is
null by design, `_REIT` naming an issuer category rather than a standard.

Dividend yield reports both bases for 7203 — forecast 100円 at 3.02%, trailing
95円 at 2.87% — and trailing only for the REIT, 2489円 per unit at 2.08%, because
`FDivUnit` is empty there. Exactly the asymmetry the field observations predicted.

**The divisor path caught a break the provider path could not see, twice.** For
7203, `eps` breaks 4.968x and `bps` 4.928x at the FY2021–FY2022 boundary, each
through its own divisor. For 8951, `eps` breaks 5.000x between the June and
December 2024 periods, with per-unit earnings going 13724 to 2665. In both cases
`corporate_action_dates` is empty and `corporate_actions_known_from` is
2025-04-03: the 600-day price window reaches neither the 2021 nor the 2024/2025
change. So path 1 saw nothing and path 2 found it, which is precisely why both
exist — and because the window boundary is in the output, the empty event list
cannot be misread as "no events".

Per the module's own rule, the cause of the REIT break is not asserted. A basis
change is established; whether it was a unit split is not, and nothing in this
data settles it.

**The false claim.** For 8951, `bps` sat in `unchecked_metrics` while
`divisor_sources` reported that `provider_reported_sheq` had been used for it —
no divisor series exists for a REIT, so nothing was used. `bps` also appeared in
`per_share_metrics` and `unchecked_metrics` at once, because the code recorded a
metric as checked when its *series* existed rather than when a comparison actually
ran. The three fields now mean what they say: compared, not compared, and the
pairs actually used, with the first two disjoint.

Suite 2899 passed. Same 10 pre-existing hook-environment failures.

**Environment note.** `| Out-File -Encoding utf8` corrupted the Japanese in the
output: PowerShell decodes a child process's bytes with `[Console]::OutputEncoding`
(cp932 here) before re-encoding, and the JSON is left with stray control bytes
that no longer parse. The script writing UTF-8 does not help, since the damage is
on PowerShell's side of the pipe. Setting
`[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` once per session fixes
both `>` and `|` for every script. The numbers survived, being ASCII, so this run
did not need repeating.

## 2026-11-24 (9) — Step 3 Stage 2: the two new endpoints

`fetch_valuation_indicators` and `fetch_earnings_dates` added to the J-Quants
adapter. Both go through `_get_all_pages`, so the existing 1.05s throttle and
`x-api-key` header apply without a second code path — the test suite takes 3.3s
for twelve cases precisely because the throttle is live, which is the evidence
that it was not bypassed.

**Neither sends a date range.** `/equities/valuation` has no documented range
parameter and the full daily history is what a ten-year percentile needs anyway,
so `data_period` records `full_available_history` — truthful, unlike a requested
window that is not applied.

**`/fins/earnings-date` deliberately cannot be queried by scheduled date.** The
official release note says that searching by scheduled date returns only the
currently valid one, so corrected dates disappear and the date the market knew at
the time cannot be reconstructed. That is a PIT-breaking path, so it is not
offered as an argument at all; a test asserts the call raises `TypeError` if
someone tries. Querying by code yields the (published, scheduled) pairs that
constitute the revision history.

**A docstring that had gone false is corrected.** `fetch_financial_statements`
still said the endpoint name and the `code`/`from`/`to` parameters were a working
hypothesis because official docs were unreachable. Docs are reachable now, the
endpoint name is confirmed, and the official parameter table lists only `code`,
`date` and `cursor` — `from`/`to` are not in it and the 41-against-41 count
comparison showed they are ignored. The arguments stay for caller compatibility
but the docstring now says plainly that no filtering happens.

Both methods carry what the real-data observation established, including that
`/equities/valuation` returns nothing but `MktCap` for a REIT, that nulls must not
trigger a source switch, that per-share levels step at the ex-date while PER and
PBR stay continuous, and that correction history is not provided by any channel.

12 tests, mocked HTTP only, with response shapes taken from the 2026-11-24
observations. Suite 2911 passed, same 10 pre-existing hook-environment failures.

## 2026-11-24 (10) — Valuation percentile policy, fixed before looking at any distribution

Recorded ahead of implementing stage 4b, at the owner's instruction, so that none
of it can be tuned to an observed distribution. Every threshold below is argued
from a general property, not from this data.

**Indicators.** `PER`, `FwdPER` and `PBR` each get a percentile, all treated
identically. `FwdPER` is thinner (60 of 2440 rows null for 7203) but withholding
one indicator by judgement is harder to reason about than uniform treatment plus
honest coverage reporting, which makes thinness visible anyway.

**Non-positive values leave the distribution, and their own percentile is
UNKNOWN.** A negative PER means losses, not cheapness; leaving it in makes the
bottom of the distribution — which reads as "cheapest" — mean "largest losses",
inverting the output. Negative PBR likewise means negative book value. They are
excluded from the sample and the excluded count is reported, so the denominator is
never silent. When the *current* value is itself non-positive, its percentile is
UNKNOWN rather than 0 or 100: a value excluded from a distribution cannot be
placed in it. The alternative convention of mapping negative earnings to
infinitely expensive is a transformation we would be inventing, so it is not used.

**Window: ten years back from `decision_at`**, reusing the CLI's existing
`--years`. Only rows whose session has closed by `decision_at` are eligible, by
`session_close_at(Date) <= decision_at`, the same rule the bar window uses — the
value is computed from that session's close, so it is not knowable earlier.

**Percentile definition: the empirical CDF at the current value**, that is
`count(x <= current) / n` over the eligible sample, with the current observation
included in its own sample. One convention, stated, so nobody has to guess which.

**Minimum sample: 250 sessions.** A percentile over fewer observations describes
roughly a year, not ten, and the label "ten-year percentile" would then mislead.
250 is one year of trading sessions, which is the smallest span for which the
output's name is not actively wrong. Below it the percentile is UNKNOWN. First
date, last date and n are always reported, so a three-year sample is never
mistaken for ten.

**Staleness: 10 days**, the same figure `liquidity.py` already declares. Reusing a
threshold already argued for beats inventing a second one. Past it the current
value is not current — delisting or suspension — and is reported as UNKNOWN with
the staleness stated.

**No split handling, and the reason is structural.** PER and PBR stay continuous
across an ex-date because price and per-share value scale together and cancel;
observed on 7203 at 2021-09-29 (PER 9.73 to 9.71, PBR 1.2 to 1.2) and resting on
that structure rather than on the single observation. Per-share *levels* do step,
and `per_share.py` reports those independently.

**Not decided here**, deliberately: whether to display a percentile band or any
cheap/expensive judgement. The plan forbids recommendation output
(「推奨判定、スコアリング、自動ランキング」), so the screener reports the number and
the human reads it.

## 2026-11-24 (11) — Step 3 Stage 4b: percentiles and the earnings schedule

Implements the policy recorded at (10), unchanged. Two modules, both reading raw
payloads and computing nothing the provider already publishes.

`lib/screener/valuation_percentile.py` takes `/equities/valuation` rows and
reports, per indicator, the current value, the empirical-CDF percentile, the
sample size, and **separate counts for non-positive and missing exclusions** — so
the denominator is never silent and a thin `FwdPER` series is visible rather than
quietly averaged over. Coverage dates come out on every call, so a three-year
sample cannot be read as ten. Staleness imports `liquidity.py`'s constant rather
than restating the number, which makes the reuse real in code instead of a claim
in a comment.

`lib/screener/earnings_schedule.py` keeps every visible (published, scheduled)
pair rather than the latest one, because collapsing them erases the revision
history that the scheduled-date query would also have erased. `revision_count`
counts second-and-later publications for the same `(FYE, FQName)`, so a date
re-reported at the same value still registers as a report. Visibility is by
`PubDate <= decision_at`; the module's docstring states plainly that this is the
optimistic side of a day-granularity boundary, since publication times are not
provided, and why that was judged acceptable here.

**The screener does not call `/equities/valuation` for a REIT at all.** Not "calls
it and discards nulls" — `ProdCat` decides before the request, which is both the
rule from (10) and one fewer pointless HTTP call. REITs get a stated reason in
place of indicators.

Three more now-false claims corrected: `pbr` leaves `UNMAPPED_METRICS`'s filter,
and `per_percentile` no longer says orchestration is missing, because it is not.

37 tests added. Suite 2948 passed, same 10 pre-existing hook-environment failures.

**Step 3's output specification is now complete.** All five items the plan lists
are produced. What remains for the T gate is acceptance, not construction: three
or more codes verified (7203 and 8951 done) and one real use for an actual
investment decision.

## 2026-11-24 (12) — Stage 4b on real data: percentiles work, my revision count did not

Ran 7203, 8951 and 6758. Three findings.

**The percentiles read correctly.** 7203 comes out PER 9.62 at the 41.4th
percentile, FwdPER 10.93 at 45.5, PBR 1.04 at 46.8, over 2440 sessions from
2016-11-24. FwdPER's 60 missing rows match the 60-of-2440 observed on 2026-11-24
exactly. 6758 gives PBR 2.95 at the 95.8th percentile — near the top of its own
ten-year range — which is the kind of number the tool exists to produce. REITs
are skipped before the request: `requested_codes` is 7203 and 6758 only.

**An UNKNOWN closed itself.** 6758's `PER` has no current value and 252 of 2440
missing, `FwdPER` 236 missing, `PBR` zero missing — the gaps sit only on the
earnings-based indicators. And across 7320 indicator-observations,
`excluded_non_positive` is **zero everywhere**. So `/equities/valuation` appears
to return null rather than a negative PER, which answers §14's open question about
negative earnings.

It also costs something: **the provider has already merged "negative" into
"absent", so `excluded_missing` cannot separate them.** The policy at (10)
distinguishes the two and the distinction is still right on our side of the
boundary, but it is unobservable upstream. Recorded as a limitation, not a defect.

**`revision_count` was wrong, and the comment next to it said why.** 7203 reported
36 revisions across 40 entries. The key was `(FYE, FQName)`, and `FYE` is `"0331"`
— MMDD, no year — so `(0331, 3Q)` collided across ten years: four distinct keys,
thirty-six "second or later" entries. The `ScheduledEarnings.fiscal_year_end`
docstring says "年が入っていない——日付に変換しない", written by me, two functions
above the code that used it as a fiscal-year identifier.

The fiscal year could be inferred from the scheduled date, but that needs the
assumption that disclosure follows the period end within a few months. Rather than
invent a division the source does not carry, the property now counts only what is
computable: the same `SchDate` reported under more than one `PubDate`. Revisions
that *changed* the date are not counted at all, and the docstring says so —
`entries` keeps them for a human to read.

**`next_scheduled: None` for all three is correct, not a defect.** 7203's third
quarter date is published in early January each year (2017-01-04 for 2017-02-06),
so in late November it does not exist yet. Showing the most recent past date
instead would have been wrong and would have looked fine, which is exactly the
substitution the stated reason prevents.

Suite 2948 passed. Same 10 pre-existing hook-environment failures.

## 2026-11-24 (13) — The one-screen view, which the acceptance criterion already required

Step 3's acceptance criterion reads「銘柄コード1つで上記が**1画面または1CSV**で
出る」. The JSON is 409KB and 5690 lines for three codes, 136KB each — neither one
screen nor one CSV. The plan also says「使われないツールは完成していない」, and a
form nobody will read is a form nobody will use, so this was not an addition to
Step 3 but an unmet part of it.

`lib/screener/render_text.py` renders one screen per code (14 lines with every
warning showing), and `--format text` is now the default, with `--format json`
kept for machine reading and snapshot reconciliation. Rendering lives in `lib/`
rather than the script so it can be tested; the JSON path was not touched, so the
output verified earlier today still holds.

**No verdicts.** The plan forbids「推奨判定、スコアリング、自動ランキング」, so a
test asserts that 割安, 割高, 買い, 売り, 推奨, おすすめ, お得, 狙い目 and 有望
appear nowhere in the output. A percentile prints as "41%" with no adjective
attached. Unavailable values keep their reason in shortened form rather than going
blank, forecasts carry the 予想 label and their target period per the root rule,
and the corporate-action window boundary is stated so an empty event list cannot
read as "no events".

Two formatting defects caught by actually looking at the output:

`days_to_liquidate` printed as `0.000` for 7203, where the real figure is
1.04e-05 — a `.3f` format silently erased the information for exactly the
large-cap case where the answer is "trivially liquidatable". It now reads
"0.01日未満で解消 (閾値 3日)", with the threshold alongside so the reader knows what
a warning would mean.

Labels were padded with character counts, so Japanese ones broke the column:
`配当利回り` is five characters but ten cells in a monospace terminal. Padding now
uses East Asian display width, and a test asserts every label occupies exactly 14
cells. Worth noting that my first attempt to *check* the alignment measured
characters too, and reported a misalignment that did not exist.

29 tests. Suite 2978 passed, same 10 pre-existing hook-environment failures.

## 2026-11-24 (14) — The text view said 取得不可 while the data was there

Reading the real output for three codes found two things.

**The forecast line was hard-coded to `eps`, so it reported 取得不可 for companies
that do publish guidance.** 6758's EPS forecast is empty across all three target
years — but operating profit, sales, net profit and dividend per share all carry
values. 8951 is the same shape: EPS, net profit and dividend empty, operating
profit, ordinary profit and sales populated. Both issuers guide; neither guides
per-share EPS through this field. **The screener was displaying available data as
unavailable**, which is the one failure mode the "state what is missing" rule
exists to prevent, arrived at from the other direction.

The renderer now takes the families that have values, in a declared display order
with operating profit first (it is what Japanese earnings releases put at the
centre of company guidance), shows two to stay inside one screen, and counts the
rest rather than dropping them silently. The order is explicitly a display
sequence, not a judgement of importance.

Worth recording that I nearly fixed the wrong thing: my first hypothesis was that
`_forecast_lines` picked the furthest target year, which would be empty for an
issuer that does not guide two years out. Checking the data before changing code
showed all three of 6758's target years were empty, so the selection logic was
fine and the family choice was the defect.

**`基準不明` overstated what we do not know.** A REIT's `accounting_standard` is
null because `_REIT` is deliberately unmapped — it names an issuer category, not a
standard — so "unknown" reads as a data failure where there is none. Now
「基準の対応なし」, which is true whether the DocType names no standard or is
genuinely unrecognised. The underlying distinction does exist in
`_DOC_TYPES_WITHOUT_ACCOUNTING_STANDARD` but does not reach the trend; threading it
through `DisclosureEnvelope` for a label is not worth it today, and the wording no
longer misleads.

36 renderer tests. Suite 2985 passed, same 10 pre-existing hook-environment
failures.

## 2026-11-24 (15) — Readability defects the first real text output exposed

The forecast fallback worked, and reading the result found three things that
defeated the point of a one-screen view.

**Amounts printed in full.** Operating profit guidance came out
`3000000000000.00 → 3400000000000.00 → 3900000000000.00` — forty-eight characters
of digits for 3 to 3.9 trillion yen. Amounts now round to 兆 and 億; per-share
figures (EPS, dividend, distribution) stay in yen, since rounding those would
destroy the only digits that matter.

**Long family names collided with their values.** `予想(operating_profit)` is 22
cells against a 14-cell label column, so `_label` added no padding and the value
butted straight against the parenthesis. The family now sits in the value area
behind a `会社予想` label, with short Japanese names — the internal metric_type
stays in the JSON for reconciliation.

**A REIT's history was twenty numbers on one line.** 89510 reports semi-annually,
so ten years is twenty points. Capped at ten, taken from the end, labelled
`推移(直近10/20期)` so the truncation is stated rather than silent; a short series
reads `推移(6期)`. Not thinned — the recent end is kept whole.

Revision counts also moved onto the sequence line, which saves two lines per
family. A share with every warning showing now renders in 17 lines.

Three earlier renderer tests asserted on the old wording and internal names and
were updated; they were testing the display, which is what changed.

42 renderer tests. Suite 2991 passed, same 10 pre-existing hook-environment
failures.

## 2026-11-24 (16) — The 方針書's reason for rejecting a UI no longer holds

Nothing implemented. This records an observation and a direction, per
`CLAUDE.md`「仕様変更が必要になった場合はコードを勝手に変えず `DECISIONS.md` に記録する」.

The 方針書 rejects a UI in two places: the 却下する作業 table (「UI・ダッシュボード /
CSV とターミナル出力で足りる」) and the やらないこと list (「UI(CSVかターミナル出力で十分)」).

**That reason was a prediction, made before the tool had ever been used.** The first
real use — choosing among 3283 / 2979 / 8967 for an actual investment decision — tested
it. The owner found re-running `scripts/screen.py` in PowerShell for each look too
costly and asked for something browsable instead. The prediction was wrong.

A second point the 方針書 did not consider: the 「1画面」 acceptance criterion
**deliberately withholds data** (`他 N 指標あり (--format json)`, `推移(直近10/20期)`).
"Comprehensive" and "one screen" are in tension by design, and no amount of CLI
polish resolves it. A UI can carry a summary and a drill-down at once.

**What still holds** is the 却下 table's deeper pattern, which is not about terminals.
D0111〜D0113の拡張 was rejected because widening before anything is verified is
「JELが膨らんだ原因そのもの」; 自動独立審査 because 「それ自身が未完プロジェクトを1個
増やす」. A UI is that same shape of risk. So the sequencing matters more than the
decision itself.

**Decided by the owner, 2026-11-24:**

1. **Step 3 closes first.** One investment judgment remains in its acceptance
   criteria. Starting a UI now would leave T open indefinitely.
2. **The form is an independent Streamlit app under `Japanese_Equity_Lab/`** — not a
   page added to the repository-root `app.py`. That app's providers (yfinance,
   Finnhub) carry no PIT guarantee. Putting PIT-gated numbers beside non-PIT ones on
   one screen reproduces exactly the defect class fixed twice today: a half-period
   distribution shown as an annual figure, and a structurally inapplicable field
   shown as a missing value. **Same name, different quantity.** `lib/screener/` is
   already UI-independent (that is why `render_text.py` is separate), so wiring is
   the only work; no logic moves into the UI (root `CLAUDE.md`).

The 却下 row in the 方針書 stays as written until that work begins. This entry is the
record that its stated reason has been falsified by use.

## 2026-11-24 (17) — Two Source findings the first real investment use exposed

Using the screener on 3283 / 2979 / 8967 for an actual decision surfaced two
defects that synthetic tests could not have found, because both are facts about
what the provider's fields mean.

**`DivUnit` excludes 利益超過分配金.** 2979's 2026-05 period reads 2,381 here and
2,708 in the market. The difference is 327. Arithmetic pins it: 当期純利益
1,732百万 ÷ 727,500口 = 2,381 exactly, so `DivUnit` carries only the distribution
of period profit. 8967's values match the market exactly (2,365 / 2,150 / 5,578),
so this is **systematic only for REITs that pay 利益超過分配金**, and it
understates their yield by roughly 0.3 points. Which field holds the excess
portion is UNKNOWN; like `NxFDivUnit`, it does not get mapped on a guessed name.
Until then the REIT output states the basis (`利益分配金ベース`).

**A forecast revision's direction was shown without its level.** 8967 rendered
`営業利益 60億 → 66億 (改定1回)` — an upward revision that is nonetheless *below*
the latest actual, while the issuer guided 1口分配金 down, 2,365 → 2,200 → 2,250.
Read alone, an upward revision looks like momentum. **Direction and level are
different facts.** The forecast block now carries a 直近実績 line naming each
shown family's latest actual with its fiscal period; placing it inline pushed the
family lines past 90 cells with three revisions at 兆 scale. Target periods are
now `YYYY-MM期` rather than a full date, which narrowed the family lines from 85
to 80 cells, so the block is narrower than before despite the extra line.

**A test was passing for the wrong reason.**
`test_forecast_picks_the_latest_target_within_a_family` asserted
`"2027-03-31" in text`, and the dividend-yield line's forecast period carries the
same date — so it passed without ever reading the forecast line. Now scoped to
that line and asserting the absence of the older target too. Worth noting as a
pattern: whole-output substring assertions pass on coincidence.

3012 passed, same 10 pre-existing hook-environment failures.

## 2026-11-24 (18) — Step 3 status

Output specification complete; every item the 方針書 lists renders. Acceptance
criteria: 1画面 met, 3銘柄以上 met (7203 / 8951 / 6758 / 3283 / 2979 / 8967).
The third, 「実際に1回、自分の投資判断に使ってみる」, is the owner's action and is
**not marked met here** — the screener was used on the three logistics REITs and
produced material (NAV comparison, distribution history, correlation, the two
findings above), but no BUY/HOLD/SELL was recorded. Per `CLAUDE.md`, phase
transitions need an explicit `phase-close`, and the final judgment is the
human's. Step 3 stays open until the owner says otherwise.

## 2026-11-24 (19) — Step 3 独立レビュー: BLOCKER 1件・HIGH 2件を修正、残りを棚卸し

`phase-close` の Step 12/13 で `pit-auditor` と `skeptic-reviewer` を独立に回した。
本日自分のコードで3件の欠陥を実データ経由でしか見つけられなかったため、自分で
自分を見るのは弱いと判断した。両者が同じ門を指摘した。

**[BLOCKER] 合算の門が窓の先頭を見ていなかった。** `crossed` は `ends[1:]` を
走査していたので、基準不連続の遷移先が `ends[0]` に当たる窓を素通りさせた。
配当側の段差は eps 基準の遷移先と同じ期かその1期あとにある(どちらかは特定不能)
ため、遷移先が先頭なら段差は `ends[0] → ends[1]`、すなわち**合算の内側**に来る。
実データで両方向の実例がある:

- 8967 を `--as-of 2025-09-30` 相当: `5578 + 2150 = 7728` を12か月分として出す
- 3283 を `--as-of 2025-12-01` 相当: `5521 + 1830 = 7351` → 約8.98%(現基準の
  水準 4.33% の約2.1倍)

`notes` は空のまま `TRAILING_12M` を名乗るので、**直す前の「半分に見える」より
悪い。** ラベルが健全だと主張している。`ends` 全体を見るよう変更。`window_start`
に当たる場合は合算区間の外なので除外のままで、3283 の現在の 1830+1716 は通る。

**[HIGH] 予想側に期の長さの門が無かった。** 修正は実績側だけに入っていた。
`FDivUnit` は mapped 済みで `FiscalYearTarget.CURRENT_FISCAL_YEAR`、REITの会計期間は
6か月なので、値が入れば**半期ぶんが無印の「予想 X%」として年額の隣に並ぶ**。
今日実績側で直した欠陥が予想列に残っていた。観測された決算期の長さを付け、
表示も `予想6か月` と書くようにした。

**[HIGH] 不連続が「無かった」のと「検査できなかった」が区別できなかった。**
門に渡るのは検知された日付の集合だけで、除数が取れず1指標も検査できなかった
場合、空集合は「不連続なし」と同じ。Lab CLAUDE.md「Unknownは0ではない。
Unknownはfalseでもない」に抵触する。`basis_check_performed` を別に渡し、未検査なら
`TRAILING_12M` に留保を付ける(基準のラベル自体は落とさない——12か月であること
自体は変わらないため)。この分離のために `_Trailing.annualized` を明示フィールド
にした。`notes` の有無で代用していたせいで、留保が付くだけで `TRAILING_PERIOD`
に落ちる挙動になっていた。

**[MEDIUM] `DivAnn` の年額扱いが Field 名由来だった。** 「FY=12か月」は成り立たない
——このリポジトリは半期決算の開示を `PeriodType.FY` として通す実例を自分で持って
いる。`OpP` の綴り推測と同じ型なので、観測された期の長さと矛盾したら受け取らない。

**[MEDIUM] 予想が無いことが画面から消えていた。** `unknown_reason` は figures が
全滅したときだけ埋まるため、実績だけ出た REIT では「予想が無い」事実がテキストにも
JSON にも残らなかった。ルートCLAUDE.md 規約2 の対象。`forecast_unknown_reason` を
追加し、理由(`TARGET_YEAR_ALREADY_REPORTED` 等)を明示する。

**[MEDIUM] 偶然で通っていたテストが4本あった。** 既定フィクスチャは
`forecasts=()` なので出力に必ず `会社予想  取得不可` 行が入り、ヘッダ行に
`instrument_kind.value` が入る。この2行が広い部分文字列を満たしていた:

- `test_missing_valuation_states_a_reason` — `"取得不可"` は会社予想行、`"REIT"` は
  ヘッダ行で満たされ、**`_valuation_lines` が空を返しても通った**
- `test_forecast_dividend_is_labelled_as_a_forecast` — 配当行のラベルを消しても通った
- `test_dividend_shows_the_target_period_for_each_basis` — `"2026-03-31"` は ROE 行
- `test_missing_dividend_states_a_reason` — `"取得不可"` が別行

4本すべて対象行を特定してからアサートするよう修正。**出力全体への部分文字列
アサートは行が増えるほど偶然成立しやすい**、という一般的な教訓。

### 繰越(Step 3 のクローズ時点で未解決、タスク化済み)

1. **権利落ち日(経路1)で門を作れないか。** `per_share.py` 自身が
   `CorporateAction.raw_adj_factor` を「推測を含まない一次情報」と呼び、
   `screen.py` は既に events を持っているのに、門には位置が不確かな経路2しか
   渡していない。権利落ち日が分かれば1期ずれ問題そのものが消える。
   `corporate_actions_known_from` より前は UNKNOWN と明記した上で OR にする案
2. **同一期末が複数seriesで衝突したときの選択**が `published_at` 同値/両方None で
   series_id 順に落ちる。宣言した availability semantics のタイムスタンプで
   決めるべきで、合成データにこの経路を通るテストが無い
3. **`render_text._latest_actual` に会計基準の出所と同値時の決定規則が無い。**
   7203 は USGAAP と IFRS が同じ期末を持つ。ROE行は `※基準が複数` を出すのに
   直近実績行は出さない。月数も書いていない
4. **「当期予想」の定義が画面内で2つある。** `_current_forecast` は
   「`>= as_of` のうち最も近い期」、`_forecast_lines` は「`target` が最大」で
   `>= as_of` 条件が無い。決算期末から発表までの期間に食い違う
5. **`--forecast-years` が算出指標を変える。** 表示用CLIノブなのに、絞った後の
   `forecasts` を `assess_dividend_yield` にも渡しているため、小さくすると
   配当利回りの予想 figure が黙って消える
6. **株価の staleness 上限が無い。** `assess_liquidity` は `max_staleness_days` を
   受けるのに、利回りの分母はいくら古い終値でも警告が出ず、`price_session` も
   テキストに出ない
7. **`published_at` が既知の部分集合の max。** 合算した期の一方が開示時刻不明の
   とき、報告される出典日が実際より古くなる
8. **1画面テストが新規行を数えていない。** `_dividend()` は `history=()`、
   `_reit_dividend()` は `figures=()` で、どちらも producer が出せない状態。
   REIT 最悪ケースは手計算で約22行(上限24)だが、機械チェックの外にある
9. **予想 family の優先順**で `distribution_per_unit` が7族中最後・表示上限2。
   普通株の実データを見て決めた順序が REIT で裏目に出る形(影響は表示順のみ)

3017 passed、`test_post_edit_quality_gate_hook.py` の10件は従来からの環境起因。

## 2026-11-25 (20) — 再レビュー: 自分の修正が同型の欠陥を作っていた。門を一次情報へ寄せた

`pit-auditor` と `skeptic-reviewer` を修正後に再実行。前回の BLOCKER は両者
**CLOSED**。しかし**両者が独立に同じ新規 HIGH** を指摘した。私が直したときに
作ったものである。

**[HIGH] `months_covered` に「信用しない」と判定した値を入れていた。** 期の長さを
裏付けられない経路で `_one_period(period_months, ...)` と渡していたため、穴がある
ケースで `basis=TRAILING_PERIOD, months_covered=12` となり、表示は
`実績12か月 2.10% (1716円)`。**最初に直した欠陥の症状が、enum から月数ラベルへ
移っただけ**だった。株式側では逆方向にも出る(FY開示が1期落ちると `実績24か月`)。

私が足した回帰テストは `basis` と `dividend` しか assert していなかった。
**同じファイルの別のテストは `months_covered == 4` を確認している。** 片方だけ
抜けた。`months_covered` は**分子が覆う月数**であって「最後に見えた2期末の間隔」
ではない、という契約を docstring に書いた当人が破っていた。

### 門を経路1(権利落ち日)へ寄せた

両レビューが指摘した「経路2は両方向に外れる」が決定的だった。`effective_date` は
**基準が切り替わる点そのもの**なので、段差位置を推測する必要がない。窓の期末を
`ends`、権利落ち日を d として:

- `d <= ends[0]` → 全期が新基準 → 合算可
- `d > ends[-1]` → 全期が旧基準 → 合算可
- その間 → またぐ → 拒否

3283で検算すると、経路2が過剰に拒否していた窓(末尾 2025-05-31、4420+5521)が
正しく通る。窓全体が `corporate_actions_known_from` 以降に収まるときだけ経路1を
使い、届かない範囲は従来の保守的な経路2に落とす。`per_share.py` 自身が書いている
「2経路の OR」の形になった。

### ほかに閉じたもの

- **`len(ends) == 1` で門2を回していた。** 足し算をしていないのに「合算する期の間に
  不連続がある」という**事実でない理由**で降格していた。前回の修正で新しく入った経路。
- **理由文が断定形だった。** 配当側の段差位置は確認できていないので
  「またぐ可能性がある」に改めた(`per_share.py` の語法と揃える)。
- **年額Fieldで観測が取れないときに Field 名の前提へ無言で戻っていた。** 拒否はせず
  (`DivAnn` は年間配当のFieldなので値自体は使える)、`basis_check_performed` と同じ形で
  **留保を付ける**。両レビューがこの設計を妥当と評価している。
- **`basis_check_performed` の計算が誤解を招く形だった。** `per_share_metrics` と
  `unchecked_metrics` は構造上互いに素なので、差集合は前者と同じ。「重複を除いている」
  という誤った保証を読み手に与えていた。コメントで意味を明記。

### テストを足した(レビューが「0件」と指摘した分岐)

`予想Nか月` の表示、`forecast_unknown_reason` の表示、`render_text._latest_actual`
の判定時点フィルタ、権利落ち日の門(またぐ/またがない両方)、`len(ends)==1` で
降格しないこと、断定語を使わないこと、`months_covered` が None であること。

**偶然で通っていたテストを4本追加で修正。** 前回4本直したが同型が残っていた。
`_render()` の既定が `forecasts=()` なので出力に必ず「会社予想 取得不可」行が入り、
`"取得不可" in text` が**対象を見なくても真**になる:

- `test_unknown_percentile_states_a_reason_not_zero` — `_valuation_lines` が空を返しても通った
- `test_unknown_liquidity_states_a_reason` — `_liquidity_line` を落としても通った
- `test_no_roe_states_a_reason` — 理由文字列が会社予想行で満たされていた
- `test_a_share_does_not_get_the_excess_distribution_note` — 既定 fixture は
  `history=()` で推移行がそもそも描画されず、出し分けが壊れても検出できなかった

**1画面の最悪構成テストを追加(繰越 LOW から昇格)。** 既存の「全部乗せ」テストは
`dividend` を既定のままにしていたため、今回追加した5行を1行も数えていなかった
(実測15行)。配当の留保・予想理由・推移・またぎ注記・利益分配金注記・per-share
break 2本・会社予想2族+直近実績を全部入れた実測は **23行 / 上限24**。余裕1行。

3027 passed。`test_post_edit_quality_gate_hook.py` の10件は従来からの環境起因。

### 繰越(更新)

前回(19)の9件のうち、①権利落ち日での門 は**完了**。残り8件に加えて:

10. **決算期の長さは開示されている。** `CurPerSt`/`CurFYSt`/`CurFYEn` は
    `normalize.py:727-732` でパースされ `DisclosureEnvelope` に載っているのに、
    `AnnualObservation` が envelope を落とすため `dividend_yield` から見えない。
    **間隔から推測する必要がそもそも無い。** これを通せば、裏取りの穴
    (中間期が系統的に落ちると全間隔が12か月に見える)・予想側の月数・
    `DivAnn` の名前依存が**まとめて消える**。再監査・独立レビューの両方が
    独立に同じ結論に到達した
11. `basis_check_performed` の粒度。「系列のどこかで1回比較できた」であって
    合算窓がカバーされたかではない。窓内の各期末について除数が取れたかを返すべき
12. `decision_at` の門が2箇所にしか入っていない。`_roe_lines`・JSON出力・
    `per_share` の break 検知は素通りなので、将来期末が「実績」として出る経路が残る。
    `build_financial_trend` に集約するのが筋
13. 留保が散文でしか出ていない。`ValueAvailability`/`AvailabilityBasis` のように
    構造化フィールドで持つのがこのリポジトリの既存パターン
14. FORECAST の `source_metric_type` が合成値。`_current_forecast` が選んだ
    revision の `source_metric_type` を捨てているため、FY開示直後は
    `*_next_year_forecast` 由来の値に `*_current_year_forecast` と記録される(規約1)
15. `decision_at.date()` が呼び出し側のtz依存。本番はJSTで正しいが、テストはUTC

## 2026-11-25 (21) — Hook Test が `"bash"` を直書きしていたため、Windows実機で19件落ちた

`phase-close` Step 5 をオーナー環境で実行した結果。**こちらの予測(3027 passed)は
外れた。** 実測は **19 failed / 3018 passed**。総数は一致する(19+3018 = 10+3027 =
3037)のでテストの消失はない。原因がこちらの環境と**別**だった。

19件すべて同じ:

```
args = 'bash C:\Users\...\.claude\hooks\post_edit_quality_gate.sh'
FileNotFoundError: [WinError 2] 指定されたファイルが見つかりません。
```

実機で確認した状態:

- `where.exe bash` → 見つからない
- `C:\Program Files\Git\bin\bash.exe` → 存在する
- `C:\Program Files\Git\usr\bin\bash.exe` → 存在する

Git for Windows の既定インストールは `Git\cmd`(`git.exe` のみ)を PATH へ入れ、
`bash.exe` のある `Git\bin` を入れない。**`git` は通るのに `bash` は通らない。**
テスト中の `subprocess.run(["git", "init", ...])` が成功して次の `bash` 呼び出しで
落ちているのは、この形と整合する。

### 言い過ぎた点の訂正

当初「フックは一度も動いていない」と断定したが、**これは証拠を超えていた。**
確かめられたのは「Python の `subprocess` から `bash` が解決できない」ことだけで、
Claude Code がフックをどの shell で起動するかは別である(フックのコマンドは
`$(...)` を含むので、Claude Code は何らかの shell を自力で渡しているはず)。
テストはそこを測っていない。

### 対応

6箇所の `"bash"` 直書きを `_bash_executable()` に置き換えた。PATH →
`git` の実体から `../bin/bash.exe` / `../usr/bin/bash.exe` を辿る、の順。
**パスを直書きしない**(インストール先がマシンごとに違う)。どちらでも
見つからなければ `pytest.skip` で、理由を明記して止める——
**起動できなかった事実を緑にしない。**

これは Step 3 の範囲外(テスト基盤)。`.claude/settings.json` 側のフック起動が
PATH 依存かどうかは**未確認**として繰越に積む。

### 繰越に追加

16. Claude Code がフックを起動できているかの確認。テストが通っても、それは
    テストが bash を起動できたことしか意味しない。実際にファイルを編集して
    フックの出力が出るかを見るのが直接の確認になる
17. `.claude/settings.json` のフックコマンドが `bash` を PATH 依存で呼んでいる。
    `cli_io` と同じ型(クラッシュは直っても約束は守られていない)なら、
    こちらも実体解決にすべき

## 2026-12-08 (22) — C案: 分母との基準整合を門に加え、2経路をORに戻す

3巡目のレビューで BLOCKER 2件。両者が収束した。方針を A(中核型を触って推測を
根から抜く)/ B(合算をやめる)/ C(条件1本＋OR)で検討し、オーナーが C を選択。

### BLOCKER 1: 旧基準の分子を新基準の分母で割っていた

利回りは「配当 ÷ 株価」。配当は遡及調整されないが、株価は**権利落ちで分割比だけ
下がる**。分子の決算期と株価セッションの間に権利落ち日があると比が壊れる。

3283 を `--as-of 2025-09-30` 相当で: `4420 + 5521 = 9941`(分割前)÷ 分割後の
株価 約82,000円 = **12.1%**、`notes=()`。真値は4%台。

**2巡目までは経路2(epsの段差)がこの窓を偶然ブロックしていた。** 3巡目でそれを
「過剰拒否」として外し、**不正解をテストで固定した**
(`test_an_ex_date_after_the_window_allows_summation`)。

モジュール冒頭に書いた「現在値は最新の配当と最新の株価で期をまたがないため段差を
踏まない」は、**分母側を考えていなかった。**

### BLOCKER 2: 不等号が自分の観測と矛盾していた

`ends[0] < d <= ends[-1]` は「期末 P の分子は P >= d なら新基準」を暗黙に置く。
一方、同じファイルに自分でこう書いている:

> 配当の段差は eps 基準の遷移先と同じ期か、その**1期あと**にある。3283: eps基準は
> 2024-11-30 → 2025-05-31、配当は 4420 → **5521** → 1830

**イベントが起きた期の分配金は旧基準のまま宣言される**ということである。よって
権利落ち日は `2024-11-30 < d <= 2025-05-31` にある。ところが3巡目のテストは
`date(2025, 6, 2)` ——**期末より後**に置いていた。**門が正しく見える日付を選んで
いた。** 同じファイルの観測を読めば、ありえない置き方である。

正しい日付で通すと、窓末尾 2025-11-30 で `5521 + 1830 = 7351`(約8.98%)が
`notes=()` で出る。**1巡目 BLOCKER の数字そのもの、今回は留保ゼロで。**

### 導き直した条件

観測から素直に導ける。期 P が新基準になるのは、**P の1つ前の期末より前に権利落ち
日がある**ときだけ。したがって:

- 合算区間の内側: `window_start < d <= latest` なら合算しない
- 分子と分母: 分子の最も古い期が新基準になってから株価セッションまでに権利落ち日が
  あれば**数字を出さない**(`_basis_conflicts_with_price`)

3283の3つの窓すべてで正解になる。**現在の 4.36% は残る**(`window_start=2025-05-31`
以前に権利落ち日があるため)。「曖昧さを padding で畳む」と考えたときは
4.36% を失う計算だったが、観測から導けば padding は不要だった。

### 経路の置換をORへ戻した

経路1(権利落ち日)の事象集合は**経路2より狭い**。`raw_adj_factor not in (None, 1.0)`
で絞られるので `ExRT` だけの日や `AdjFactor` 取得不可の日は落ち、価格調整を伴わない
公募増資は原理的に現れない(`per_share.py` 自身が不連続の原因に「増資」を挙げて
いる)。3巡目は経路2を**置換**していたため、経路1が見えない事象を「無かった」と
読んでいた。`per_share.py` の「2経路の OR」は**どちらかが拒否すれば拒否**である。

観測範囲が合算区間を覆わない場合も拒否する(`known_from` より前は UNKNOWN)。

### ほかに閉じたもの

- **予想側の月数**(3巡とも「修正が実績側にしか入っていない」と指摘された3回目)。
  合算が成立したときだけ期の長さとして使い、それ以外は `None` にして無印の
  「予想」に落とす。年額Fieldも観測で12か月が裏付かなければ `None`。
- **`annual_by_definition` で観測が取れないとき `months_covered=12` を主張していた。**
  同じファイルの契約(「確認できなければNone。12と仮定しない」)を別の分岐が
  破っていた。期ごとFieldの経路に揃えて落とす。基本fixtureは年次2期に変更。
- **降格理由の断定**。観測できたのは期末の**間隔**で決算期の長さではない。
- **`_empty` が拒否理由を落としていた。** figures が空になると総称メッセージで
  上書きされ、権利落ち日で実績を拒否した理由が消えた。`trailing_unknown_reason`
  を型付きで追加し、`_empty` にも通す。**「理由が消える」はこのモジュールで
  繰り返している型。**

### テスト

- `test_a_single_period_window_does_not_claim_a_summation_was_blocked` は SHARE +
  `dividend_per_share_annual` を渡しており `annual_by_definition` で**門に到達する
  前に return** していた。修正前でも緑。偶然で通るテストの**9本目**で、今回は
  **修正直後に自分で書いたもの**。12か月決算のREIT系fixtureに差し替えた。
- 予想側の月数、観測範囲不足、権利落ち日の前後、`months_covered` の値に回帰を追加。
- **1画面の最悪構成テストがキメラだった。** `operating_profit` だけの trend を
  渡していたため `_roe_lines` が1行(「ROE 取得不可」)になり、本番の**最新+推移の
  2行**を数えていなかった。`PERCENTILE_INDICATORS` も本番3本に対し2本だった。
  両方直すと **25行で上限24を超えた。** 前回「23行、余裕1行」は誤り。
  またぎ注記を2行→1行に畳んで **24行=上限ちょうど、余裕0**。
- **行幅を文字数からセル数に変更。** `len()` では全角が1と数えられ、全角80文字の
  注記(約160セル)が「80文字」として通っていた。ラベル列で一度直した混同が
  ガード側に残っていた。

### 繰越に追加

18. **`MAX_LINES_PER_ENTRY = 24` はこちらの操作的定義**で、方針書の「1画面」には
    数値が無い。最悪構成が上限ちょうどなので、次に1行増えた時点で破れる。
    24が妥当かはオーナーの判断事項
19. `DECISIONS.md` が1.3MBに達し、検索ツールを持たないレビュアーが節を参照できない
    (3巡目の監査で実測。運用上の制約)

3031 passed。`test_post_edit_quality_gate_hook.py` の10件はこのコンテナの `.venv`
欠如によるもので、オーナー環境では 3037 passed(2026-11-25実測、本変更前)。
