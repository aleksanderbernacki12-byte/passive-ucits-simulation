"""Writes a report from computed results only, so no figure is typed by hand."""

from pathlib import Path
from typing import Any


def _percent(value: float) -> str:
    return f"{value * 100:.2f} %"


def _number(value: float, decimals: int = 2) -> str:
    return f"{value:.{decimals}f}"


COMPARISON_ROWS = (
    ("Slutvärde (SEK)", "final_equity", lambda value: f"{value:,.0f}".replace(",", " ")),
    ("CAGR", "cagr", _percent),
    ("Volatilitet", "annual_volatility", _percent),
    ("Sharpe över T-bill", "sharpe", _number),
    ("Sortino", "sortino", _number),
    ("Max Drawdown", "max_drawdown", _percent),
    ("Calmar", "calmar", _number),
    ("Längsta tid under topp (dagar)", "longest_drawdown_days", lambda value: f"{value:.0f}"),
    ("Snittexponering", "average_exposure", _percent),
    ("Avkastning per exponering", "return_per_exposure", _percent),
    ("Order", "orders", lambda value: f"{value:.0f}"),
    ("Avslutade positioner", "round_trips", lambda value: f"{value:.0f}"),
    ("Vinstandel per position", "win_rate", _percent),
    ("Snitt per position", "average_trade_return", _percent),
    ("Profit Factor", "profit_factor", _number),
    ("Omsättning per år", "annual_turnover", _percent),
    ("Kostnader totalt (SEK)", "total_costs", lambda value: f"{value:,.0f}".replace(",", " ")),
    ("Courtage och växling per år av kapitalet", "annual_cost_share", _percent),
    ("Spread och slippage totalt (SEK)", "implicit_costs", lambda value: f"{value:,.0f}".replace(",", " ")),
    ("All kostnad per år av kapitalet", "all_in_annual_cost_share", _percent),
    ("t-värde över T-bill", "excess_t_value", _number),
)


