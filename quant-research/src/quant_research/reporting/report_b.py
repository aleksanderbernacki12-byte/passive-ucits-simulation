"""Writes the Strategy B evaluation from computed results only, so no figure is typed by hand."""

from pathlib import Path
from typing import Any


def _swedish(text: str) -> str:
    return text.replace(",", " ").replace(".", ",")


def _percent(value: float) -> str:
    return _swedish(f"{value * 100:.2f}") + " %"


def _number(value: float) -> str:
    return _swedish(f"{value:.2f}")


def _whole(value: float) -> str:
    return _swedish(f"{value:,.0f}")


COLUMNS = (
    ("strategy_b", "Strategi B"),
    ("no_signal", "Samma universum utan signal"),
    ("fixed_portfolio", "Fast 50/30/20"),
    ("strategy_a", "Strategi A"),
    ("world", "Världsindex"),
)
ROWS = (
    ("Slutvärde (kr)", "final_equity", _whole),
    ("CAGR", "cagr", _percent),
    ("Volatilitet", "annual_volatility", _percent),
    ("Sharpe över T-bill", "sharpe", _number),
    ("t-värde över T-bill", "excess_t_value", _number),
    ("Max Drawdown", "max_drawdown", _percent),
    ("Längsta tid under topp (dagar)", "longest_drawdown_days", _whole),
    ("Snittexponering", "average_exposure", _percent),
    ("Order", "orders", _whole),
    ("Omsättning per år", "annual_turnover", _percent),
    ("Courtage och växling (kr)", "total_costs", _whole),
    ("Spread och slippage (kr)", "implicit_costs", _whole),
    ("All kostnad per år", "all_in_annual_cost_share", _percent),
)
GATE_TITLES = {
    "excess_t_value": ("t-värde över T-bill", "excess_t_value", "≥ 2", _number),
    "alpha_over_no_signal_t_value": ("Alfa-t mot samma universum utan signal", "alpha_t_value", "≥ 2", _number),
    "max_drawdown": ("Max Drawdown", "max_drawdown", "< 25 %", _percent),
    "deflated_sharpe": ("Deflated Sharpe, 32 försök", "deflated_sharpe", "≥ 0,95", _number),
    "all_in_cost_share": ("All kostnad per år, 50 000 kr", "all_in_cost_share", "≤ 1 %", _percent),
    "positive_parameter_share": ("Parameterval över T-bill", "positive_parameter_share", "≥ 67 %", _percent),
    "parameter_share_over_no_signal": ("Parameterval över samma universum utan signal", "parameter_share_over_no_signal", "≥ 67 %", _percent),
    "excess_t_value_at_stress_cost": ("t-värde vid dubbel kostnad", "excess_t_value_at_stress_cost", "≥ 2", _number),
    "positive_excess_train": ("Över T-bill per år, träning", "positive_excess_train", "> 0", _percent),
    "positive_excess_validation": ("Över T-bill per år, validering", "positive_excess_validation", "> 0", _percent),
    "active_over_fixed_portfolio": ("CAGR över fast 50/30/20", "active_over_fixed_portfolio", "> 0", _percent),
    "walk_forward_excess": ("Walk-forward över T-bill per år", "walk_forward_excess", "> 0", _percent),
    "walk_forward_active_over_no_signal": ("Walk-forward CAGR över utan signal", "walk_forward_active_over_no_signal", "> 0", _percent),
    "folds_over_no_signal": ("Testår över utan signal", "folds_over_no_signal", "≥ 50 %", _percent),
}


