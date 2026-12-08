"""配当利回り(現在値のみ)。

方針書 Step 3 の出力項目のうち、**どのEndpointにも存在しない唯一の指標**。
`/equities/valuation` の11項目にも含まれないので、出すなら必ず導出になる
(`JQUANTS_V2_STEP3_SOURCE_ONBOARDING.md` §10)。

## 分子は「1年分」でなければならない

Providerの実績Fieldは期ごとの値である。`DivAnn`(一株当たり配当)は年次決算の
Fieldなので1年分が入るが、`DivUnit`(1口当たり分配金)は**その決算期の分**であり、
半期決算のREITでは半年分しか入らない。

これを同じ「実績」ラベルで株価に割ると、**半期REITの利回りが約半分に見える。**
実例: 3283(日本プロロジスリート、5月期/11月期)は `1716 / 81900 = 2.10%` と
出ていたが、市場が語る水準は4%台である(2026-11-24に実データで確認)。
**取得できている値を、取得できていない値のように見せていた**わけではなく、
別の量を同じ名前で見せていた。後者のほうが気づきにくい。

### ×2しない

半期を倍にするのは、取得できない値を計算で埋める行為(ルートCLAUDE.md 規約3)。
J-REITのDPUは物件売却益で期ごとに凸凹し、決算期数も銘柄で一律とは限らない。
代わりに**開示済みの連続する期を合算する。** これは実績の足し算であって推測ではない。

### 合算は期をまたぐので、段差を踏む

「現在値は分割の段差を踏まない」という当初の論拠は、**1点だけを採る限り**成り立つ。
合算は複数期にまたがるので成り立たない。一株当たり配当は**開示時点のままで
遡及調整されない**(公式明記)ため、合算する期の間に分割・併合があれば和は無意味になる。

そこで合算には門を2つ置く:

1. **期がちょうど12か月をタイル状に覆うこと。** 期末日の間隔が一定で、
   その間隔 × 期数 = 12か月であることを確認する。隙間・重複があれば合算しない。
2. **合算する期の間に基準の不連続がないこと。** `lib/screener/per_share.py` が
   EPS・BPSで検知した不連続の期末を受け取り、窓の内側に落ちていれば合算しない。
   REITでEPSの除数は口数なので、DPUと除数を共有する。ただし
   **これは観測された不連続の利用であって、分割があったという断定ではない。**

どちらかが通らなければ `TRAILING_PERIOD` として**期の長さを明示して1期分だけ出す。**
年換算は人間に残す。空欄にも0にもしない。

## 予想と実績を両方出し、どちらかを黙って選ばない

市場慣行の「配当利回り」は**予想**配当ベースだが、実績ベースも成り立つ。
片方が無いときにもう片方へ暗黙に落とすと、**同じ名前で別の量を出すことになる。**
そこで両方を基準ラベル付きで並べ、無いものは無いと言う。

なおREITでは当期予想スロット(`FDivUnit`)が常に
`TARGET_YEAR_ALREADY_REPORTED` で閉じ、翌期予想がどのFieldに入るかは未確認である
(`lib/fundamentals/normalize.py` の `distribution_per_unit` 注記)。
したがってREITの予想利回りは現状出ない。これはSource側の未確認事項であり、
`NxFDivUnit` 等を**推測でmappingして埋めてはならない。**

## REITの分配金は利益分配金のみで、利益超過分配金が入っていない

2026-11-24に2979(SOSiLA物流リート)で発覚。2026-05期の `DivUnit` は 2,381円だが、
市場が使う1口分配金は 2,708円。差327円は**利益超過分配金**である。

検算: 当期純利益 1,732百万円 ÷ 発行済 727,500口 = 2,381円 = `DivUnit` ぴったり。
つまり `DivUnit` は当期純利益の分配分だけを表す。8967では `DivUnit` が市場値と
完全一致する(2,365 / 2,150 / 5,578)ので、**利益超過分配金を出す銘柄でだけ**
起きる系統的な過小評価であり、利回りは0.3ポイント程度低く出る。

利益超過分配金がどのFieldに入るかは**未確認**。`NxFDivUnit` と同じで、名前を
推測して mapping してはならない。それまでは出力に基準を明示するに留める。

## 銘柄種別でFieldを決め打ちする

- 株式 → `dividend_per_share_annual`(一株当たり配当)
- REIT → `distribution_per_unit`(1口当たり分配金)

**nullを見てから切り替えない。** 理由は `lib/screener/instrument.py` のとおり。
REITで `dividend_per_share_annual` が空(89510: 0/27)なのは取得失敗ではなく、
REITがその概念で開示していないためである。逆も同じ(7203: `DivUnit` 0/41)。

`InstrumentKind.OTHER`(ETF・優先出資証券)と `UNKNOWN` では、どのFieldが適切か
確認していないので**何も出さない**。推測で読まない。
"""

