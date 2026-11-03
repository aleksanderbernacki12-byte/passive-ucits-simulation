"""Writes the portfolio review from computed results only, so no figure is typed by hand."""

from pathlib import Path
from typing import Any, Callable

Row = dict[str, Any]


def _swedish(text: str) -> str:
    return text.replace(",", " ").replace(".", ",")


def _pct(value: float) -> str:
    return _swedish(f"{value * 100:.2f}") + " %"


def _num(value: float) -> str:
    return _swedish(f"{value:.2f}")


def _kr(value: float) -> str:
    return _swedish(f"{value:,.0f}")


def _table(header: list[str], rows: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|---|" + "---:|" * (len(header) - 1), *["| " + " | ".join(row) + " |" for row in rows], ""]


NAMES = {
    "candidate": "50/30/20",
    "global_equity": "Globala aktier",
    "stock_bond_60_40": "60/40 EUR-obligationer",
    "stock_sek_bill_60_40": "60/40 T-bill",
    "equal_thirds": "Lika tredjedelar",
    "equity_bill_same_volatility": "Aktier plus T-bill, samma volatilitet",
    "sek_bill": "T-bill",
}
ROWS: tuple[tuple[str, str, Callable[[float], str]], ...] = (
    ("Slutvärde (kr)", "final_equity", _kr),
    ("CAGR", "cagr", _pct),
    ("Volatilitet", "annual_volatility", _pct),
    ("Sharpe", "sharpe", _num),
    ("Sortino", "sortino", _num),
    ("t-värde över T-bill", "excess_t_value", _num),
    ("Max Drawdown", "max_drawdown", _pct),
    ("Längsta tid under topp (dagar)", "longest_drawdown_days", _kr),
    ("Sämsta månad", "worst_month", _pct),
    ("CVaR 5 %, månad", "monthly_cvar_5", _pct),
    ("Sämsta 12 månader", "worst_12_months", _pct),
    ("Nedsidefångst mot globala aktier", "downside_capture", _pct),
    ("Omsättning per år", "annual_turnover", _pct),
    ("Order", "orders", _kr),
    ("All kostnad per år", "all_in_annual_cost_share", _pct),
)


def write_portfolio_report(summary: dict[str, Any], path: Path) -> None:
    measured = summary["measured"]
    lines = [
        "# Granskning av 50/30/20: alla siffror",
        "",
        f"**Data:** {summary['label']}. **Snapshot:** `{summary['snapshot_id']}`. **Kod:** `{summary['code_digest'][:16]}`.",
        f"**Period:** {summary['research_start']} till {summary['research_end']}. Slutprovet är inte använt. Netto efter modellerade kostnader. Före skatt om inget annat anges.",
        "",
        f"**Klassning enligt låst regel:** `{summary['verdict']['structure']}`. **Trovärdig fördel mot enklare alternativ:** {'ja' if summary['verdict']['credible_advantage'] else 'nej'}.",
        "",
        "## Kontroller för robust struktur",
        "",
        *_table(["Kontroll", "Utfall"], [[name, "Godkänd" if passed else "**Underkänd**"] for name, passed in summary["verdict"]["checks"].items()]),
        f"Guldberoende: {'ja' if summary['verdict']['gold_dependent'] else 'nej'}. Sharpefall utan guld {_num(summary['gold']['sharpe_drop'])}. Andel av avkastningen över T-bill som försvinner om guldet blir T-bill: {_pct(summary['gold']['lost_excess_share'])}.",
        "",
        "## Jämförelser",
        "",
    ]
    names = list(measured)
    lines += _table(["Mått", *[NAMES[name] for name in names]], [[title, *[fmt(measured[name][key]) for name in names]] for title, key, fmt in ROWS])
    lines += ["### 50/30/20 mot varje jämförelse", ""]
    lines += _table(
        ["Jämförelse", "CAGR-skillnad", "Alfa per år", "Alfa-t", "Beta", "Sharpeskillnad 90 %", "Träning Sharpe", "Validering Sharpe"],
        [[NAMES[name], _pct(row["cagr_difference"]), _pct(row["alpha_annual"]), _num(row["alpha_t"]), _num(row["beta"]), f"{_num(row['bootstrap_low'])} till {_num(row['bootstrap_high'])}", _num(row["train_sharpe_difference"]), _num(row["validation_sharpe_difference"])] for name, row in summary["comparisons"].items()],
    )
    lines += [f"Andel aktier i jämförelsen med samma volatilitet: {_pct(summary['matched_equity_share'])}.", "", "### Per år", ""]
    all_years = sorted({year for row in summary["years"].values() for year in row})
    lines += _table(["År", *[NAMES[name] for name in names]], [[str(year), *[_pct(summary["years"][name].get(year, float("nan"))) for name in names]] for year in all_years])
    lines += _table(["Utan bästa år", *[NAMES[name] for name in names]], [["Ett år borttaget", *[_pct(summary["without_best_years"][name]["one"]) for name in names]], ["Två år borttagna", *[_pct(summary["without_best_years"][name]["two"]) for name in names]]])

    lines += ["## Vikter", "", "Rutnätet mäter känslighet. Ingen vinnare väljs.", "", "### Sharpe", ""]
    equities = sorted({row["equity"] for row in summary["grid"]})
    golds = sorted({row["gold"] for row in summary["grid"]})
    for key, title, fmt in (("sharpe", "Sharpe", _num), ("cagr", "CAGR", _pct), ("max_drawdown", "Max Drawdown", _pct)):
        if key != "sharpe":
            lines += [f"### {title}", ""]
        lines += _table(["Aktier \\ Guld", *[f"{gold * 100:.0f} %" for gold in golds]], [[f"{equity * 100:.0f} %", *[fmt(next(row[key] for row in summary["grid"] if row["equity"] == equity and row["gold"] == gold)) for gold in golds]] for equity in equities])

    lines += ["## Instrument", ""]
    lines += _table(["Byte", "CAGR", "Sharpe", "Max Drawdown", "All kostnad per år"], [[name, _pct(row["cagr"]), _num(row["sharpe"]), _pct(row["max_drawdown"]), _pct(row["all_in_annual_cost_share"])] for name, row in summary["swaps"].items()])
    lines += [f"Andel byten som tappar högst 0,15 i Sharpe: {_pct(summary['swap_share_within'])}.", "", "## Guld", ""]
    gold = summary["gold"]
    lines += _table(["Motfaktisk", "CAGR", "Sharpe", "Max Drawdown"], [[name, _pct(row["cagr"]), _num(row["sharpe"]), _pct(row["max_drawdown"])] for name, row in gold["counterfactuals"].items()])
    lines += _table(["Del av vinsten", "kr", "Andel"], [[name, _kr(value), _pct(value / gold["total_gain"])] for name, value in gold["attribution"]["instruments"].items()] + [["Courtage och växling", _kr(-gold["attribution"]["commission_and_fx"]), _pct(-gold["attribution"]["commission_and_fx"] / gold["total_gain"])], ["Summa", _kr(gold["total_gain"]), "100,00 %"]])
    lines += ["### Tillgångarna var för sig", ""]
    rows: list[list[str]] = []
    for name, periods in summary["assets"].items():
        for period, values in periods.items():
            rows.append([name, period, _pct(values["cagr_sek"]), _pct(values["cagr_eur"]), _pct(values["max_drawdown_sek"]), _pct(values["volatility_sek"])])
    lines += _table(["Tillgång", "Period", "CAGR SEK", "CAGR EUR", "Max Drawdown SEK", "Volatilitet SEK"], rows)

    lines += ["## Valuta", ""]
    lines += _table(["Portfölj", "CAGR faktisk", "CAGR med fast EUR/SEK", "Effekt"], [[NAMES[name], _pct(row["actual_cagr"]), _pct(row["frozen_cagr"]), _pct(row["actual_cagr"] - row["frozen_cagr"])] for name, row in summary["currency"].items()])
    fx = summary["fx"]
    lines += [f"EUR/SEK {_num(fx['first'])} till {_num(fx['last'])}, {_pct(fx['annual_change'])} per år. USD/SEK {_num(fx['usd_first'])} till {_num(fx['usd_last'])}, {_pct(fx['usd_annual_change'])} per år. Fast EUR/SEK tar inte bort USD-exponeringen i världsfonden, så effekten är en nedre gräns.", "", "Korrelation per månad i SEK:", ""]
    labels = list(fx["correlation"])
    lines += _table(["", *labels], [[name, *[_num(fx["correlation"][name][other]) for other in labels]] for name in labels])

    lines += ["## Ombalansering", ""]
    lines += _table(["Regel", "CAGR", "Sharpe", "Max Drawdown", "Order", "All kostnad per år"], [[name, _pct(row["cagr"]), _num(row["sharpe"]), _pct(row["max_drawdown"]), _kr(row["orders"]), _pct(row["all_in_annual_cost_share"])] for name, row in summary["rebalancing"].items()])
    lines += ["## Kostnader", ""]
    costs = summary["costs"]
    cost_rows = [[f"{row['multiplier']:.0f} x", _pct(row["cagr"]), _num(row["sharpe"]), _pct(row["all_in_annual_cost_share"])] for row in costs["stress"]]
    cost_rows += [[f"{_kr(row['capital'])} kr", _pct(row["cagr"]), _num(row["sharpe"]), _pct(row["all_in_annual_cost_share"])] for row in costs["capital"]]
    cost_rows += [[name, _pct(row["cagr"]), _num(row["sharpe"]), _pct(row["all_in_annual_cost_share"])] for name, row in costs["profiles"].items()]
    lines += _table(["Fall", "CAGR", "Sharpe", "All kostnad per år"], cost_rows)

    lines += ["## Startdatum", ""]
    lines += _table(
        ["Start, december", "50/30/20 CAGR", "Sharpe", "Drawdown", "Globala aktier CAGR", "Sharpe", "60/40 CAGR", "Sharpe", "T-bill CAGR"],
        [[f"{row['year']:.0f}", _pct(row["candidate_cagr"]), _num(row["candidate_sharpe"]), _pct(row["candidate_drawdown"]), _pct(row["global_equity_cagr"]), _num(row["global_equity_sharpe"]), _pct(row["stock_bond_60_40_cagr"]), _num(row["stock_bond_60_40_sharpe"]), _pct(row["sek_bill_cagr"])] for row in summary["starts"]],
    )
    rolling = summary["rolling"]
    lines += [f"Rullande 5 år, {rolling['windows']:.0f} fönster: 50/30/20 mellan {_pct(rolling['candidate_min'])} och {_pct(rolling['candidate_max'])} per år. Över T-bill {_pct(rolling['share_over_bill'])}, över globala aktier {_pct(rolling['share_over_world'])}, över 60/40 {_pct(rolling['share_over_60_40'])} av fönstren.", "", "## Regimer", ""]
    lines += _table(["Tillstånd, per år", "Månader", "50/30/20", "Globala aktier", "60/40"], [[name, f"{row['months']:.0f}", _pct(row["candidate"]), _pct(row["global_equity"]), _pct(row["stock_bond_60_40"])] for name, row in summary["regimes"].items()])
    lines += _table(["Stressperiod", "50/30/20", "Globala aktier", "60/40", "Lika tredjedelar"], [[name, _pct(row["candidate"]), _pct(row["global_equity"]), _pct(row["stock_bond_60_40"]), _pct(row["equal_thirds"])] for name, row in summary["stress"].items()])
    lines += _table(["Delperiod, total avkastning", "50/30/20", "Globala aktier", "60/40", "T-bill"], [[f"{row['first']} till {row['last']}", _pct(row["candidate"]), _pct(row["global_equity"]), _pct(row["stock_bond_60_40"]), _pct(row["sek_bill"])] for row in summary["subperiods"]])

    presample = summary["presample"]
    lines += [f"## Före perioden, {presample['first_session']} till {presample['last_session']}", "", "USA-noterade fonder som dataproxy, 10 punkter per sida, inga UCITS-fonder.", ""]
    lines += _table(["Portfölj", "CAGR", "Sharpe", "Max Drawdown", "Volatilitet"], [[name, _pct(presample[name]["cagr"]), _num(presample[name]["sharpe"]), _pct(presample[name]["max_drawdown"]), _pct(presample[name]["annual_volatility"])] for name in ("candidate", "gold_pro_rata", "stock_bond_60_40", "global_equity")])
    lines += [f"T-bill {_pct(presample['candidate']['bill_cagr'])} per år.", "", "## Datakvalitet", ""]
    checks = summary["data_checks"]
    lines += [f"Fylld till stängningskurs: CAGR {_pct(checks['filled_at_close']['cagr'])}, Sharpe {_num(checks['filled_at_close']['sharpe'])}. Dagar utan volym i EUNH: {_pct(checks['euro_govt_zero_volume_share'])}. Avvisade order: {checks['candidate_rejected_orders']:.0f}.", ""]
    lines += _table(["Mot USA-noterad fond", "Månader", "Korrelation", "Skillnad per år", "Spårningsfel per år"], [[name, f"{row['months']:.0f}", _num(row["correlation"]), _pct(row["annual_difference"]), _pct(row["annual_tracking"])] for name, row in checks["cross_source"].items()])

    lines += ["## ISK-skatt, historiska regler", "", "Skatt 2012–2022, 2011 skattefritt. Betald utifrån: skatten sänker inte portföljen men kostar pengar utanför, här med utebliven T-bill-ränta. Tagen ur portföljen: säljs på betalningsdagen. Skatten för 2022 räknas som skuld vid slutet.", ""]
    tax_rows: list[list[str]] = []
    for name, by_capital in summary["taxes"].items():
        for capital, row in by_capital.items():
            tax_rows.append([NAMES[name], _kr(float(capital)), _pct(row["pre_tax_cagr"]), _kr(row["external_tax_nominal"]), _pct(row["external_net_cagr"]), _kr(row["deducted_tax_nominal"]), _pct(row["deducted_cagr"]), _kr(row["deducted_final_after_accrued"]), f"{row['deducted_extra_orders']:.0f}"])
    lines += _table(["Portfölj", "Kapital", "CAGR före skatt", "Skatt utifrån", "CAGR netto utifrån", "Skatt ur portföljen", "CAGR netto ur portföljen", "Slutvärde netto", "Extra order"], tax_rows)
    tax_year = summary["taxes"]["candidate"]["50000"]
    lines += _table(["Inkomstår", "Kapitalunderlag", "Skatt"], [[str(year), _kr(tax_year["capital_base_by_year"].get(year, 0.0)), _kr(value)] for year, value in sorted(tax_year["tax_by_year"].items())])

    lines += ["## ISK-skatt framåt", "", "Antaganden, ingen prognos. Från 2027, tio år. Skatten tas ur kontot.", ""]
    selected = [row for row in summary["tax_scenarios"] if row["monthly"] == 0.0 and row["return"] == 0.05 and row["statslaneranta"] == 0.0255]
    lines += _table(["Kapital", "Fribelopp", "Annat sparande", "Skatt år 1", "Andel år 1", "Skatt 10 år", "Slutvärde"], [[_kr(row["capital"]), _kr(row["free"]), _kr(row["other"]), _kr(row["first_year_tax"]), _pct(row["first_year_share"]), _kr(row["tax_total"]), _kr(row["end_value"])] for row in selected])

    capital = summary["capital"]
    lines += ["## Kapitalets storlek", "", "### Hela andelar vid slutet av perioden", ""]
    lines += _table(["Kapital", "Tre fonder: kontanter", "Största viktfel", "13 fonder: kontanter", "Största viktfel"], [[_kr(float(amount)), _pct(row["three_funds"]["cash_share"]), _pct(row["three_funds"]["largest_weight_error"]), _pct(row["thirteen_funds_equal"]["cash_share"]), _pct(row["thirteen_funds_equal"]["largest_weight_error"])] for amount, row in capital["whole_shares"].items()])
    lines += ["### Kostnad för att investera sparande", ""]
    lines += _table(["Per månad", "Köp var", "En fond", "Tre fonder"], [[_kr(row["monthly"]), f"{row['months_between']:.0f}:e månad", _pct(row["one_fund"]), _pct(row["three_funds"])] for row in capital["contributions"]])
    lines += _table(["Sparande 2 000 kr i månaden, 50 000 kr i start", "Slutvärde", "Inbetalt", "Pengaviktad avkastning", "Kostnad", "Order"], [[name, _kr(row["final"]), _kr(row["paid_in"]), _pct(row["money_weighted"]), _kr(row["costs"]), _kr(row["orders"])] for name, row in capital["saving_runs"].items()])
    lines += ["### Sparande mot en antagen extra avkastning, tio år", "", "5 % per år. Extra avkastning 1 procentenhet är ett räkneexempel.", ""]
    lines += _table(["Start", "Per månad", "Slutvärde", "Sparat", "Marknad", "Extra 1 procentenhet"], [[_kr(row["start"]), _kr(row["monthly"]), _kr(row["end_value"]), _kr(row["saving_gain"]), _kr(row["market_gain"]), _kr(row["edge_gain"])] for row in capital["saving_against_edge"]])
    lines += ["### Vad en fördel är värd per år", ""]
    lines += _table(["Kapital", "0,5 procentenheter", "1 procentenhet", "2 procentenheter", "Marknadsdata som andel"], [[_kr(row["capital"]), _kr(row["edge_5"]), _kr(row["edge_10"]), _kr(row["edge_20"]), _pct(row["market_data_share"])] for row in capital["edge_value"]])
    path.write_text("\n".join(lines) + "\n")
