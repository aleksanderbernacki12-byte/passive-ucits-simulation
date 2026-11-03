"""Stage 1 mandatory gates. Passing them permits further testing and does not show that a strategy works."""


def evaluate_gates(values: dict[str, float], limits: dict[str, float]) -> dict[str, object]:
    checks = {
        "excess_t_value": values["excess_t_value"] >= limits["min_excess_t_value"],
        "alpha_over_no_signal_t_value": values["alpha_t_value"] >= limits["min_alpha_t_value"],
        "max_drawdown": values["max_drawdown"] < limits["max_drawdown"],
        "deflated_sharpe": values["deflated_sharpe"] >= limits["min_deflated_sharpe"],
        "annual_cost_share": values["annual_cost_share"] <= limits["max_annual_cost_share"],
        "positive_parameter_share": values["positive_parameter_share"] >= limits["min_positive_parameter_share"],
        "excess_t_value_at_stress_cost": values["excess_t_value_at_stress_cost"] >= limits["min_excess_t_value"],
        "positive_excess_train": values["positive_excess_train"] > 0.0,
        "positive_excess_validation": values["positive_excess_validation"] > 0.0,
    }
    return {"checks": checks, "passed": all(checks.values())}