from __future__ import annotations

import logging
from calendar import monthrange
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum

from lib.screener.financial_trend import FinancialTrend
from lib.screener.forecast_revisions import ForecastRevisionSeries, metric_family
from lib.screener.instrument import InstrumentKind

logger = logging.getLogger(__name__)

TRAILING_MONTHS = 12
"""実績利回りの分子が覆うべき月数。"""

_ANNUAL_BY_FIELD_DEFINITION = frozenset({"dividend_per_share_annual"})
"""Field定義そのものが年額である指標族。

`DivAnn`/`FDivAnn` は「年間配当」を表すFieldなので、1期分でも12か月を覆う。
`DivUnit` はそうではない。**族名を見て決め、値の大きさから推測しない。**
"""


class DividendBasis(StrEnum):
    """利回りの分子が何か。**同じ指標の3つの測定値ではなく、別の量である。**"""

    FORECAST = "FORECAST"
    """当期の会社予想配当。市場慣行の「配当利回り」はこちら。"""
    TRAILING_12M = "TRAILING_12M"
    """直近12か月を覆う、開示済み実績配当。1期で覆える場合も含む。"""
    TRAILING_PERIOD = "TRAILING_PERIOD"
    """1期分の実績配当。**年額ではない。** 12か月を覆えなかったときの退避先。"""


_ACTUAL_METRIC_BY_KIND: dict[InstrumentKind, str] = {
    InstrumentKind.SHARE: "dividend_per_share_annual",
    InstrumentKind.REIT: "distribution_per_unit",
}


@dataclass(frozen=True, kw_only=True)
class DividendYieldFigure:
    basis: DividendBasis
    source_metric_type: str
    """どのMetricから取った値か。基準を追えるようにする。"""
    dividend: Decimal
    yield_ratio: Decimal
    """配当 ÷ 株価。**小数**(0.0312 = 3.12%)。パーセントにしない。"""
    fiscal_period_end: date | None
    published_at: datetime | None
    period_count: int = 1
    """分子に含まれる決算期の数。"""
    months_covered: int | None = None
    """分子が覆う月数。確認できなければNone。**12と仮定しない。**"""
    components: tuple[Decimal, ...] = ()
    """合算した期ごとの値(古い順)。2期以上を足したときだけ入る。"""
    notes: tuple[str, ...] = ()
    """この分子についての留保(12か月に出来なかった理由など)。"""


@dataclass(frozen=True, kw_only=True)
class DividendHistoryPoint:
    """1決算期ぶんの実績配当。"""

    fiscal_period_end: date
    value: Decimal


@dataclass(frozen=True, kw_only=True)
class DividendYieldAssessment:
    code: str
    instrument_kind: InstrumentKind
    price: Decimal | None
    price_session: date | None
    figures: tuple[DividendYieldFigure, ...]
    unknown_reason: str | None
    """何も出せなかった理由。空欄にせず明示する(ルートCLAUDE.md)。"""
    history: tuple[DividendHistoryPoint, ...] = ()
    """実績配当の期別推移(古い順)。切り詰めは表示側の仕事。

    合算した直近2期だけでは「直近の減少が初めてか、何度目か」が分からない。
    REITではDPUの推移がROEより中心的な系列なので、全期を持ち上げる。
    """
    trailing_unknown_reason: str | None = None
    """実績が出せなかった理由。**figures が空でなくても埋まる。**

    分母と基準が合わないとき、3倍ずれた利回りを出すより出さないほうがよい。
    ただし**黙って消さない**(ルートCLAUDE.md 規約2)。
    """
    forecast_unknown_reason: str | None = None
    """予想が出せなかった理由。

    **figures が空でなくても埋まる。** 以前は `unknown_reason` が figures 全滅時
    だけ埋まり、実績だけ出たREITでは「予想が無い」事実が画面から消えていた
    (ルートCLAUDE.md 規約2に抵触。独立レビュー、2026-11-24)。
    """
    history_crosses_basis_break_after: tuple[date, ...] = ()
    """推移が基準の不連続をまたぐことが分かっている、**eps基準での遷移元**期末。

    **この位置に配当の段差があるとは言えない。** 2026-11-24の実データでは、
    配当の段差はeps基準の1期**あと**に現れた:

    - 3283: eps基準は 2024-11-30 → 2025-05-31。配当は 4420 → 5521 → 1830 で、
      約3倍の段差は 2025-05-31 → 2025-11-30 にある。
    - 8967: eps基準は 2024-07-31 → 2025-01-31。配当は 5300 → 5578 → 2150 で、
      段差は 2025-01-31 → 2025-07-31 にある。

    期中の分割では、その期のEPSは新しい口数で割られる一方、その期の分配金は
    旧い口数ベースで宣言されている——という説明が付きそうだが、**確認していない。**
    値の大きさから段差位置を当てるのは禁止(分配金は売却益で正当に3倍跳ねうる)。
    だから「またぐ」とだけ言い、「どこで」は言わない。
    """

    @property
    def forecast(self) -> DividendYieldFigure | None:
        return next((f for f in self.figures if f.basis is DividendBasis.FORECAST), None)

    @property
    def trailing(self) -> DividendYieldFigure | None:
        return next(
            (f for f in self.figures if f.basis in (DividendBasis.TRAILING_12M, DividendBasis.TRAILING_PERIOD)),
            None,
        )


