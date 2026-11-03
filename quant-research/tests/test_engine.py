"""Accounting and execution, with expected values worked out by hand in the comments."""

import numpy as np
import pandas as pd
import pytest

from quant_research.backtesting.costs import CostModel
from quant_research.backtesting.engine import BacktestConfig, run_backtest
from quant_research.data.market import Instrument, Market, MarketView, build_market
from quant_research.strategies.base import StaticWeights
from tests.fixtures import EUR, SEK, flat_market, history

DAYS = pd.bdate_range("2024-01-29", "2024-03-29")
FREE = CostModel(0.0, 0.0, 0.0, 0.0, spread_multiplier=0.0)
FEB = pd.Timestamp("2024-02-01")
MAR = pd.Timestamp("2024-03-01")


def config(**kwargs: object) -> BacktestConfig:
    settings: dict[str, object] = {"initial_capital": 10_000.0, "costs": FREE, "liquidate_at_end": False}
    settings.update(kwargs)
    return BacktestConfig(**settings)  # type: ignore[arg-type]


def half() -> StaticWeights:
    return StaticWeights({"SEKFUND": 0.5})


class TestTiming:
    def test_month_end_decision_fills_at_the_next_session_open(self) -> None:
        opens = np.full(len(DAYS), 100.0)
        opens[DAYS.get_loc(FEB)] = 50.0
        market = build_market([SEK], {"SEKFUND": history(SEK, DAYS, np.full(len(DAYS), 100.0), opens=opens)}, {}, pd.Series(0.0, index=DAYS))
        result = run_backtest(market, half(), config())
        fill = result.fills[0]
        assert fill.time == FEB and fill.price == 50.0
        # 5 000 SEK at 50 buys 100 shares: bought below the close, so the account gains at once.
        assert fill.quantity == 100

    def test_no_fill_before_the_first_decision(self) -> None:
        result = run_backtest(flat_market(DAYS), half(), config())
        assert result.equity.loc[pd.Timestamp("2024-01-31")] == 10_000.0
        assert all(fill.time >= FEB for fill in result.fills)

    def test_later_prices_never_change_earlier_equity(self) -> None:
        base_market = flat_market(DAYS)
        base = run_backtest(base_market, half(), config()).equity
        closes = np.full(len(DAYS), 100.0)
        closes[DAYS.get_loc(MAR) :] = 300.0
        changed = build_market([SEK], {"SEKFUND": history(SEK, DAYS, closes)}, {}, pd.Series(0.0, index=DAYS))
        new = run_backtest(changed, half(), config()).equity
        cut = pd.Timestamp("2024-02-28")
        pd.testing.assert_series_equal(base.loc[:cut], new.loc[:cut])

    def test_two_identical_runs_are_identical(self) -> None:
        market = flat_market(DAYS)
        first, second = run_backtest(market, half(), config()), run_backtest(market, half(), config())
        pd.testing.assert_series_equal(first.equity, second.equity)
        assert first.fills == second.fills


