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


def evaluate_strategy_b_gates(values: dict[str, float], limits: dict[str, float]) -> dict[str, object]:
    """Frozen in config/strategy_b.toml before the first run. Cost here includes spread and slippage."""
    checks = {
        "excess_t_value": values["excess_t_value"] >= limits["min_excess_t_value"],
        "alpha_over_no_signal_t_value": values["alpha_t_value"] >= limits["min_alpha_t_value"],
        "max_drawdown": values["max_drawdown"] < limits["max_drawdown"],
        "deflated_sharpe": values["deflated_sharpe"] >= limits["min_deflated_sharpe"],
        "all_in_cost_share": values["all_in_cost_share"] <= limits["max_all_in_cost_share"],
        "positive_parameter_share": values["positive_parameter_share"] >= limits["min_positive_parameter_share"],
        "parameter_share_over_no_signal": values["parameter_share_over_no_signal"] >= limits["min_parameter_share_over_no_signal"],
        "excess_t_value_at_stress_cost": values["excess_t_value_at_stress_cost"] >= limits["min_excess_t_value"],
        "positive_excess_train": values["positive_excess_train"] > 0.0,
        "positive_excess_validation": values["positive_excess_validation"] > 0.0,
        "active_over_fixed_portfolio": values["active_over_fixed_portfolio"] > 0.0,
        "walk_forward_excess": values["walk_forward_excess"] > 0.0,
        "walk_forward_active_over_no_signal": values["walk_forward_active_over_no_signal"] > 0.0,
        "folds_over_no_signal": values["folds_over_no_signal"] >= limits["min_folds_over_no_signal"],
    }
    return {"checks": checks, "passed": all(checks.values())}