def _is_month_end(value: date) -> bool:
    return value.day == monthrange(value.year, value.month)[1]


def _month_span(earlier: date, later: date) -> int | None:
    """期末日どうしの間隔を月で返す。対応が取れなければNone。

    期末は月末であることが多い(5/31と11/30)。日数で比べると同じ「半年」が
    182日とも184日とも出るので月で数える。月末どうし、または同じ日どうしの
    ときだけ意味を認め、**それ以外は不明として扱う(近い方へ丸めない)。**
    """
    months = (later.year - earlier.year) * 12 + (later.month - earlier.month)
    if months <= 0:
        return None
    if _is_month_end(earlier) and _is_month_end(later):
        return months
    if earlier.day == later.day:
        return months
    return None


def _months_before(value: date, months: int) -> date:
    total = value.year * 12 + (value.month - 1) - months
    year, month_index = divmod(total, 12)
    month = month_index + 1
    if _is_month_end(value):
        return date(year, month, monthrange(year, month)[1])
    return date(year, month, min(value.day, monthrange(year, month)[1]))


def _actual_by_period(
    trend: FinancialTrend,
    metric_type: str,
    *,
    decision_at: datetime,
) -> dict[date, tuple[Decimal, datetime | None]]:
    """決算期末 → (値, 開示時刻)。

    `build_financial_trend` が既にPITで絞り、Versionも最新を採っている。
    同じ指標が会計基準ごとに複数seriesへ分かれるので、同じ期末が重なったときは
    **開示が新しい方**を採る(基準をまたいで値を合成しない。1点を選ぶだけ)。

    ## 終わっていない決算期の「実績」を受け取らない

    `ActualOrForecast` は Field 名だけで決まる(`lib/fundamentals/normalize.py`:
    `DivUnit` は無条件に ACTUAL)。実績seriesから予想行を排除しているのは
    `period_type is PeriodType.FY` の判定だけで、これは開示の `CurPerType` であって
    「その期が終わっている」証拠ではない。`*ForecastRevision` 系 DocType の
    `CurPerType`/`CurPerEn` は**未検証**(normalize.py の注記)なので、将来の期末を
    持つ行が実績として入り込む経路が開いている。

    そこで**期末が判定時点を過ぎていること**を条件に加える。終わっていない期に
    実績は存在しないので、これは新しい仮定を置かずに閉じられる(PIT監査、2026-11-24)。
    """
    as_of = decision_at.date()
    out: dict[date, tuple[Decimal, datetime | None]] = {}
    for series in trend.trends:
        if series.metric_type != metric_type:
            continue
        for obs in series.observations:
            if obs.value is None or obs.fiscal_period_end is None:
                continue
            if obs.fiscal_period_end > as_of:
                logger.warning(
                    "screener: %s %s の期末 %s が判定時点 %s より後のため実績として扱わない",
                    trend.code,
                    metric_type,
                    obs.fiscal_period_end.isoformat(),
                    as_of.isoformat(),
                )
                continue
            existing = out.get(obs.fiscal_period_end)
            if existing is None:
                out[obs.fiscal_period_end] = (obs.value, obs.published_at)
                continue
            if obs.published_at is not None and (existing[1] is None or obs.published_at > existing[1]):
                out[obs.fiscal_period_end] = (obs.value, obs.published_at)
    return out


def _build_history(
    by_period: Mapping[date, tuple[Decimal, datetime | None]],
) -> tuple[DividendHistoryPoint, ...]:
    return tuple(DividendHistoryPoint(fiscal_period_end=end, value=by_period[end][0]) for end in sorted(by_period))