class TestExecution:
    def test_whole_shares_are_rounded_down(self) -> None:
        market = flat_market(DAYS, price=333.0)
        fill = run_backtest(market, half(), config()).fills[0]
        # 5 000 / 333 = 15.01, so 15 shares.
        assert fill.quantity == 15

    def test_too_expensive_share_is_rejected_with_a_reason(self) -> None:
        market = flat_market(DAYS, price=20_000.0)
        result = run_backtest(market, half(), config())
        assert not result.fills and result.rejections[0].reason == "below_one_share"

    def test_order_waits_for_a_day_with_volume(self) -> None:
        volumes = np.full(len(DAYS), 1000.0)
        volumes[DAYS.get_loc(FEB)] = 0.0
        market = build_market([SEK], {"SEKFUND": history(SEK, DAYS, np.full(len(DAYS), 100.0), volumes=volumes)}, {}, pd.Series(0.0, index=DAYS))
        assert run_backtest(market, half(), config()).fills[0].time == pd.Timestamp("2024-02-02")

    def test_order_is_limited_by_the_days_volume_and_continues_the_next_day(self) -> None:
        volumes = np.full(len(DAYS), 1000.0)
        volumes[DAYS.get_loc(FEB)] = 100.0
        market = build_market([SEK], {"SEKFUND": history(SEK, DAYS, np.full(len(DAYS), 100.0), volumes=volumes)}, {}, pd.Series(0.0, index=DAYS))
        result = run_backtest(market, half(), config(max_volume_share=0.10))
        # 10 % of 100 shares on the first day, then the remaining 40 of the wanted 50.
        assert [fill.quantity for fill in result.fills[:2]] == [10.0, 40.0]
        assert result.fills[1].time == pd.Timestamp("2024-02-02")

    def test_volume_too_small_for_one_share_waits(self) -> None:
        volumes = np.full(len(DAYS), 1000.0)
        volumes[DAYS.get_loc(FEB)] = 5.0
        market = build_market([SEK], {"SEKFUND": history(SEK, DAYS, np.full(len(DAYS), 100.0), volumes=volumes)}, {}, pd.Series(0.0, index=DAYS))
        assert run_backtest(market, half(), config(max_volume_share=0.10)).fills[0].time == pd.Timestamp("2024-02-02")

    def test_order_waits_when_the_open_is_missing_despite_volume(self) -> None:
        opens = np.full(len(DAYS), 100.0)
        opens[DAYS.get_loc(FEB)] = np.nan
        market = build_market([SEK], {"SEKFUND": history(SEK, DAYS, np.full(len(DAYS), 100.0), opens=opens)}, {}, pd.Series(0.0, index=DAYS))
        assert run_backtest(market, half(), config()).fills[0].time == pd.Timestamp("2024-02-02")

    def test_small_order_is_skipped(self) -> None:
        result = run_backtest(flat_market(DAYS), StaticWeights({"SEKFUND": 0.01}), config(min_order_value=500.0))
        assert not result.fills and result.rejections[0].reason == "below_minimum_order"

    def test_buying_is_limited_by_available_cash(self) -> None:
        market = flat_market(DAYS)
        costs = CostModel(commission_rate=0.0, commission_minimum=100.0, fx_rate_fee=0.0, slippage_bps=0.0, spread_multiplier=0.0)
        fill = run_backtest(market, StaticWeights({"SEKFUND": 1.0}), config(costs=costs)).fills[0]
        # 10 000 cash less the 100 minimum commission leaves room for 99 shares.
        assert fill.quantity == 99
        assert fill.commission == 100.0

    def test_cash_is_never_negative(self) -> None:
        costs = CostModel(0.01, 50.0, 0.01, 50.0)
        result = run_backtest(flat_market(DAYS), StaticWeights({"SEKFUND": 1.0}), config(costs=costs))
        assert (result.cash >= -1e-9).all()

    def test_drift_inside_the_band_does_not_trade(self) -> None:
        closes = np.full(len(DAYS), 100.0)
        closes[DAYS.get_loc(pd.Timestamp("2024-02-15")) :] = 110.0
        market = build_market([SEK], {"SEKFUND": history(SEK, DAYS, closes)}, {}, pd.Series(0.0, index=DAYS))
        assert len(run_backtest(market, half(), config(rebalance_band=0.25)).fills) == 1

    def test_drift_over_the_band_trades_back_to_target(self) -> None:
        closes = np.full(len(DAYS), 100.0)
        closes[DAYS.get_loc(pd.Timestamp("2024-02-15")) :] = 200.0
        market = build_market([SEK], {"SEKFUND": history(SEK, DAYS, closes)}, {}, pd.Series(0.0, index=DAYS))
        fills = run_backtest(market, half(), config(rebalance_band=0.25)).fills
        assert fills[1].time == MAR and fills[1].quantity < 0

    def test_excess_weights_are_refused(self) -> None:
        with pytest.raises(ValueError, match="exposure"):
            run_backtest(flat_market(DAYS), StaticWeights({"SEKFUND": 1.5}), config())

    def test_negative_weights_are_refused(self) -> None:
        with pytest.raises(ValueError, match="short"):
            run_backtest(flat_market(DAYS), StaticWeights({"SEKFUND": -0.1}), config())

    def test_unknown_instrument_is_refused(self) -> None:
        with pytest.raises(ValueError, match="unknown"):
            run_backtest(flat_market(DAYS), StaticWeights({"NOPE": 0.1}), config())