def write_baseline_report(summary: dict[str, Any], path: Path) -> None:
    baseline = summary["baseline"]["metrics"]
    no_signal = summary["no_signal"]
    world = summary["world_only"]
    gates = summary["gates"]
    lines = [
        "# Strategi A: Baslinje, tidsseriemomentum",
        "",
        f"**Data:** {summary['label']}. **Snapshot:** `{summary['snapshot_id']}`.",
        f"**Period:** {summary['research_start']} till {summary['research_end']}. Slutprovet är inte använt.",
        f"**Kod:** `{summary['code_digest'][:16]}`. Figurerna är nettosiffror i SEK efter modellerade handelskostnader, före skatt.",
        "",
        "## Utfall i obligatoriska kontroller",
        "",
        f"**{'Klarade alla kontroller' if gates['passed'] else 'Avvisad: minst en kontroll underkändes'}.**",
        "",
        "| Kontroll | Värde | Utfall |",
        "|---|---:|---|",
    ]
    names = {
        "excess_t_value": ("t-värde över T-bill", "excess_t_value"),
        "alpha_over_no_signal_t_value": ("Alfa-t mot samma portfölj utan signal", "alpha_t_value"),
        "max_drawdown": ("Max Drawdown", "max_drawdown"),
        "deflated_sharpe": ("Deflated Sharpe", "deflated_sharpe"),
        "annual_cost_share": ("Courtage och växling per år av kapitalet", "annual_cost_share"),
        "positive_parameter_share": ("Andel parameterval över T-bill", "positive_parameter_share"),
        "excess_t_value_at_stress_cost": ("t-värde vid dubbel kostnad", "excess_t_value_at_stress_cost"),
        "positive_excess_train": ("Över T-bill i träningsperioden", "positive_excess_train"),
        "positive_excess_validation": ("Över T-bill i valideringsperioden", "positive_excess_validation"),
    }
    for key, passed in gates["checks"].items():
        title, value_key = names[key]
        lines.append(f"| {title} | {summary['gate_values'][value_key]:.4f} | {'Godkänd' if passed else '**Underkänd**'} |")
    lines += [
        "",
        "## Jämförelse",
        "",
        "| Mått | Strategi A | Samma portfölj utan signal | Enbart världsindex |",
        "|---|---:|---:|---:|",
    ]
    for title, key, formatter in COMPARISON_ROWS:
        lines.append(f"| {title} | {formatter(baseline[key])} | {formatter(no_signal[key])} | {formatter(world[key])} |")
    lines += [
        "",
        f"Mot samma portfölj utan signal: alfa {_percent(baseline['alpha_annual'])} per år, alfa-t {baseline['alpha_t_value']:.2f}, beta {baseline['beta']:.2f}.",
        f"Sharpe, 90 % blockbootstrap: {summary['statistics']['bootstrap_sharpe_90'][0]:.2f} till {summary['statistics']['bootstrap_sharpe_90'][1]:.2f}. "
        f"Deflated Sharpe: {summary['statistics']['deflated_sharpe']:.3f} med {summary['statistics']['trials']} parameterval.",
        "",
        "## Delperioder",
        "",
        "| Period | Över T-bill per år | Sharpe | t-värde | Max Drawdown |",
        "|---|---:|---:|---:|---:|",
    ]
    for title, values in (("Träning", summary["train"]), ("Validering", summary["validation"])):
        lines.append(f"| {title} | {_percent(values['annual_excess_return'])} | {values['sharpe']:.2f} | {values['excess_t_value']:.2f} | {_percent(values['max_drawdown'])} |")
    lines += ["", "## Parameterkänslighet", "", "Ingen vinnare väljs här.", "", "| Lookback | Risk per tillgång | Över T-bill per år | Sharpe | Max Drawdown |", "|---:|---:|---:|---:|---:|"]
    for row in summary["grid"]:
        lines.append(f"| {row['lookback']:.0f} | {_percent(row['risk'])} | {_percent(row['annual_excess_return'])} | {row['sharpe']:.2f} | {_percent(row['max_drawdown'])} |")
    lines += ["", "## Kostnadsstress", "", "| Kostnad | CAGR | Sharpe | t-värde | Kostnad per år |", "|---:|---:|---:|---:|---:|"]
    for row in summary["cost_stress"]:
        lines.append(f"| {row['multiplier']:.0f} x | {_percent(row['cagr'])} | {row['sharpe']:.2f} | {row['excess_t_value']:.2f} | {_percent(row['annual_cost_share'])} |")
    lines += ["", "## Kapital och kostnadsprofil", "", "| Fall | CAGR | Sharpe | Kostnad per år | Avvisade order |", "|---|---:|---:|---:|---:|"]
    for row in summary["capital"]:
        lines.append(f"| {row['capital']:,.0f} SEK | {_percent(row['cagr'])} | {row['sharpe']:.2f} | {_percent(row['annual_cost_share'])} | {row['rejected_orders']:.0f} |".replace(",", " "))
    for name, row in summary["profiles"].items():
        lines.append(f"| Profil `{name}` | {_percent(row['cagr'])} | {row['sharpe']:.2f} | {_percent(row['annual_cost_share'])} | {row['rejected_orders']:.0f} |")
    earning = summary["cash_earning"]
    lines.append(f"| Kontanter ger T-bill-ränta | {_percent(earning['cagr'])} | {earning['sharpe']:.2f} | {_percent(earning['annual_cost_share'])} | {earning['rejected_orders']:.0f} |")
    lines += [
        "",
        "## Så ska resultatet läsas",
        "",
        "- En baslinje är ingen validering, och slutprovet återstår.",
        "- Deflated Sharpe räknar bara parametervalen här, som liknar varandra, och inte tidigare projekts försök. Den är därför en övre gräns för hur starkt beviset är.",
        "- Historiken är redan känd från tidigare projekt, så perioden är inte helt oberoende.",
        "- Kostnadskontrollen är låst till courtage och växling. Räknat med spread och slippage är kostnaden högre, se raden \"All kostnad\" och `docs/AUDIT.md`.",
        "- Kostnadsprofilen `api_flat_fee` är frusen för den här körningen. De verifierade IBKR-kostnaderna finns i `docs/IBKR_COSTS.md`.",
        "",
    ]
    path.write_text("\n".join(lines))