def _breaks_inside_history(
    history: Sequence[DividendHistoryPoint],
    basis_break_period_ends: frozenset[date],
) -> tuple[date, ...]:
    """推移の内側に入る不連続の、eps基準での遷移元期末。

    先頭の点より前の不連続は、比較対象が系列の外にあるので報告しない。
    """
    ends = [p.fiscal_period_end for p in history]
    return tuple(previous for previous, end in zip(ends[:-1], ends[1:], strict=True) if end in basis_break_period_ends)


@dataclass(frozen=True, kw_only=True)
class _Trailing:
    annualized: bool
    """12か月を覆えたか。**`notes` の有無で代用してはならない。**

    `notes` は「12か月でない理由」と「12か月だが付いている留保」の両方を運ぶ。
    一緒にすると、基準未検査の留保が付いただけで `TRAILING_PERIOD` に落ちる。
    """
    total: Decimal
    components: tuple[Decimal, ...]
    period_ends: tuple[date, ...]
    months_covered: int | None
    published_at: datetime | None
    notes: tuple[str, ...]


def _observed_period_months(all_ends: Sequence[date]) -> int | None:
    """観測された決算期の長さ(月)。確認できなければNone。**12と仮定しない。**

    `DivAnn` を「Field名が年間配当だから12か月」と扱うのは、名前からの推測である
    (独立レビュー、2026-11-24)。このリポジトリは半期決算REITの開示を
    `PeriodType.FY` として通している実例を自分で持っており、「FY=12か月」は
    成り立たない。`OpP` の綴り推測と同じ型なので、**観測で裏を取る。**
    """
    if len(all_ends) < 2:
        return None
    return _month_span(all_ends[-2], all_ends[-1])


def _summed(
    by_period: Mapping[date, tuple[Decimal, datetime | None]],
    ends: Sequence[date],
    *,
    notes: tuple[str, ...],
) -> _Trailing:
    """合算が成立したときの返り値。経路1と経路2で共通。"""
    components = tuple(by_period[end][0] for end in ends)
    published = [at for at in (by_period[end][1] for end in ends) if at is not None]
    return _Trailing(
        annualized=True,
        total=sum(components, Decimal(0)),
        components=components if len(components) > 1 else (),
        period_ends=tuple(ends),
        months_covered=TRAILING_MONTHS,
        published_at=max(published) if published else None,
        notes=notes,
    )


def _basis_conflicts_with_price(
    *,
    corporate_action_dates: Sequence[date],
    corporate_actions_known_from: date | None,
    new_basis_from: date | None,
    price_session: date | None,
) -> tuple[str, ...]:
    """分子が分母と別の基準に乗る恐れを返す(無ければ空)。

    ## なぜ必要か

    利回りは「配当 ÷ 株価」。配当は**遡及調整されない**が、株価は
    **権利落ちで分割比だけ下がる**。したがって分子の決算期と株価セッションの間に
    権利落ち日があると、**旧基準の分子を新基準の分母で割る。**

    3283 を `--as-of 2025-09-30` 相当で動かすと `4420 + 5521 = 9941`(分割前)を
    分割後の株価 約82,000円で割り、**12.1%** を留保なしで出していた(真値は4%台)。
    モジュール冒頭に書いた「現在値は最新の配当と最新の株価で期をまたがないため
    段差を踏まない」は、**分母側を考えていなかった**(PIT監査3巡目、2026-11-25)。

    2巡目までは経路2(epsの段差)がこの窓を偶然ブロックしていた。3巡目でそれを
    「過剰拒否」として外し、**不正解をテストで固定してしまった。**

    ## どこから新基準か

    自分で記録した観測に従う: **イベントが起きた期の分配金は旧基準のまま
    宣言される**(3283: eps基準は 2024-11-30→2025-05-31、配当は 4420 → 5521 →
    1830 で、5521 が旧基準)。よって期 P が新基準になるのは、P の**1つ前の期末**
    より前に権利落ち日があるときだけ。`new_basis_from` にその期末を渡す。

    `new_basis_from` が分からない(前の期が見えない)ときは、権利落ち日が1件でも
    あれば安全を確認できない。**イベントが無いことを安全の根拠にしない。**
    """
    reasons: list[str] = []
    if price_session is None:
        return ()

    # 観測範囲が足りているか。`known_from` より前は UNKNOWN であり、
    # 「イベントが無かった」ではない(`per_share.py` の明文)。
    if corporate_actions_known_from is not None and new_basis_from is not None and new_basis_from < corporate_actions_known_from:
        reasons.append(
            f"権利落ち日の観測が {corporate_actions_known_from.isoformat()} 以降のみで、"
            f"{new_basis_from.isoformat()} 以降に基準が変わっていないか確認できない"
        )

    conflicting = [d for d in corporate_action_dates if (new_basis_from is None or new_basis_from < d) and d <= price_session]
    if conflicting:
        joined = ", ".join(d.isoformat() for d in conflicting)
        reasons.append(f"分子の決算期と株価({price_session.isoformat()})の間に権利落ち日があるため算出しない({joined})")
    return tuple(reasons)