class TestCostsByHand:
    def market(self) -> Market:
        return flat_market(DAYS, [EUR], price=100.0, eur_sek=10.0)

    def test_every_cost_component(self) -> None:
        # EUR fund at 100 and 10 SEK per EUR, spread 10 bps (half 5), slippage 5 bps.
        # Buy price 100 x 1.001 = 100.10. Target 5 000 SEK = 5 000 / 1 000 = 5 shares at the open quote.
        # Notional 5 x 100.10 x 10 = 5 005 SEK. Commission max(5 005 x 0.25 %, 1) = 12.5125.
        # FX fee 5 005 x 0.25 % = 12.5125. Cash after: 10 000 - 5 005 - 25.025 = 4 969.975.
        costs = CostModel(commission_rate=0.0025, commission_minimum=1.0, fx_rate_fee=0.0025, slippage_bps=5.0)
        result = run_backtest(self.market(), StaticWeights({"EURFUND": 0.5}), config(costs=costs))
        fill = result.fills[0]
        assert fill.price == pytest.approx(100.10)
        assert fill.notional == pytest.approx(5_005.0)
        assert fill.commission == pytest.approx(12.5125) and fill.fx_fee == pytest.approx(12.5125)
        assert result.cash.loc[FEB] == pytest.approx(4_969.975)
        # Marked at the close of 100: 5 x 100 x 10 = 5 000, so equity is 9 969.975.
        assert result.equity.loc[FEB] == pytest.approx(9_969.975)

    def test_minimum_commission_binds_on_a_small_order(self) -> None:
        costs = CostModel(commission_rate=0.0005, commission_minimum=33.0, fx_rate_fee=0.0, slippage_bps=0.0)
        fill = run_backtest(self.market(), StaticWeights({"EURFUND": 0.5}), config(costs=costs)).fills[0]
        assert fill.commission == 33.0

    def test_sek_instrument_pays_no_fx_fee(self) -> None:
        costs = CostModel(0.0, 0.0, 0.0025, 0.0)
        fill = run_backtest(flat_market(DAYS), half(), config(costs=costs)).fills[0]
        assert fill.fx_fee == 0.0

    def test_sell_price_is_lowered_by_spread_and_slippage(self) -> None:
        costs = CostModel(0.0, 0.0, 0.0, 5.0)
        result = run_backtest(self.market(), StaticWeights({"EURFUND": 0.5}), config(costs=costs, liquidate_at_end=True))
        assert result.fills[-1].price == pytest.approx(100.0 * 0.999)
        assert result.fills[-1].quantity == -5

    def test_multiplier_scales_all_costs_including_the_spread(self) -> None:
        costs = CostModel(0.0025, 1.0, 0.0025, 5.0).scaled(2.0)
        assert costs.commission_rate == 0.005 and costs.commission_minimum == 2.0
        fill = run_backtest(self.market(), StaticWeights({"EURFUND": 0.5}), config(costs=costs)).fills[0]
        assert fill.price == pytest.approx(100.0 * 1.002)


