# Passive UCITS portfolio simulation

A backtest engine for a static 50/30/20 portfolio (global equities, bonds, gold) with yearly rebalancing, built to
answer a practical question: what would a passive portfolio have returned for a Swedish saver, after costs and the
Swedish ISK tax?

## Results

| Report | Period | CAGR | Sharpe | Max drawdown |
|---|---|---|---|---|
| [USD, before tax](BACKTEST_REPORT.md) | 2004–2026 | 8.00 % | 0.63 | 26.0 % |
| [SEK, after ISK tax, Swedish bond fund](NETTO_SEK_UCITS_REPORT.md) | 2008–2026 | 7.42 % | 0.89 | 16.3 % |

The reports say what the numbers do not show: the weights were chosen after seeing gold's strong years, so this
describes history and is not a test of a strategy.

## What is in here

- `src/`: data fetching, portfolio simulation with transaction costs, ISK tax, currency conversion and metrics.
- `quant-research/`: a larger research harness where trading hypotheses are pre-registered, run once on held-out data
  and judged against locked criteria, with an audit trail of every decision.
- `tests/`: unit tests for the simulation and metrics.

## Run

```sh
pip install -r requirements.txt
python -m src.run_simulation          # USD, before tax
python -m src.run_netto_simulation    # SEK, after ISK tax
pytest
```

Not financial advice.