def _build_trailing(
    by_period: Mapping[date, tuple[Decimal, datetime | None]],
    *,
    basis_break_period_ends: frozenset[date],
    corporate_action_dates: Sequence[date] = (),
    corporate_actions_known_from: date | None = None,
    price_session: date | None = None,
    annual_by_definition: bool,
    basis_check_performed: bool,
) -> tuple[_Trailing | None, tuple[str, ...]]:
    """直近12か月を覆う実績配当。

    返り値は `(figure, 算出しない理由)`。覆えないときは1期分に落とし、
    **分母と基準が合わないときは数字を出さない**(理由だけ返す)。
    3倍ずれた利回りを出すより、出さないほうがよい(規約: 取得不可は取得不可のまま)。

    合算できない理由は**捨てずに持ち上げる。** 「なぜ年額でないのか」が
    表示に出なければ、読み手は半期の値を年額として読む。
    """
    if not by_period:
        return (None, ())

    latest = max(by_period)
    all_ends = sorted(by_period)
    observed = _observed_period_months(all_ends)
    previous_end = all_ends[-2] if len(all_ends) >= 2 else None

    def _priced(new_basis_from: date | None) -> tuple[str, ...]:
        return _basis_conflicts_with_price(
            corporate_action_dates=corporate_action_dates,
            corporate_actions_known_from=corporate_actions_known_from,
            new_basis_from=new_basis_from,
            price_session=price_session,
        )

    def _one_period(months: int | None, reason: str) -> tuple[_Trailing | None, tuple[str, ...]]:
        """1期分だけ返す。分母と基準が合わなければ数字を出さない。

        `months` は**分子が覆う月数**であって「最後に見えた2期末の間隔」ではない。
        期の長さを信用しないと判定した経路では **None を渡す**(独立レビュー・PIT
        再監査、2026-11-25。両者が独立に同じ指摘をした)。

        信用しない値を入れていたため、穴があるケースで
        `basis=TRAILING_PERIOD, months_covered=12` となり、表示が
        `実績12か月 2.10% (1716円)` ——**最初に直した欠陥の症状そのもの**が
        enumから月数ラベルへ移っていた。回帰テストが `months_covered` を
        assertしていなかったので捕まらなかった。
        """
        conflicts = _priced(previous_end)
        if conflicts:
            return (None, conflicts)
        value, published_at = by_period[latest]
        return (
            _Trailing(
                annualized=False,
                total=value,
                components=(),
                period_ends=(latest,),
                months_covered=months,
                published_at=published_at,
                notes=(reason,),
            ),
            (),
        )

    if annual_by_definition:
        # `DivAnn` は「年間配当」を表すFieldなので1期で12か月を覆う——が、それは
        # Field名からの読みである。**観測された期の長さと矛盾したら受け取らない。**
        if observed is None:
            # 観測が取れないときに**Field名の前提へ戻らない。** 同じファイルの契約
            # (`months_covered`: 確認できなければNone、12と仮定しない)と、期ごと
            # Fieldの経路(1期しか可視でないなら落とす)に揃える。留保付きで12を
            # 主張するのは、契約を別の分岐で破ることだった(独立レビュー3巡目)。
            return _one_period(None, "年額Fieldだが決算期の長さを観測で裏付けられていない")
        if observed != TRAILING_MONTHS:
            # 断定しない。観測できたのは**期末の間隔**で、決算期の長さそのものでは
            # ない(履歴に欠落があれば間隔は長く出る)。
            return _one_period(None, f"年額Fieldだが直近の期末間隔が{observed}か月で、12か月を覆うか確認できない")
        conflicts = _priced(previous_end)
        if conflicts:
            return (None, conflicts)
        value, published_at = by_period[latest]
        return (
            _Trailing(
                annualized=True,
                total=value,
                components=(),
                period_ends=(latest,),
                months_covered=TRAILING_MONTHS,
                published_at=published_at,
                notes=(),
            ),
            (),
        )

    # 期ごとのField(`DivUnit`)では、期の長さを**観測された期末の間隔から**決める。
    # 窓の中に1期しか無いことを「その1期が12か月」の根拠にしてはならない。
    # **他の期が見えないことは、その期が長いことの証拠ではない。**
    if len(all_ends) < 2:
        return _one_period(None, "決算期が1つしか可視でないため期の長さを確認できない")
    period_months = observed
    if period_months is None:
        return _one_period(None, "直近2期の期末の間隔を月で数えられない")

    window_start = _months_before(latest, TRAILING_MONTHS)
    ends = sorted(end for end in by_period if window_start < end <= latest)

    # 窓の中が1期だけなら、その期が12か月あるという主張になる。直前の間隔でも
    # 裏が取れなければ受け取らない。**可視な期に穴があると、半期の値が
    # `TRAILING_12M` を名乗る**(半期REITで中間期が落ちると間隔が12か月に見え、
    # 12×1=12 でタイルの門も通ってしまう)。落ちる経路は実在する:
    # `DiscTime` 欠落で `market_public_at` が None になった版は可視性判定で丸ごと
    # 落ち、値が空の期も `financial_trend` で除かれ、どちらも**期末ごと消える**。
    if len(ends) == 1:
        if len(all_ends) < 3:
            return _one_period(None, "窓の中が1期で、期の長さを裏付ける前の期が無い")
        corroboration = _month_span(all_ends[-3], all_ends[-2])
        if corroboration != period_months:
            return _one_period(
                None,
                f"窓の中が1期で、直前の間隔({corroboration}か月)と一致しないため期の長さを信用しない",
            )

    if period_months * len(ends) != TRAILING_MONTHS:
        return _one_period(
            period_months,
            f"開示済みの期が12か月を覆わないため合算しない({period_months}か月 × {len(ends)}期)",
        )

    boundaries = (window_start, *ends[:-1])
    spans = [_month_span(start, end) for start, end in zip(boundaries, ends, strict=True)]
    if any(span != period_months for span in spans):
        return _one_period(period_months, f"決算期の長さが揃わないため合算しない(間隔={spans}か月)")

    # ## 合算区間の内側で基準が切り替わっていないこと —— 2経路の OR
    #
    # 経路1(権利落ち日)は `per_share.py` が「推測を含まない一次情報」と呼ぶが、
    # **事象集合は経路2より狭い。** `raw_adj_factor not in (None, 1.0)` で絞られる
    # ので `ExRT` だけの日や `AdjFactor` 取得不可の日は落ち、価格調整を伴わない
    # 公募増資は原理的に現れない(`per_share.py` 自身が不連続の原因に「増資」を
    # 挙げている)。3巡目はここで経路2を**置換**していたため、経路1が見えない
    # 事象を「無かった」と読んでいた(両レビューが独立に指摘、2026-11-25)。
    # `per_share.py` の「2経路の OR」は**どちらかが拒否すれば拒否**である。
    #
    # 経路1: 自分で記録した観測に従い、イベントが起きた期の分子は旧基準。よって
    # 合算する全期が新基準なのは、権利落ち日が `window_start` 以前のときだけ。
    straddling = [d for d in corporate_action_dates if window_start < d <= latest]
    if straddling:
        joined = ", ".join(d.isoformat() for d in straddling)
        return _one_period(period_months, f"合算区間に権利落ち日があるため合算しない({joined})")

    # 経路2: 除数の段差。配当側の段差は eps 基準の遷移先と同じ期か1期あとに
    # あるので、窓の**どの期末**に当たっても合算しない(先頭を外してはならない)。
    crossed = [end for end in ends if end in basis_break_period_ends] if len(ends) > 1 else []
    if crossed:
        joined = ", ".join(end.isoformat() for end in crossed)
        # **断定しない。** 配当側の段差がどの期かは確認できていないので、
        # 「不連続がある」ではなく「またぐ可能性がある」。
        return _one_period(
            period_months,
            f"合算区間が1口/1株当たり基準の不連続をまたぐ可能性があるため合算しない({joined})",
        )

    # 分子の最も古い期が新基準になってから、株価セッションまでに基準が
    # 変わっていないこと。ここが抜けていて12.1%を出していた。
    conflicts = _priced(window_start)
    if conflicts:
        return (None, conflicts)

    # **不連続が「無かった」のではなく「検査できなかった」場合を黙らせない。**
    # Lab CLAUDE.md:「Unknownは0ではない。Unknownはfalseでもない」
    #
    # なお現在のフラグは「epsかbpsが系列のどこかで1回比較できた」であって
    # **合算窓がカバーされたか**ではない。粒度は繰越(DECISIONS.md)。
    reservation = () if basis_check_performed else ("1口/1株当たり基準の不連続を検査できていない(除数が取れず未検査)",)
    return (_summed(by_period, ends, notes=reservation), ())