class TestAccounting:
    def test_dividend_is_paid_on_the_ex_date_for_shares_held_the_day_before(self) -> None:
        ex_date = "2024-02-15"
        closes = np.full(len(DAYS), 100.0)
        item = history(SEK, DAYS, closes, dividends={ex_date: 2.0})
        market = build_market([SEK], {"SEKFUND": item}, {}, pd.Series(0.0, index=DAYS))
        result = run_backtest(market, half(), config())
        # 50 shares x 2 SEK.
        assert result.dividends_received == pytest.approx(100.0)
        assert result.cash.loc[pd.Timestamp(ex_date)] - result.cash.loc[pd.Timestamp("2024-02-14")] == pytest.approx(100.0)

    def test_dividend_before_owning_the_share_pays_nothing(self) -> None:
        item = history(SEK, DAYS, np.full(len(DAYS), 100.0), dividends={"2024-01-31": 2.0})
        market = build_market([SEK], {"SEKFUND": item}, {}, pd.Series(0.0, index=DAYS))
        assert run_backtest(market, half(), config()).dividends_received == 0.0

    def test_foreign_dividend_is_converted_and_pays_the_fx_fee(self) -> None:
        item = history(EUR, DAYS, np.full(len(DAYS), 100.0), dividends={"2024-02-15": 2.0})
        market = build_market([EUR], {"EURFUND": item}, {"EUR": pd.Series(10.0, index=DAYS)}, pd.Series(0.0, index=DAYS))
        costs = CostModel(0.0, 0.0, 0.01, 0.0)
        result = run_backtest(market, StaticWeights({"EURFUND": 0.5}), config(costs=costs))
        # 5 shares x 2 EUR x 10 SEK = 100 SEK, less a 1 % fee.
        assert result.dividends_received == pytest.approx(99.0)

    def test_equity_is_cash_plus_marked_positions_every_day(self) -> None:
        closes = 100.0 + np.arange(len(DAYS), dtype=float)
        market = build_market([SEK], {"SEKFUND": history(SEK, DAYS, closes)}, {}, pd.Series(0.0, index=DAYS))
        result = run_backtest(market, half(), config())
        values = result.positions["SEKFUND"].to_numpy() * closes
        np.testing.assert_allclose(result.equity.to_numpy(), result.cash.to_numpy() + values)

    def test_cash_interest_is_optional_and_uses_the_previous_days_rate(self) -> None:
        market = flat_market(DAYS, rate=0.0365)
        none = run_backtest(market, StaticWeights({}), config())
        assert none.equity.iloc[-1] == 10_000.0
        earning = run_backtest(market, StaticWeights({}), config(cash_earns_rate=True))
        # One calendar day from 2024-01-29 to 2024-01-30: 0.0365 / 365 = 0.0001.
        assert earning.equity.iloc[1] == pytest.approx(10_000.0 * 1.0001)

    def test_cash_interest_ignores_todays_rate(self) -> None:
        rates = pd.Series(0.0, index=DAYS)
        rates.iloc[1:] = 9.0
        market = build_market([SEK], {"SEKFUND": history(SEK, DAYS, np.full(len(DAYS), 100.0))}, {}, rates)
        result = run_backtest(market, StaticWeights({}), config(cash_earns_rate=True))
        assert result.equity.iloc[1] == 10_000.0

    def test_liquidation_closes_all_and_records_round_trips(self) -> None:
        closes = np.full(len(DAYS), 100.0)
        closes[DAYS.get_loc(pd.Timestamp("2024-03-20")) :] = 110.0
        market = build_market([SEK], {"SEKFUND": history(SEK, DAYS, closes)}, {}, pd.Series(0.0, index=DAYS))
        result = run_backtest(market, half(), config(liquidate_at_end=True))
        assert result.positions.iloc[-1].sum() == 0
        trip = result.round_trips[0]
        assert trip.profit == pytest.approx(50 * 10.0)
        assert trip.return_on_cost == pytest.approx(0.10)

    def test_missing_close_is_marked_at_the_last_known_price(self) -> None:
        closes = np.full(len(DAYS), 100.0)
        closes[DAYS.get_loc(pd.Timestamp("2024-02-15"))] = np.nan
        item = history(SEK, DAYS, closes)
        item.bars["adj_close"] = item.bars["adj_close"].where(item.bars["close"].notna())
        market = build_market([SEK], {"SEKFUND": item}, {}, pd.Series(0.0, index=DAYS))
        assert not run_backtest(market, half(), config()).equity.isna().any()

    def test_position_without_a_decision_day_price_is_kept(self) -> None:
        closes = np.full(len(DAYS), 100.0)
        closes[DAYS.get_loc(pd.Timestamp("2024-02-29"))] = np.nan
        item = history(SEK, DAYS, closes)
        market = build_market([SEK], {"SEKFUND": item}, {}, pd.Series(0.0, index=DAYS))

        class FebruaryOnly:
            name = "only"

            def target_weights(self, view: MarketView) -> dict[str, float]:
                return {"SEKFUND": 0.5} if view.at.month == 1 else {}

        result = run_backtest(market, FebruaryOnly(), config())
        assert MAR not in [fill.time for fill in result.fills]


