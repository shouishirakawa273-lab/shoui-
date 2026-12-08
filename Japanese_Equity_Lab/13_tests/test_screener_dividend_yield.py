"""配当利回り(現在値)のテスト。実APIには接続しない。

配当値は2026-11-24の実観測に合わせた形(7203は`DivAnn`が入り`DivUnit`が空、
89510は逆)。要点は**予想と実績を混ぜないこと**と、**取得不可を0や空欄にしない**
こと。
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from lib.evidence.model import AvailabilitySemantics
from lib.screener.dividend_yield import DividendBasis, assess_dividend_yield
from lib.screener.financial_trend import AnnualObservation, FinancialTrend, MetricTrend
from lib.screener.forecast_revisions import (
    ForecastRevision,
    ForecastRevisionSeries,
    RevisionDirection,
    RevisionUnknownReason,
)
from lib.screener.instrument import InstrumentKind

DECISION_AT = datetime(2026, 11, 24, 15, 30, tzinfo=UTC)
PRICE = Decimal("3050")


def _trend(code: str, rows: list[tuple[str, date, str]]) -> FinancialTrend:
    trends = [
        MetricTrend(
            metric_type=metric_type,
            accounting_standard="IFRS",
            series_id=f"{code}|{metric_type}",
            observations=(
                AnnualObservation(
                    fiscal_period_end=period_end,
                    value=Decimal(value),
                    published_at=DECISION_AT,
                    source_version_id=f"V_{metric_type}_{period_end}",
                    superseded_count=0,
                ),
            ),
        )
        for metric_type, period_end, value in rows
    ]
    return FinancialTrend(
        code=code,
        decision_at=DECISION_AT,
        availability_semantics=AvailabilitySemantics.MARKET_PUBLIC_AT,
        trends=tuple(trends),
        unmapped_metrics=(),
    )


def _forecast_series(family: str, target: date, value: str | None) -> ForecastRevisionSeries:
    return ForecastRevisionSeries(
        metric_family=family,
        target_fiscal_year_end=target,
        decision_at=DECISION_AT,
        availability_semantics=AvailabilitySemantics.MARKET_PUBLIC_AT,
        revisions=(
            ForecastRevision(
                published_at=DECISION_AT,
                available_at=DECISION_AT,
                disclosure_period_type="2Q",
                source_metric_type=f"{family}_current_year_forecast",
                value=None if value is None else Decimal(value),
                previous_value=None,
                change_ratio=None,
                direction=RevisionDirection.UNKNOWN,
                accounting_standard="IFRS",
                unknown_reason=RevisionUnknownReason.FIRST_OBSERVED if value else None,
                source_version_id="V1",
            ),
        ),
    )


def _assess(**kwargs: object) -> object:
    base: dict[str, object] = {
        "code": "7203",
        "instrument_kind": InstrumentKind.SHARE,
        "price": PRICE,
        "price_session": date(2026, 11, 20),
        # 年次2期入れる。1期では期の長さを観測で裏付けられないので、
        # 実装は正しく「12か月を覆うか確認できない」と落ちる(3巡目の整合修正)。
        "actual_trend": _trend(
            "7203",
            [
                ("dividend_per_share_annual", date(2025, 3, 31), "90"),
                ("dividend_per_share_annual", date(2026, 3, 31), "95"),
            ],
        ),
        "forecast_series": (),
        "decision_at": DECISION_AT,
    }
    base.update(kwargs)
    return assess_dividend_yield(**base)  # type: ignore[arg-type]


def test_trailing_yield_from_actual_dividend() -> None:
    result = _assess()
    trailing = result.trailing  # type: ignore[attr-defined]
    assert trailing.basis is DividendBasis.TRAILING_12M
    assert trailing.dividend == Decimal("95")
    assert trailing.yield_ratio == Decimal("95") / PRICE
    assert trailing.source_metric_type == "dividend_per_share_annual"


def test_forecast_and_trailing_are_both_reported() -> None:
    """予想と実績は別の量。両方あるなら両方出し、どちらかを黙って選ばない。"""
    result = _assess(forecast_series=(_forecast_series("dividend_per_share_annual", date(2027, 3, 31), "100"),))
    bases = {f.basis for f in result.figures}  # type: ignore[attr-defined]
    assert bases == {DividendBasis.FORECAST, DividendBasis.TRAILING_12M}
    assert result.forecast.dividend == Decimal("100")  # type: ignore[attr-defined]
    assert result.trailing.dividend == Decimal("95")  # type: ignore[attr-defined]


def test_missing_forecast_does_not_silently_become_trailing() -> None:
    """[回帰] 片方が無いとき、もう片方を別の名前で出さない。"""
    result = _assess(forecast_series=())
    assert result.forecast is None  # type: ignore[attr-defined]
    assert result.trailing is not None  # type: ignore[attr-defined]


def test_yield_is_a_decimal_ratio_not_a_percentage() -> None:
    result = _assess()
    assert result.trailing.yield_ratio < 1  # type: ignore[attr-defined]
    assert result.trailing.yield_ratio == pytest.approx(Decimal("0.0311"), abs=Decimal("0.0001"))  # type: ignore[attr-defined]


# --- 銘柄種別でFieldを決め打ちする ---


def test_reit_reads_distribution_per_unit() -> None:
    result = _assess(
        code="8951",
        instrument_kind=InstrumentKind.REIT,
        price=Decimal("600000"),
        actual_trend=_trend("8951", [("distribution_per_unit", date(2026, 6, 30), "11500")]),
    )
    assert result.trailing.source_metric_type == "distribution_per_unit"  # type: ignore[attr-defined]
    assert result.trailing.dividend == Decimal("11500")  # type: ignore[attr-defined]


def test_reit_does_not_fall_back_to_per_share_dividend() -> None:
    """[回帰] REITで`dividend_per_share_annual`が空なのは失敗ではなく概念が違う。"""
    result = _assess(
        code="8951",
        instrument_kind=InstrumentKind.REIT,
        actual_trend=_trend("8951", [("dividend_per_share_annual", date(2026, 3, 31), "95")]),
    )
    assert result.figures == ()  # type: ignore[attr-defined]
    assert result.unknown_reason is not None  # type: ignore[attr-defined]


def test_share_does_not_fall_back_to_distribution_per_unit() -> None:
    result = _assess(actual_trend=_trend("7203", [("distribution_per_unit", date(2026, 3, 31), "11500")]))
    assert result.figures == ()  # type: ignore[attr-defined]


@pytest.mark.parametrize("kind", [InstrumentKind.OTHER, InstrumentKind.UNKNOWN])
def test_other_and_unknown_kinds_produce_nothing(kind: InstrumentKind) -> None:
    """どのFieldが適切か確認していない種別では推測で読まない。"""
    result = _assess(instrument_kind=kind)
    assert result.figures == ()  # type: ignore[attr-defined]
    assert kind.value in result.unknown_reason  # type: ignore[attr-defined]


# --- 取得不可を0や空欄にしない ---


def test_missing_price_is_a_stated_reason_not_zero() -> None:
    result = _assess(price=None)
    assert result.figures == ()  # type: ignore[attr-defined]
    assert "株価" in result.unknown_reason  # type: ignore[attr-defined]


@pytest.mark.parametrize("price", [Decimal(0), Decimal(-10)])
def test_non_positive_price_is_rejected(price: Decimal) -> None:
    result = _assess(price=price)
    assert result.figures == ()  # type: ignore[attr-defined]
    assert result.unknown_reason is not None  # type: ignore[attr-defined]


def test_no_dividend_data_is_a_stated_reason() -> None:
    result = _assess(actual_trend=_trend("7203", []))
    assert result.figures == ()  # type: ignore[attr-defined]
    assert result.unknown_reason is not None  # type: ignore[attr-defined]


# --- 予想の決算期の選び方 ---


def test_forecast_picks_the_nearest_future_fiscal_year() -> None:
    result = _assess(
        forecast_series=(
            _forecast_series("dividend_per_share_annual", date(2028, 3, 31), "120"),
            _forecast_series("dividend_per_share_annual", date(2027, 3, 31), "100"),
        )
    )
    assert result.forecast.dividend == Decimal("100")  # type: ignore[attr-defined]
    assert result.forecast.fiscal_period_end == date(2027, 3, 31)  # type: ignore[attr-defined]


def test_past_target_fiscal_years_are_not_used_as_current_forecast() -> None:
    result = _assess(forecast_series=(_forecast_series("dividend_per_share_annual", date(2025, 3, 31), "90"),))
    assert result.forecast is None  # type: ignore[attr-defined]


def test_non_numeric_forecast_is_skipped_for_the_last_valid_value() -> None:
    """年度確定で枠が空になっても、最後の有効値が残る。"""
    series = ForecastRevisionSeries(
        metric_family="dividend_per_share_annual",
        target_fiscal_year_end=date(2027, 3, 31),
        decision_at=DECISION_AT,
        availability_semantics=AvailabilitySemantics.MARKET_PUBLIC_AT,
        revisions=(
            ForecastRevision(
                published_at=DECISION_AT,
                available_at=DECISION_AT,
                disclosure_period_type="1Q",
                source_metric_type="dividend_per_share_annual_current_year_forecast",
                value=Decimal("100"),
                previous_value=None,
                change_ratio=None,
                direction=RevisionDirection.UNKNOWN,
                accounting_standard="IFRS",
                unknown_reason=RevisionUnknownReason.FIRST_OBSERVED,
                source_version_id="V1",
            ),
            ForecastRevision(
                published_at=DECISION_AT,
                available_at=DECISION_AT,
                disclosure_period_type="FY",
                source_metric_type="dividend_per_share_annual_current_year_forecast",
                value=None,
                previous_value=Decimal("100"),
                change_ratio=None,
                direction=RevisionDirection.UNKNOWN,
                accounting_standard="IFRS",
                unknown_reason=RevisionUnknownReason.TARGET_YEAR_ALREADY_REPORTED,
                source_version_id="V2",
            ),
        ),
    )
    result = _assess(forecast_series=(series,))
    assert result.forecast.dividend == Decimal("100")  # type: ignore[attr-defined]


def test_other_metric_families_are_ignored() -> None:
    """EPS予想を配当予想として読まない。"""
    result = _assess(forecast_series=(_forecast_series("eps", date(2027, 3, 31), "299"),))
    assert result.forecast is None  # type: ignore[attr-defined]


def test_latest_fiscal_period_wins_for_trailing() -> None:
    trend = _trend(
        "7203",
        [("dividend_per_share_annual", date(2025, 3, 31), "75")],
    )
    newer = MetricTrend(
        metric_type="dividend_per_share_annual",
        accounting_standard=None,
        series_id="7203|dividend_per_share_annual|old_standard",
        observations=(
            AnnualObservation(
                fiscal_period_end=date(2026, 3, 31),
                value=Decimal("95"),
                published_at=DECISION_AT,
                source_version_id="V_new",
                superseded_count=0,
            ),
        ),
    )
    trend = FinancialTrend(
        code=trend.code,
        decision_at=trend.decision_at,
        availability_semantics=trend.availability_semantics,
        trends=(*trend.trends, newer),
        unmapped_metrics=(),
    )
    result = _assess(actual_trend=trend)
    assert result.trailing.dividend == Decimal("95")  # type: ignore[attr-defined]
    assert result.trailing.fiscal_period_end == date(2026, 3, 31)  # type: ignore[attr-defined]


# --- 株価がfloatで来る経路(2026-11-24の実行時エラー) ---


def test_float_price_from_the_bar_pipeline_is_accepted() -> None:
    """[回帰] `RawOHLCVBar.close` は float。Decimalと割れず実行時に落ちていた。

    株価パイプラインは意図的にfloat、配当は開示文字列由来でDecimal。利回りは
    両者をまたぐので、境界で変換する。
    """
    result = _assess(price=3050.0)
    assert result.trailing is not None  # type: ignore[attr-defined]
    assert result.price == Decimal("3050")  # type: ignore[attr-defined]


def test_float_price_does_not_leak_binary_expansion() -> None:
    """`Decimal(float)` ではなく `Decimal(str(float))` を使うこと。

    前者だと 0.1 が 0.1000000000000000055511151231257827... になり、
    その展開がそのまま利回りに入る。
    """
    from lib.screener.dividend_yield import _to_decimal_price

    assert _to_decimal_price(0.1) == Decimal("0.1")
    assert str(_to_decimal_price(0.1)) == "0.1"
    assert _to_decimal_price(3050.0) == Decimal("3050.0")


def test_decimal_price_is_passed_through_unchanged() -> None:
    from lib.screener.dividend_yield import _to_decimal_price

    original = Decimal("3050.25")
    assert _to_decimal_price(original) is original


def test_none_price_stays_none() -> None:
    from lib.screener.dividend_yield import _to_decimal_price

    assert _to_decimal_price(None) is None


def test_float_zero_price_is_still_rejected() -> None:
    result = _assess(price=0.0)
    assert result.figures == ()  # type: ignore[attr-defined]
    assert result.unknown_reason is not None  # type: ignore[attr-defined]


# --- 分子は12か月を覆わなければならない(2026-11-24の回帰) ---
#
# 3283(日本プロロジスリート、5月期/11月期)で `1716 / 81900 = 2.10%` と出ていた。
# `DivUnit` は**その決算期の分**なので、半期決算では半年分しか入らない。
# 市場が語る水準は4%台で、**取得できている値を別の量として見せていた。**

REIT_PRICE = Decimal("81900")


def _reit_assess(rows: list[tuple[str, date, str]], **kwargs: object) -> object:
    base: dict[str, object] = {
        "code": "3283",
        "instrument_kind": InstrumentKind.REIT,
        "price": REIT_PRICE,
        "price_session": date(2026, 11, 20),
        "actual_trend": _trend("3283", rows),
        "forecast_series": (),
        "decision_at": DECISION_AT,
        # 既定は「検査が成立した」。未検査側は専用テストで確かめる。
        "basis_check_performed": True,
    }
    base.update(kwargs)
    return assess_dividend_yield(**base)  # type: ignore[arg-type]


_SEMIANNUAL_ROWS = [
    ("distribution_per_unit", date(2025, 11, 30), "1716"),
    ("distribution_per_unit", date(2026, 5, 31), "1716"),
]


def test_semiannual_reit_distribution_is_summed_to_twelve_months() -> None:
    """[回帰] 半期決算の分配金は、開示済みの連続2期を合算して12か月にする。"""
    trailing = _reit_assess(_SEMIANNUAL_ROWS).trailing  # type: ignore[attr-defined]
    assert trailing.basis is DividendBasis.TRAILING_12M
    assert trailing.dividend == Decimal("3432")
    assert trailing.months_covered == 12
    assert trailing.period_count == 2
    assert trailing.components == (Decimal("1716"), Decimal("1716"))
    # 2.10%ではなく4.19%。半分に見えていたのがこれ。
    assert trailing.yield_ratio == pytest.approx(Decimal("0.0419"), abs=Decimal("0.0001"))
    assert trailing.notes == ()


def test_single_semiannual_period_is_not_doubled() -> None:
    """[回帰] 1期しか無いとき、2倍して年額を作らない(ルートCLAUDE.md 規約3)。

    取得できない値を計算で埋めることになる。期の長さを明示して1期分だけ出す。
    """
    trailing = _reit_assess([_SEMIANNUAL_ROWS[1]]).trailing  # type: ignore[attr-defined]
    assert trailing.basis is DividendBasis.TRAILING_PERIOD
    assert trailing.dividend == Decimal("1716")
    assert trailing.months_covered is None  # 1点では期の長さが分からない。12と仮定しない
    assert trailing.notes  # なぜ年額でないかを必ず持つ


def test_basis_discontinuity_inside_the_window_blocks_summation() -> None:
    """[回帰] 合算する期の間に1口当たり基準の不連続があれば合算しない。

    一株/一口当たり配当は遡及調整されないので、分割をまたぐ和は無意味になる。
    「現在値は段差を踏まない」という当初の論拠は1点を採る限りの話だった。
    """
    trailing = _reit_assess(  # type: ignore[attr-defined]
        _SEMIANNUAL_ROWS,
        basis_break_period_ends=frozenset({date(2026, 5, 31)}),
    ).trailing
    assert trailing.basis is DividendBasis.TRAILING_PERIOD
    assert trailing.dividend == Decimal("1716")  # 合算しない
    assert any("不連続" in note for note in trailing.notes)


def test_basis_discontinuity_before_the_window_does_not_block_summation() -> None:
    """窓の外側の不連続は合算を妨げない。合算されない期の段差は関係しない。

    3283の実データでは不連続が 2024-11-30 → 2025-05-31 にあり、
    合算対象(2025-11-30, 2026-05-31)の外側だった。
    """
    trailing = _reit_assess(  # type: ignore[attr-defined]
        _SEMIANNUAL_ROWS,
        basis_break_period_ends=frozenset({date(2025, 5, 31)}),
    ).trailing
    assert trailing.basis is DividendBasis.TRAILING_12M
    assert trailing.dividend == Decimal("3432")


def test_periods_that_do_not_tile_twelve_months_are_not_summed() -> None:
    """期がタイル状に12か月を覆わないなら合算しない。隙間を埋めて推測しない。"""
    trailing = _reit_assess(  # type: ignore[attr-defined]
        [
            ("distribution_per_unit", date(2026, 1, 31), "800"),
            ("distribution_per_unit", date(2026, 5, 31), "1716"),
        ]
    ).trailing
    assert trailing.basis is DividendBasis.TRAILING_PERIOD
    assert trailing.dividend == Decimal("1716")
    assert trailing.months_covered == 4  # 1期の長さは言えるが、12か月は覆えていない


# --- 実績配当の期別推移(2026-11-24追加) ---
#
# 合算した直近2期だけでは「減少が初めてか、何度目か」が答えられなかった。
# 系列は既に取得していて、表示していないだけだった。

_FIVE_PERIODS = [
    ("distribution_per_unit", date(2024, 5, 31), "600"),
    ("distribution_per_unit", date(2024, 11, 30), "612"),
    ("distribution_per_unit", date(2025, 5, 31), "1830"),
    ("distribution_per_unit", date(2025, 11, 30), "1830"),
    ("distribution_per_unit", date(2026, 5, 31), "1716"),
]


def test_history_covers_every_visible_period_oldest_first() -> None:
    history = _reit_assess(_FIVE_PERIODS).history  # type: ignore[attr-defined]
    assert [p.fiscal_period_end for p in history] == [
        date(2024, 5, 31),
        date(2024, 11, 30),
        date(2025, 5, 31),
        date(2025, 11, 30),
        date(2026, 5, 31),
    ]
    assert [p.value for p in history] == [Decimal(v) for v in ("600", "612", "1830", "1830", "1716")]


def test_history_reports_that_it_crosses_a_break_without_placing_it() -> None:
    """[回帰] 段差の位置を主張しない。epsの遷移先に印を挿すと1期ずれた。

    3283の実データは `4420 5521 1830` で、約3倍の段差は eps基準の
    2024-11-30→2025-05-31 ではなく 2025-05-31→2025-11-30 にあった。
    報告するのは**eps基準での遷移元期末**だけで、配当側の位置ではない。
    """
    result = _reit_assess(_FIVE_PERIODS, basis_break_period_ends=frozenset({date(2025, 5, 31)}))
    assert result.history_crosses_basis_break_after == (date(2024, 11, 30),)  # type: ignore[attr-defined]


def test_a_break_before_the_history_starts_is_not_reported() -> None:
    """先頭の点より前の不連続は、比較対象が系列の外にあるので報告しない。"""
    result = _reit_assess(_FIVE_PERIODS, basis_break_period_ends=frozenset({date(2024, 5, 31)}))
    assert result.history_crosses_basis_break_after == ()  # type: ignore[attr-defined]


def test_history_survives_a_missing_price() -> None:
    """推移は株価に依らない。利回りが出せなくても推移は出す。"""
    result = _reit_assess(_FIVE_PERIODS, price=None)
    assert result.figures == ()  # type: ignore[attr-defined]
    assert result.unknown_reason  # type: ignore[attr-defined]
    assert len(result.history) == 5  # type: ignore[attr-defined]


# --- PIT監査で見つかった3件(2026-11-24) ---


def test_break_at_the_first_window_end_blocks_summation() -> None:
    """[回帰/BLOCKER] 不連続の遷移先が窓の先頭に当たるケースを素通りさせていた。

    門が `ends[1:]` を見ていたため、8967を `--as-of 2025-09-30` 相当で動かすと
    遷移先 2025-01-31 が `ends[0]` に当たり、`5578 + 2150 = 7728` を12か月分として
    出していた——**分割前と分割後の足し算**。配当側の段差は eps 基準の遷移先と
    同じ期か1期あとにあるので、遷移先が先頭なら段差は合算の内側に来うる。
    """
    result = _reit_assess(
        [
            ("distribution_per_unit", date(2024, 1, 31), "5223"),
            ("distribution_per_unit", date(2024, 7, 31), "5300"),
            ("distribution_per_unit", date(2025, 1, 31), "5578"),
            ("distribution_per_unit", date(2025, 7, 31), "2150"),
        ],
        basis_break_period_ends=frozenset({date(2025, 1, 31)}),
    )
    trailing = result.trailing  # type: ignore[attr-defined]
    assert trailing.basis is DividendBasis.TRAILING_PERIOD
    assert trailing.dividend == Decimal("2150")  # 7728 を出してはならない
    assert any("不連続" in note for note in trailing.notes)


def test_a_hole_in_the_visible_periods_does_not_become_twelve_months() -> None:
    """[回帰/HIGH] 可視な期に穴があると、半期の値が `TRAILING_12M` を名乗っていた。

    中間期が落ちると直近2期の間隔が12か月に見え、12×1=12 でタイルの門も通る。
    落ちる経路は実在する(`DiscTime` 欠落で可視性判定から丸ごと外れる、値が空)。
    窓の中が1期のときは、直前の間隔でも裏を取る。
    """
    trailing = _reit_assess(  # type: ignore[attr-defined]
        [
            ("distribution_per_unit", date(2024, 5, 31), "1700"),
            ("distribution_per_unit", date(2024, 11, 30), "1750"),
            ("distribution_per_unit", date(2025, 5, 31), "1800"),
            # 2025-11-30 が落ちている
            ("distribution_per_unit", date(2026, 5, 31), "1716"),
        ]
    ).trailing
    assert trailing.basis is DividendBasis.TRAILING_PERIOD
    assert trailing.dividend == Decimal("1716")
    assert any("一致しない" in note for note in trailing.notes)


def test_a_fiscal_period_ending_after_the_decision_time_is_not_an_actual() -> None:
    """[回帰/HIGH] 終わっていない決算期に実績は存在しない。

    `ActualOrForecast` は Field 名だけで決まり(`DivUnit` は無条件に ACTUAL)、
    実績seriesから予想行を外しているのは `CurPerType` の判定だけ。
    `*ForecastRevision` 系 DocType の `CurPerType`/`CurPerEn` は未検証なので、
    将来の期末を持つ行が実績として入り込む経路が開いていた。
    """
    result = _reit_assess(
        [
            ("distribution_per_unit", date(2025, 11, 30), "1830"),
            ("distribution_per_unit", date(2026, 5, 31), "1716"),
            # DECISION_AT は 2026-11-24。この期はまだ終わっていない
            ("distribution_per_unit", date(2027, 5, 31), "9999"),
        ]
    )
    assert [p.fiscal_period_end for p in result.history] == [  # type: ignore[attr-defined]
        date(2025, 11, 30),
        date(2026, 5, 31),
    ]
    trailing = result.trailing  # type: ignore[attr-defined]
    assert trailing.dividend == Decimal("3546")  # 1830 + 1716。9999 を含めない
    assert trailing.fiscal_period_end == date(2026, 5, 31)


def test_an_unchecked_basis_is_stated_not_treated_as_no_discontinuity() -> None:
    """[回帰] 空集合が「不連続なし」と「検査できなかった」を兼ねていた。

    門2に渡るのは検知された日付の集合だけなので、除数が取れずに1指標も
    検査できなかったとき、空集合は「不連続なし」と見分けがつかない。
    Lab CLAUDE.md:「Unknownは0ではない。Unknownはfalseでもない」
    """
    trailing = _reit_assess(_SEMIANNUAL_ROWS, basis_check_performed=False).trailing  # type: ignore[attr-defined]
    # 12か月であること自体は変わらない。留保が付くだけ。
    assert trailing.basis is DividendBasis.TRAILING_12M
    assert trailing.dividend == Decimal("3432")
    assert any("未検査" in note for note in trailing.notes)


def test_an_annual_field_with_a_non_annual_fiscal_period_is_not_claimed_as_twelve_months() -> None:
    """[回帰] `DivAnn` を「Field名が年間配当だから12か月」と扱っていた。

    このリポジトリは半期決算の開示を `PeriodType.FY` として通す実例を持っており、
    「FY=12か月」は成り立たない。観測された期の長さと矛盾したら受け取らない。
    """
    trailing = _assess(  # type: ignore[attr-defined]
        actual_trend=_trend(
            "7203",
            [
                ("dividend_per_share_annual", date(2025, 9, 30), "40"),
                ("dividend_per_share_annual", date(2026, 3, 31), "50"),
            ],
        )
    ).trailing
    assert trailing.basis is DividendBasis.TRAILING_PERIOD
    assert any("期末間隔が6か月" in note for note in trailing.notes)


# --- PIT再監査・独立レビュー(2026-11-25) ---


def test_an_untrusted_period_length_is_not_reported_as_months_covered() -> None:
    """[回帰/HIGH] 「信用しない」と判定した期の長さを `months_covered` に入れていた。

    結果 `basis=TRAILING_PERIOD, months_covered=12` となり、表示が
    `実績12か月 2.10% (1716円)` ——**最初に直した欠陥の症状そのもの**が
    enumから月数ラベルへ移っていた。両レビューが独立に同じ指摘をした。

    `months_covered` は**分子が覆う月数**で、「最後に見えた2期末の間隔」ではない。
    """
    holed = _reit_assess(  # type: ignore[attr-defined]
        [
            ("distribution_per_unit", date(2024, 5, 31), "1700"),
            ("distribution_per_unit", date(2024, 11, 30), "1750"),
            ("distribution_per_unit", date(2025, 5, 31), "1800"),
            ("distribution_per_unit", date(2026, 5, 31), "1716"),
        ]
    ).trailing
    assert holed.basis is DividendBasis.TRAILING_PERIOD
    assert holed.months_covered is None  # 12 を入れてはならない

    boundary = _reit_assess([_SEMIANNUAL_ROWS[1], ("distribution_per_unit", date(2025, 5, 31), "1700")]).trailing  # type: ignore[attr-defined]
    assert boundary.basis is DividendBasis.TRAILING_PERIOD
    assert boundary.months_covered is None


def test_an_ex_date_straddling_the_window_blocks_summation() -> None:
    """権利落ち日は基準が切り替わる点そのもの。位置を推測せず門にできる。"""
    trailing = _reit_assess(  # type: ignore[attr-defined]
        [
            ("distribution_per_unit", date(2024, 5, 31), "4243"),
            ("distribution_per_unit", date(2024, 11, 30), "4420"),
            ("distribution_per_unit", date(2025, 5, 31), "5521"),
            ("distribution_per_unit", date(2025, 11, 30), "1830"),
        ],
        # **期末より後(2025-06-02)に置いてはならない。** 自分で記録した観測は
        # 「イベントが起きた期の分配金は旧基準」で、5521 が旧基準なのだから
        # 権利落ち日は 2025-05-31 以前にある。3巡目は門が正しく見える日付を
        # 選んでいて、それが BLOCKER を隠していた(2026-11-25)。
        corporate_action_dates=(date(2025, 5, 28),),
        corporate_actions_known_from=date(2023, 6, 1),
    ).trailing
    assert trailing.basis is DividendBasis.TRAILING_PERIOD
    assert trailing.dividend == Decimal("1830")  # 5521+1830=7351 を出してはならない
    assert trailing.months_covered == 6
    assert any("権利落ち日" in note for note in trailing.notes)


def test_an_ex_date_between_the_numerator_and_the_price_refuses_the_figure() -> None:
    """[回帰/BLOCKER] 旧基準の分子を新基準の分母で割っていた。

    配当は遡及調整されないが、株価は権利落ちで分割比だけ下がる。3283を
    `--as-of 2025-09-30` 相当で動かすと `4420 + 5521 = 9941`(分割前)を分割後の
    株価で割り、**12.1%** を留保なしで出していた(真値は4%台)。

    2巡目までは経路2(epsの段差)がこの窓を偶然ブロックしていた。3巡目でそれを
    「過剰拒否」として外し、**不正解をテストで固定していた。** そのテストが
    これである(以前は合算が通ることを assert していた)。

    3倍ずれた利回りを出すより出さない。ただし黙って消さず理由を残す。
    """
    result = _reit_assess(
        [
            ("distribution_per_unit", date(2023, 11, 30), "4133"),
            ("distribution_per_unit", date(2024, 5, 31), "4243"),
            ("distribution_per_unit", date(2024, 11, 30), "4420"),
            ("distribution_per_unit", date(2025, 5, 31), "5521"),
        ],
        corporate_action_dates=(date(2025, 5, 28),),
        corporate_actions_known_from=date(2023, 6, 1),
    )
    assert result.trailing is None  # type: ignore[attr-defined]
    assert "権利落ち日" in result.trailing_unknown_reason  # type: ignore[attr-defined]


def test_an_ex_date_before_the_window_still_allows_summation() -> None:
    """権利落ち日が合算区間より前なら、全期が新基準で株価とも揃うので合算する。

    3283の現在の窓がこれ。**この図を失わないことが経路1を入れた動機**だった。
    """
    trailing = _reit_assess(  # type: ignore[attr-defined]
        [
            ("distribution_per_unit", date(2024, 11, 30), "4420"),
            ("distribution_per_unit", date(2025, 5, 31), "5521"),
            ("distribution_per_unit", date(2025, 11, 30), "1830"),
            ("distribution_per_unit", date(2026, 5, 31), "1716"),
        ],
        corporate_action_dates=(date(2025, 5, 28),),
        corporate_actions_known_from=date(2023, 6, 1),
    ).trailing
    assert trailing.basis is DividendBasis.TRAILING_12M
    assert trailing.dividend == Decimal("3546")  # 1830 + 1716
    assert trailing.months_covered == 12
    assert trailing.notes == ()


def test_a_single_period_window_does_not_claim_a_summation_was_blocked() -> None:
    """[回帰] 足し算をしていないのに「合算する期の間に不連続がある」と出していた。

    3巡目の指摘: 以前のこのテストは SHARE + `dividend_per_share_annual` を渡して
    いたため `annual_by_definition` の分岐で**門に到達する前に return** し、
    修正前のコードでも緑だった。偶然で通るテストの9本目で、**修正直後に自分で
    書いたもの**。期ごとFieldで `len(ends) == 1` に到達するには12か月決算の
    REIT系フィクスチャが必要なので、それを使う。
    """
    trailing = _reit_assess(  # type: ignore[attr-defined]
        [
            ("distribution_per_unit", date(2024, 5, 31), "7000"),
            ("distribution_per_unit", date(2025, 5, 31), "7200"),
            ("distribution_per_unit", date(2026, 5, 31), "7400"),
        ],
        basis_break_period_ends=frozenset({date(2026, 5, 31)}),
    ).trailing
    assert trailing.basis is DividendBasis.TRAILING_12M
    assert trailing.dividend == Decimal("7400")
    assert trailing.months_covered == 12
    assert not any("合算区間" in note for note in trailing.notes)


def test_a_forecast_does_not_borrow_an_unverified_period_length() -> None:
    """[回帰/HIGH] 実績側で「信用しない」と決めた値を予想側が使っていた。

    3巡とも「修正が実績側にしか入っていない」を指摘された。穴あきフィクスチャで
    実績 `months_covered=None` と予想 `months_covered=12` が同じ出力に並んでいた。
    """
    result = _reit_assess(
        [
            ("distribution_per_unit", date(2024, 5, 31), "1700"),
            ("distribution_per_unit", date(2024, 11, 30), "1750"),
            ("distribution_per_unit", date(2025, 5, 31), "1800"),
            # 2025-11-30 が落ちている
            ("distribution_per_unit", date(2026, 5, 31), "1716"),
        ],
        forecast_series=(_forecast_series("distribution_per_unit", date(2026, 11, 30), "1700"),),
    )
    assert result.trailing.months_covered is None  # type: ignore[attr-defined]
    assert result.forecast.months_covered is None  # type: ignore[attr-defined]


def test_an_annual_forecast_needs_the_period_length_confirmed_too() -> None:
    """年額Fieldの予想も、観測で12か月が裏付けられないなら月数を主張しない。"""
    result = _assess(
        actual_trend=_trend("7203", [("dividend_per_share_annual", date(2026, 3, 31), "95")]),
        forecast_series=(_forecast_series("dividend_per_share_annual", date(2027, 3, 31), "100"),),
    )
    assert result.forecast.months_covered is None  # type: ignore[attr-defined]


def test_an_unobservable_corporate_action_window_is_not_read_as_no_event() -> None:
    """権利落ち日の観測範囲が合算区間を覆わないなら、安全を確認できない。

    `per_share.py`: `known_from` より前は UNKNOWN であり「イベントが無かった」
    ではない。Lab CLAUDE.md:「Unknownはfalseでもない」
    """
    result = _reit_assess(
        _SEMIANNUAL_ROWS,
        corporate_action_dates=(),
        corporate_actions_known_from=date(2026, 1, 1),  # window_start(2025-05-31)より後
    )
    assert result.trailing is None  # type: ignore[attr-defined]
    assert "確認できない" in result.trailing_unknown_reason  # type: ignore[attr-defined]


def test_the_gate_reason_does_not_assert_a_discontinuity_exists() -> None:
    """配当側の段差がどの期かは確認できていないので断定しない。

    `per_share.py` の「分割・併合・増資・訂正のいずれとも断定しない」と語法を揃える。
    """
    trailing = _reit_assess(  # type: ignore[attr-defined]
        _SEMIANNUAL_ROWS + [("distribution_per_unit", date(2025, 5, 31), "1700")],
        basis_break_period_ends=frozenset({date(2026, 5, 31)}),
    ).trailing
    assert any("可能性がある" in note for note in trailing.notes)
    assert not any("不連続があるため" in note for note in trailing.notes)