def _current_forecast(
    forecast_series: Sequence[ForecastRevisionSeries],
    family: str,
    *,
    decision_at: datetime,
) -> tuple[Decimal, date | None, datetime | None] | None:
    """当期の会社予想配当。

    対象決算期が判定時点以降で最も近いseriesを選び、その中で**数値が入っている
    最後の改定**を採る。年度確定で枠が空になった後も、最後の有効値が残る。
    """
    as_of = decision_at.date()
    candidates = [
        s
        for s in forecast_series
        if s.metric_family == family and s.target_fiscal_year_end is not None and s.target_fiscal_year_end >= as_of
    ]
    if not candidates:
        return None
    series = min(candidates, key=lambda s: s.target_fiscal_year_end or date.max)
    for revision in reversed(series.revisions):
        if revision.value is not None:
            return (revision.value, series.target_fiscal_year_end, revision.published_at)
    return None


def _forecast_absence_reason(
    forecast_series: Sequence[ForecastRevisionSeries],
    family: str,
    *,
    decision_at: datetime,
) -> str:
    """予想が出せなかった理由。空欄にせず明示する(ルートCLAUDE.md 規約2)。"""
    same_family = [s for s in forecast_series if s.metric_family == family]
    if not same_family:
        return f"{family} の予想seriesが無い"
    as_of = decision_at.date()
    future = [s for s in same_family if s.target_fiscal_year_end is not None and s.target_fiscal_year_end >= as_of]
    if not future:
        return f"{family} の予想は判定時点以降を対象とするものが無い"
    reasons = sorted({r.unknown_reason.value for s in future for r in s.revisions if r.value is None and r.unknown_reason})
    if reasons:
        return f"{family} の予想に数値が無い({', '.join(reasons)})"
    return f"{family} の予想に数値が無い"