class TestInstrumentRules:
    def test_fractional_instrument_buys_exact_value(self) -> None:
        item = Instrument("FRAC", "FRAC", "SEK", "equity", fractional=True)
        market = flat_market(DAYS, [item], price=333.0)
        fill = run_backtest(market, StaticWeights({"FRAC": 0.5}), config()).fills[0]
        assert fill.quantity == pytest.approx(5_000.0 / 333.0)


class TestAuditFindings:
    """Each test here failed against commit a04e087 and pins a defect found in the revision."""

    def test_fill_reports_the_spread_and_slippage_paid_in_sek(self) -> None:
        costs = CostModel(0.0, 0.0, 0.0, slippage_bps=5.0)
        priced = Instrument("EURFUND", "EURFUND", "EUR", "equity", spread_bps=10.0)
        result = run_backtest(flat_market(DAYS, [priced], eur_sek=10.0), StaticWeights({"EURFUND": 0.5}), config(costs=costs))
        fill = result.fills[0]
        # Half the 10 bps spread plus 5 bps slippage is 10 bps of the 100 EUR quote: 0.10 EUR or 1 SEK a share.
        assert fill.implicit_cost == pytest.approx(fill.quantity * 1.0)
        assert result.total_implicit_costs == pytest.approx(fill.implicit_cost)

    def test_interest_is_earned_on_the_overnight_balance_and_not_on_todays_sale(self) -> None:
        sale_day = pd.Timestamp("2024-03-01")
        market = flat_market(DAYS, rate=0.0365)

        class SellAtMarchOpen:
            name = "sell"

            def target_weights(self, view: MarketView) -> dict[str, float]:
                return {"SEKFUND": 1.0} if view.at < pd.Timestamp("2024-02-20") else {}

        result = run_backtest(market, SellAtMarchOpen(), config(cash_earns_rate=True))
        dates = pd.DatetimeIndex(result.cash.index)
        previous = pd.Timestamp(dates[int(dates.searchsorted(sale_day)) - 1])
        # Fully invested overnight into the sale: only the few kronor of residual cash can earn the rate.
        residual = float(result.cash.loc[previous])
        days = (sale_day - previous).days
        proceeds = float(result.positions["SEKFUND"].loc[previous]) * 100.0
        assert result.cash.loc[sale_day] == pytest.approx(residual * (1.0 + 0.0365 * days / 365.0) + proceeds)

    def test_annual_decisions_ignore_other_month_ends(self) -> None:
        days = pd.bdate_range("2023-10-02", "2024-02-29")
        closes = np.linspace(100.0, 300.0, len(days))
        market = build_market([SEK], {"SEKFUND": history(SEK, days, closes)}, {}, pd.Series(0.0, index=days))
        result = run_backtest(market, half(), config(rebalance_band=0.0, decision_months=frozenset({12})))
        assert [fill.time for fill in result.fills] == [pd.Timestamp("2024-01-01")]


class TestListingCurrencyMinimum:
    def test_minimum_follows_the_listing_currency(self) -> None:
        costs = CostModel(0.0005, 0.0, 0.0003, 0.0, commission_minimum_listing=3.0)
        assert costs.commission(1_000.0, 10.0) == pytest.approx(30.0)
        assert costs.commission(1_000.0, 11.0) == pytest.approx(33.0)
        # 0.05 % takes over at 6 000 EUR, so 100 000 SEK at 10 SEK per EUR pays 50 SEK.
        assert costs.commission(100_000.0, 10.0) == pytest.approx(50.0)

    def test_stress_scales_the_listing_minimum(self) -> None:
        costs = CostModel(0.0005, 0.0, 0.0003, 5.0, commission_minimum_listing=3.0).scaled(2.0)
        assert costs.commission_minimum_listing == 6.0
        assert costs.scaled(0.0).commission(1_000.0, 10.0) == 0.0

    def test_engine_converts_the_minimum_at_the_trade_day_rate(self) -> None:
        costs = CostModel(0.0, 0.0, 0.0, 0.0, spread_multiplier=0.0, commission_minimum_listing=3.0)
        result = run_backtest(flat_market(DAYS, [EUR], eur_sek=11.0), StaticWeights({"EURFUND": 0.5}), config(costs=costs))
        assert result.fills[0].commission == pytest.approx(33.0)
