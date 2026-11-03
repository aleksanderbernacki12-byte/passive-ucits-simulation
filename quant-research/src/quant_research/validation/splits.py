"""Chronological research periods. The holdout never reaches research code, because it is cut away."""

from dataclasses import dataclass

import pandas as pd

from quant_research.data.market import Market


@dataclass(frozen=True)
class ResearchSplit:
    research_start: pd.Timestamp
    train_end: pd.Timestamp
    validation_end: pd.Timestamp
    holdout_end: pd.Timestamp

    def __post_init__(self) -> None:
        if not self.research_start < self.train_end < self.validation_end < self.holdout_end:
            raise ValueError("research periods must be chronological")

    def research_market(self, market: Market) -> Market:
        return market.truncated(self.validation_end)

    def walk_forward(
        self, train_years: int, test_years: int
    ) -> list[tuple[pd.Timestamp, pd.Timestamp, pd.Timestamp, pd.Timestamp]]:
        """Rolling windows inside the research period: train start and end, then test start and end."""
        windows: list[tuple[pd.Timestamp, pd.Timestamp, pd.Timestamp, pd.Timestamp]] = []
        start = self.research_start
        while True:
            train_end = start + pd.DateOffset(years=train_years) - pd.Timedelta(days=1)
            test_start = train_end + pd.Timedelta(days=1)
            test_end = test_start + pd.DateOffset(years=test_years) - pd.Timedelta(days=1)
            if test_end > self.validation_end:
                return windows
            windows.append((start, pd.Timestamp(train_end), pd.Timestamp(test_start), pd.Timestamp(test_end)))
            start = pd.Timestamp(start + pd.DateOffset(years=test_years))