def _to_decimal_price(price: Decimal | float | None) -> Decimal | None:
    """株価をDecimalにする。**`str()` を経由することが必須。**

    株価パイプラインは意図的にfloatである(`lib/pretrade_risk/liquidity.py`:
    「判定ではなくスクリーニングなのでDecimalの厳密contextではなくfloatを用いる」)。
    一方、配当は開示文字列由来なのでDecimalで保持している。利回りは両者をまたぐ。

    `Decimal(0.1)` は `Decimal('0.1000000000000000055511151231257827...')` になる。
    `Decimal(str(0.1))` は `Decimal('0.1')`。**後者でなければ、2進浮動小数の展開を
    そのまま利回りに持ち込む。** 「簡潔にする」つもりで `str()` を外さないこと。
    """
    if price is None:
        return None
    if isinstance(price, Decimal):
        return price
    return Decimal(str(price))


def assess_dividend_yield(
    *,
    code: str,
    instrument_kind: InstrumentKind,
    price: Decimal | float | None,
    price_session: date | None,
    actual_trend: FinancialTrend,
    forecast_series: Sequence[ForecastRevisionSeries] = (),
    decision_at: datetime,
    basis_break_period_ends: frozenset[date] = frozenset(),
    corporate_action_dates: Sequence[date] = (),
    corporate_actions_known_from: date | None = None,
    basis_check_performed: bool = False,
) -> DividendYieldAssessment:
    """配当利回りの現在値を、基準ラベル付きで出す。

    `basis_break_period_ends` は `lib/screener/per_share.py` が検知した不連続の
    遷移先期末。渡さなければ合算の門が1つ(期のタイル)だけになるので、
    **呼び出し側は渡すこと。**

    株価が無い、配当が無い、銘柄種別が対象外——いずれも `figures` を空にして
    `unknown_reason` を埋める。**0や空欄にしない。**
    """

    resolved_price = _to_decimal_price(price)

    def _empty(
        reason: str,
        history: tuple[DividendHistoryPoint, ...] = (),
        crosses: tuple[date, ...] = (),
        *,
        trailing_reason: str | None = None,
        forecast_reason: str | None = None,
    ) -> DividendYieldAssessment:
        """何も出せなかったとき。**個別の理由を落とさない。**

        figures が空になると総称メッセージで上書きしていたため、権利落ち日で
        実績を拒否した理由が消えていた(2026-12-08)。「理由が消える」は
        このモジュールで繰り返している型なので、両方を型付きで持ち上げる。
        """
        return DividendYieldAssessment(
            code=code,
            instrument_kind=instrument_kind,
            price=resolved_price,
            price_session=price_session,
            figures=(),
            unknown_reason=reason,
            trailing_unknown_reason=trailing_reason,
            forecast_unknown_reason=forecast_reason,
            history=history,
            history_crosses_basis_break_after=crosses,
        )

    metric_type = _ACTUAL_METRIC_BY_KIND.get(instrument_kind)
    if metric_type is None:
        return _empty(f"InstrumentKind={instrument_kind.value} ではどの配当Fieldが適切か確認していないため算出しない")

    # 推移は株価に依らない。**利回りが出せなくても推移は出す。**
    by_period = _actual_by_period(actual_trend, metric_type, decision_at=decision_at)
    history = _build_history(by_period)
    crosses = _breaks_inside_history(history, basis_break_period_ends)

    if resolved_price is None:
        return _empty("株価が取得できないため算出できない", history, crosses)
    if resolved_price <= 0:
        return _empty(f"株価が正の値でないため算出できない(price={resolved_price})", history, crosses)

    family = metric_family(metric_type)
    figures: list[DividendYieldFigure] = []

    # 実績を先に組む。**予想の月数が実績の判定に依存する**ため(下の注記)。
    # 表示順は `figures` の並びで決まるので、予想を先に append する。
    trailing, trailing_refusals = _build_trailing(
        by_period,
        basis_break_period_ends=basis_break_period_ends,
        corporate_action_dates=corporate_action_dates,
        corporate_actions_known_from=corporate_actions_known_from,
        price_session=price_session,
        annual_by_definition=family in _ANNUAL_BY_FIELD_DEFINITION,
        basis_check_performed=basis_check_performed,
    )
    trailing_unknown_reason = " / ".join(trailing_refusals) if trailing_refusals else None

    # 予想の分子も**期ごと**である。`FDivUnit` は当期(REITでは6か月)の予想なので、
    # 無印で「予想 X%」と出すと、実績側で直した欠陥が予想列に残る。
    #
    # ただし**実績側で「信用しない」と決めた値を予想側で使ってはならない。**
    # 3巡のレビューで「修正が実績側にしか入っていない」を3回指摘された。
    # `_observed_period_months` は裏取りなしの「最後に見えた2期末の間隔」なので、
    # **合算が成立したとき**(= タイルと裏取りと基準の門を全部通ったとき)だけ
    # 期の長さとして使う。それ以外は None にして、表示は無印の「予想」に落とす。
    observed_months = _observed_period_months(sorted(by_period))
    trailing_is_annualized = trailing is not None and trailing.annualized
    if family in _ANNUAL_BY_FIELD_DEFINITION:
        forecast_months = TRAILING_MONTHS if observed_months == TRAILING_MONTHS else None
    elif trailing_is_annualized:
        forecast_months = observed_months
    else:
        forecast_months = None

    forecast = _current_forecast(forecast_series, family, decision_at=decision_at)
    forecast_unknown_reason: str | None = None
    if forecast is not None:
        value, period_end, published_at = forecast
        figures.append(
            DividendYieldFigure(
                basis=DividendBasis.FORECAST,
                source_metric_type=f"{family}_current_year_forecast",
                dividend=value,
                yield_ratio=value / resolved_price,
                fiscal_period_end=period_end,
                published_at=published_at,
                months_covered=forecast_months,
            )
        )
    else:
        forecast_unknown_reason = _forecast_absence_reason(forecast_series, family, decision_at=decision_at)

    if trailing is not None:
        figures.append(
            DividendYieldFigure(
                basis=DividendBasis.TRAILING_12M if trailing.annualized else DividendBasis.TRAILING_PERIOD,
                source_metric_type=metric_type,
                dividend=trailing.total,
                yield_ratio=trailing.total / resolved_price,
                fiscal_period_end=trailing.period_ends[-1],
                published_at=trailing.published_at,
                period_count=len(trailing.period_ends),
                months_covered=trailing.months_covered,
                components=trailing.components,
                notes=trailing.notes,
            )
        )

    if not figures:
        detail = " / ".join(r for r in (trailing_unknown_reason, forecast_unknown_reason) if r)
        return _empty(
            detail or f"{metric_type} の予想・実績いずれも判定時点で可視でない",
            history,
            crosses,
            trailing_reason=trailing_unknown_reason,
            forecast_reason=forecast_unknown_reason,
        )

    logger.info("screener: %s dividend yield from %d basis/bases", code, len(figures))
    return DividendYieldAssessment(
        code=code,
        instrument_kind=instrument_kind,
        price=resolved_price,
        price_session=price_session,
        figures=tuple(figures),
        unknown_reason=None,
        forecast_unknown_reason=forecast_unknown_reason,
        trailing_unknown_reason=trailing_unknown_reason,
        history=history,
        history_crosses_basis_break_after=crosses,
    )