def write_strategy_b_report(summary: dict[str, Any], path: Path) -> None:
    measured = summary["measured"]
    gates = summary["gates"]
    alpha = summary["against_no_signal"]
    alpha_fixed = summary["against_fixed_portfolio"]
    stats = summary["statistics"]
    walk = summary["walk_forward"]
    lines = [
        "# Strategi B: utvärdering, cross-sectional momentum på ETF:er",
        "",
        f"**Data:** {summary['label']}. **Snapshot:** `{summary['snapshot_id']}`. **Kod:** `{summary['code_digest'][:16]}`.",
        f"**Period:** {summary['research_start']} till {summary['research_end']}. Slutprovet är inte använt. Nettosiffror i SEK efter modellerade IBKR-kostnader, före skatt.",
        "",
        f"**{'Klarade alla kontroller' if gates['passed'] else 'Avvisad: minst en låst kontroll underkändes'}.**",
        "",
        "| Kontroll | Krav | Värde | Utfall |",
        "|---|---|---:|---|",
    ]
    for key, passed in gates["checks"].items():
        title, value_key, need, formatter = GATE_TITLES[key]
        lines.append(f"| {title} | {need} | {formatter(summary['gate_values'][value_key])} | {'Godkänd' if passed else '**Underkänd**'} |")
    header = " | ".join(title for _, title in COLUMNS)
    lines += ["", "## Jämförelse, hela utvecklingsperioden", "", f"| Mått | {header} |", f"|---|{'---:|' * len(COLUMNS)}"]
    for title, key, formatter in ROWS:
        lines.append(f"| {title} | " + " | ".join(formatter(measured[name][key]) for name, _ in COLUMNS) + " |")
    lines += [
        "",
        f"Mot samma universum utan signal: alfa {_percent(alpha['alpha_annual'])} per år, t {_number(alpha['alpha_t_value'])}, beta {_number(alpha['beta'])}.",
        f"Mot fast 50/30/20: alfa {_percent(alpha_fixed['alpha_annual'])} per år, t {_number(alpha_fixed['alpha_t_value'])}, beta {_number(alpha_fixed['beta'])}.",
        f"Sharpe, 90 % blockbootstrap: {_number(stats['bootstrap_sharpe_90'][0])} till {_number(stats['bootstrap_sharpe_90'][1])}. "
        f"Aktiv Sharpe mot utan signal: {_number(stats['bootstrap_active_sharpe_90'][0])} till {_number(stats['bootstrap_active_sharpe_90'][1])}.",
        f"Deflated Sharpe räknar {stats['counted_trials']} försök men bygger på spridningen i ett rutnät med liknande val, så den är en övre gräns.",
        "",
        "## Delperioder",
        "",
        "| Period och mått | " + header + " |",
        f"|---|{'---:|' * len(COLUMNS)}",
    ]
    for period, title in (("train", "Träning"), ("validation", "Validering")):
        lines.append(f"| {title}: över T-bill per år | " + " | ".join(_percent(summary["periods"][name][period]["annual_excess_return"]) for name, _ in COLUMNS) + " |")
        lines.append(f"| {title}: Sharpe | " + " | ".join(_number(summary["periods"][name][period]["sharpe"]) for name, _ in COLUMNS) + " |")
        lines.append(f"| {title}: Max Drawdown | " + " | ".join(_percent(summary["periods"][name][period]["max_drawdown"]) for name, _ in COLUMNS) + " |")
    lines += ["", "## Walk-forward", "", "Parametrar väljs på fyra års träning och används på nästa år. Hela kedjan körs i samma motor.", "", "| Testår | Vald lookback / hopp / antal | Strategi | Utan signal | Fast 50/30/20 |", "|---|---|---:|---:|---:|"]
    for fold in walk["folds"]:
        lines.append(f"| {fold['test_start']} till {fold['test_end']} | {fold['lookback']} / {fold['skip']} / {fold['top_n']} | {_percent(fold['return'])} | {_percent(fold['no_signal_return'])} | {_percent(fold['fixed_portfolio_return'])} |")
    lines += ["", "| Mått utanför träning | Walk-forward | Låst baslinje | Utan signal | Fast 50/30/20 | Strategi A | Världsindex |", "|---|---:|---:|---:|---:|---:|---:|"]
    oos_names = ("walk_forward", "frozen_baseline", "no_signal", "fixed_portfolio", "strategy_a", "world")
    for title, key, formatter in ROWS[:6] + ROWS[-1:]:
        lines.append(f"| {title} | " + " | ".join(formatter(walk["measured"][name][key]) for name in oos_names) + " |")
    lines += [
        "",
        f"Walk-forward mot utan signal: alfa {_percent(walk['against_no_signal']['alpha_annual'])} per år, t {_number(walk['against_no_signal']['alpha_t_value'])}.",
        "",
        "## Parameterstabilitet",
        "",
        "Rutnätet mäter känslighet. Ingen vinnare väljs här.",
        "",
        "| Lookback | Hopp | Antal | CAGR | Sharpe | Max Drawdown | All kostnad per år |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summary["grid"]:
        lines.append(f"| {row['lookback']} | {row['skip']} | {row['top_n']} | {_percent(row['cagr'])} | {_number(row['sharpe'])} | {_percent(row['max_drawdown'])} | {_percent(row['all_in_annual_cost_share'])} |")
    lines += ["", "## Kostnadskänslighet", "", "| Kostnad | CAGR | Sharpe | t-värde | Alfa-t mot utan signal | All kostnad per år |", "|---:|---:|---:|---:|---:|---:|"]
    for row in summary["cost_stress"]:
        lines.append(f"| {row['multiplier']:.0f} x | {_percent(row['cagr'])} | {_number(row['sharpe'])} | {_number(row['excess_t_value'])} | {_number(row['alpha_t_value'])} | {_percent(row['all_in_annual_cost_share'])} |")
    lines += ["", "| Fall | CAGR | Sharpe | All kostnad per år | Order | Avvisade order |", "|---|---:|---:|---:|---:|---:|"]
    cases: list[tuple[str, dict[str, float]]] = [(f"{_whole(row['capital'])} kr", row) for row in summary["capital"]]
    cases += [(f"Profil `{name}`", row) for name, row in summary["profiles"].items()]
    cases += [("Månadsvisa beslut", summary["monthly_decisions"]), ("Fylld till stängningskurs", summary["filled_at_close"])]
    for title, row in cases:
        lines.append(f"| {title} | {_percent(row['cagr'])} | {_number(row['sharpe'])} | {_percent(row['all_in_annual_cost_share'])} | {_whole(row['orders'])} | {_whole(row['rejected_orders'])} |")
    lines += ["", "## Tid i varje fond", "", "| Fond | Andel av dagarna |", "|---|---:|"]
    for name, share in sorted(summary["holding_share"].items(), key=lambda item: -item[1]):
        lines.append(f"| {name} ({summary['universe'][name]}) | {_percent(share)} |")
    path.write_text("\n".join(lines) + "\n")
